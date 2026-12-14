import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

APP_ROOT = Path(__file__).resolve().parents[1]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QDialog

from services import totp
from services.repositorio_cuentas import RepositorioCuentas
from services.servicio_auth import ServicioAuth
from ui.login_dialog import LoginDialog, PAG_LOGIN, PAG_MFA, PAG_REGISTRO


EMAIL = "ui@example.com"
PASSWORD = "StrongPass123"


@pytest.fixture
def auth_env(tmp_path, qtbot):
    db_path = str(tmp_path / "accounts.db")
    repo = RepositorioCuentas(db_path)
    now = [1_700_000_000.0]
    auth = ServicioAuth(repo, reloj=lambda: now[0])
    dialogs = []

    def create_dialog():
        dialog = LoginDialog(auth)
        qtbot.addWidget(dialog)
        dialog.show()
        dialogs.append(dialog)
        return dialog

    yield auth, repo, now, create_dialog

    for dialog in dialogs:
        dialog.close()
    repo.cerrar()


def create_account(auth, email=EMAIL, password=PASSWORD):
    auth.registrar("Usuario Demo", email, password, password)


def complete_mfa(dialog, auth, qtbot, now, code=None):
    challenge = dialog._desafio
    assert challenge is not None
    secret = challenge.secreto or auth._repo.obtener_por_id(challenge.usuario_id).totp_secreto
    code = code or totp.codigo_actual(secret, now[0])
    dialog.mfa_codigo.setText(code)
    qtbot.mouseClick(dialog.btn_verificar, Qt.MouseButton.LeftButton)


def test_login_view_opens_and_registration_navigation_works(auth_env, qtbot):
    _, _, _, create_dialog = auth_env
    dialog = create_dialog()
    assert dialog._paginas.currentIndex() == PAG_LOGIN

    qtbot.mouseClick(dialog.btn_ir_registro, Qt.MouseButton.LeftButton)
    assert dialog._paginas.currentIndex() == PAG_REGISTRO

    qtbot.mouseClick(dialog.btn_volver_login, Qt.MouseButton.LeftButton)
    assert dialog._paginas.currentIndex() == PAG_LOGIN


def test_login_rejects_bad_credentials_and_clears_password(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText("WrongPassword1")

    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_LOGIN
    assert "incorrect" in dialog.login_error.text().lower()
    assert dialog.login_password.text() == ""


def test_login_displays_temporary_lockout_after_five_failures(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)

    for _ in range(5):
        dialog.login_password.setText("WrongPassword1")
        qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    dialog.login_password.setText(PASSWORD)
    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_LOGIN
    assert "bloqueada temporalmente" in dialog.login_error.text().lower()
    assert auth.sesion_actual is None


def test_login_credentials_open_first_time_mfa_activation(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)

    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_MFA
    assert dialog.mfa_qr.isVisible()
    assert not dialog.mfa_qr.pixmap().isNull()
    assert "Clave:" in dialog.mfa_secreto.toPlainText()
    assert dialog.login_password.text() == ""


def test_invalid_mfa_code_shows_error_and_clears_code(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)
    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)
    dialog.mfa_codigo.setText("000000")

    qtbot.mouseClick(dialog.btn_verificar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_MFA
    assert "incorrect" in dialog.mfa_error.text().lower()
    assert dialog.mfa_codigo.text() == ""
    assert auth.sesion_actual is None


def test_valid_mfa_code_accepts_dialog_and_starts_session(auth_env, qtbot):
    auth, _, now, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)
    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    complete_mfa(dialog, auth, qtbot, now)

    assert dialog.result() == QDialog.DialogCode.Accepted
    assert auth.sesion_actual.email == EMAIL


def test_existing_mfa_account_does_not_show_setup_qr(auth_env, qtbot):
    auth, _, now, create_dialog = auth_env
    create_account(auth)
    initial = auth.iniciar_sesion(EMAIL, PASSWORD)
    auth.verificar_mfa(totp.codigo_actual(initial.secreto, now[0]))
    auth.cerrar_sesion()
    now[0] += 30  
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)

    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_MFA
    assert not dialog.mfa_qr.isVisible()
    assert not dialog.mfa_secreto.isVisible()
    assert "app autenticadora" in dialog.mfa_instrucciones.text().lower()
    complete_mfa(dialog, auth, qtbot, now)
    assert dialog.result() == QDialog.DialogCode.Accepted


