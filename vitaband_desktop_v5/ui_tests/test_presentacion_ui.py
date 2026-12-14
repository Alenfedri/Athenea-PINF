from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait


PRESENTATION = Path(__file__).resolve().parents[1] / "presentacion_vitaband.html"
SCENES = [
    "Rojo",
    "Claridad ECG",
    "Calma en la oficina",
    "Cuándo apretar",
    "Coach IA local",
    "Modo Fantasma",
    "Un solo ecosistema",
]


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1440,1000")
    driver = webdriver.Chrome(options=options)
    driver.get(PRESENTATION.as_uri())
    yield driver
    driver.quit()


def test_presentation_loads_with_start_options(browser):
    assert "VitaBand" in browser.title
    assert browser.find_element(By.ID, "goA").is_displayed()
    assert browser.find_element(By.ID, "goS").is_displayed()
    assert browser.find_element(By.ID, "intro").is_displayed()


def test_start_without_sound_hides_intro_and_starts_playback(browser):
    browser.find_element(By.ID, "goS").click()

    wait = WebDriverWait(browser, 5)
    wait.until(lambda d: d.find_element(By.ID, "intro").value_of_css_property("display") == "none")
    wait.until(lambda d: d.find_element(By.ID, "tm").text != "00:00 / 01:25")

    assert browser.find_element(By.ID, "bPlay").text == "❚❚"
    assert "FC óptica" in browser.find_element(By.ID, "bpmL").text


def test_play_pause_and_next_scene_controls(browser):
    browser.find_element(By.ID, "goS").click()
    wait = WebDriverWait(browser, 5)
    wait.until(lambda d: d.find_element(By.ID, "bPlay").text == "❚❚")

    browser.find_element(By.ID, "bPlay").click()
    wait.until(lambda d: d.find_element(By.ID, "bPlay").text == "▶")

    browser.find_element(By.ID, "bNext").click()
    wait.until(lambda d: "ESCENA 2 / 7" in d.find_element(By.ID, "scn").text)


def test_next_control_visits_all_seven_scenes(browser):
    browser.find_element(By.ID, "goS").click()
    wait = WebDriverWait(browser, 5)

    for index, expected_name in enumerate(SCENES, start=1):
        wait.until(lambda d, i=index: f"ESCENA {i} / 7" in d.find_element(By.ID, "scn").text)
        assert expected_name in browser.find_element(By.ID, "scn").text
        if index < len(SCENES):
            browser.find_element(By.ID, "bNext").click()


def test_previous_control_returns_to_prior_scene(browser):
    browser.find_element(By.ID, "goS").click()
    wait = WebDriverWait(browser, 5)
    browser.find_element(By.ID, "bNext").click()
    wait.until(lambda d: "ESCENA 2 / 7" in d.find_element(By.ID, "scn").text)

    browser.find_element(By.ID, "bPrev").click()
    wait.until(lambda d: "ESCENA 1 / 7" in d.find_element(By.ID, "scn").text)
    assert "Rojo" in browser.find_element(By.ID, "scn").text


def test_reset_control_restarts_presentation(browser):
    browser.find_element(By.ID, "goS").click()
    wait = WebDriverWait(browser, 5)
    browser.find_element(By.ID, "bNext").click()
    wait.until(lambda d: "ESCENA 2 / 7" in d.find_element(By.ID, "scn").text)

    browser.find_element(By.ID, "bRst").click()
    wait.until(lambda d: "ESCENA 1 / 7" in d.find_element(By.ID, "scn").text)
    assert browser.find_element(By.ID, "bPlay").text == "❚❚"


def test_voice_toggle_updates_button_state(browser):
    browser.find_element(By.ID, "goS").click()
    voice = browser.find_element(By.ID, "bVoz")
    assert "on" not in (voice.get_attribute("class") or "").split()

    voice.click()
    assert "on" in (voice.get_attribute("class") or "").split()
    voice.click()
    assert "on" not in (voice.get_attribute("class") or "").split()


def test_keyboard_shortcuts_control_playback_and_scene(browser):
    browser.find_element(By.ID, "goS").click()
    wait = WebDriverWait(browser, 5)
    wait.until(lambda d: d.find_element(By.ID, "bPlay").text == "❚❚")

    body = browser.find_element(By.TAG_NAME, "body")
    body.send_keys(Keys.SPACE)
    wait.until(lambda d: d.find_element(By.ID, "bPlay").text == "▶")
    body.send_keys(Keys.SPACE)
    wait.until(lambda d: d.find_element(By.ID, "bPlay").text == "❚❚")

    body.send_keys(Keys.ARROW_RIGHT)
    wait.until(lambda d: "ESCENA 2 / 7" in d.find_element(By.ID, "scn").text)


def test_audio_toggle_updates_button_state(browser):
    browser.find_element(By.ID, "goS").click()
    audio = browser.find_element(By.ID, "bAud")
    assert "on" not in (audio.get_attribute("class") or "").split()

    audio.click()
    assert "on" in (audio.get_attribute("class") or "").split()