def test_registration_validation_displays_errors_without_creating_account(auth_env, qtbot):
    auth, repo, _, create_dialog = auth_env
    dialog = create_dialog()
    qtbot.mouseClick(dialog.btn_ir_registro, Qt.MouseButton.LeftButton)
    dialog.reg_nombre.setText("A")
    dialog.reg_email.setText("invalid-email")
    dialog.reg_password.setText("short")
    dialog.reg_password2.setText("different")

    qtbot.mouseClick(dialog.btn_registrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_REGISTRO
    assert dialog.reg_error.text()
    assert repo.obtener_por_email("invalid-email") is None


def test_registration_creates_account_and_shows_mfa_setup(auth_env, qtbot):
    auth, repo, now, create_dialog = auth_env
    dialog = create_dialog()
    qtbot.mouseClick(dialog.btn_ir_registro, Qt.MouseButton.LeftButton)
    dialog.reg_nombre.setText("Usuario Demo")
    dialog.reg_email.setText(EMAIL)
    dialog.reg_password.setText(PASSWORD)
    dialog.reg_password2.setText(PASSWORD)

    qtbot.mouseClick(dialog.btn_registrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_MFA
    assert dialog.mfa_qr.isVisible()
    assert repo.obtener_por_email(EMAIL) is not None
    assert dialog.login_email.text() == EMAIL
    assert dialog.reg_password.text() == ""

    complete_mfa(dialog, auth, qtbot, now)
    assert dialog.result() == QDialog.DialogCode.Accepted
    assert auth.sesion_actual.email == EMAIL


def test_duplicate_registration_shows_message(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    qtbot.mouseClick(dialog.btn_ir_registro, Qt.MouseButton.LeftButton)
    dialog.reg_nombre.setText("Otro Usuario")
    dialog.reg_email.setText(EMAIL.upper())
    dialog.reg_password.setText(PASSWORD)
    dialog.reg_password2.setText(PASSWORD)

    qtbot.mouseClick(dialog.btn_registrar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_REGISTRO
    assert "existe" in dialog.reg_error.text().lower()


def test_cancel_mfa_returns_to_login_and_discards_challenge(auth_env, qtbot):
    auth, _, _, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)
    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)
    assert dialog._paginas.currentIndex() == PAG_MFA

    qtbot.mouseClick(dialog.btn_cancelar_mfa, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_LOGIN
    assert dialog.login_password.text() == ""
    assert auth._desafio is None


def test_expired_mfa_challenge_returns_to_login_with_message(auth_env, qtbot):
    auth, _, now, create_dialog = auth_env
    create_account(auth)
    dialog = create_dialog()
    dialog.login_email.setText(EMAIL)
    dialog.login_password.setText(PASSWORD)
    qtbot.mouseClick(dialog.btn_entrar, Qt.MouseButton.LeftButton)
    now[0] += 301
    dialog.mfa_codigo.setText("123456")

    qtbot.mouseClick(dialog.btn_verificar, Qt.MouseButton.LeftButton)

    assert dialog._paginas.currentIndex() == PAG_LOGIN
    assert "caducado" in dialog.login_error.text().lower()
    assert auth._desafio is None


def test_forgot_password_explains_local_recovery(auth_env, qtbot):
    _, _, _, create_dialog = auth_env
    dialog = create_dialog()

    qtbot.mouseClick(dialog.btn_olvide, Qt.MouseButton.LeftButton)

    assert "no se puede recuperar" in dialog.login_error.text().lower()


def test_remember_session_persists_email_but_not_password(auth_env, qtbot, tmp_path):
    auth, _, now, create_dialog = auth_env
    create_account(auth)
    previous_format = QSettings.defaultFormat()
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(tmp_path))
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    try:
        first = create_dialog()
        first.login_email.setText(EMAIL)
        first.login_password.setText(PASSWORD)
        first.chk_recordar.setChecked(True)
        qtbot.mouseClick(first.btn_entrar, Qt.MouseButton.LeftButton)
        complete_mfa(first, auth, qtbot, now)
        QSettings("VitaBand", "Desktop").sync()

        second = create_dialog()

        assert second.login_email.text() == EMAIL
        assert second.chk_recordar.isChecked()
        assert second.login_password.text() == ""
    finally:
        QSettings.setDefaultFormat(previous_format)
