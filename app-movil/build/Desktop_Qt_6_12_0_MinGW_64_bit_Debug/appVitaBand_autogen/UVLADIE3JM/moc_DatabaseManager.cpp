/****************************************************************************
** Meta object code from reading C++ file 'DatabaseManager.h'
**
** Created by: The Qt Meta Object Compiler version 69 (Qt 6.12.0)
**
** WARNING! All changes made in this file will be lost!
*****************************************************************************/

#include "../../../../src/DatabaseManager.h"
#include <QtCore/qmetatype.h>

#include <QtCore/qtmochelpers.h>

#include <memory>


#include <QtCore/qxptype_traits.h>
#if !defined(Q_MOC_OUTPUT_REVISION)
#error "The header file 'DatabaseManager.h' doesn't include <QObject>."
#elif Q_MOC_OUTPUT_REVISION != 69
#error "This file was generated using the moc from 6.12.0. It"
#error "cannot be used with the include files from this version of Qt."
#error "(The moc has changed too much.)"
#endif

#ifndef Q_CONSTINIT
#define Q_CONSTINIT
#endif

QT_WARNING_PUSH
QT_WARNING_DISABLE_DEPRECATED
QT_WARNING_DISABLE_GCC("-Wuseless-cast")
namespace {
struct qt_meta_tag_ZN15DatabaseManagerE_t {};
} // unnamed namespace

template <> constexpr inline auto DatabaseManager::qt_create_metaobjectdata<qt_meta_tag_ZN15DatabaseManagerE_t>()
{
    namespace QMC = QtMocConstants;
    QtMocHelpers::StringRefStorage qt_stringData {
        "DatabaseManager",
        "sessionChanged",
        "",
        "activityChanged",
        "activityTick",
        "dataChanged",
        "onSnapshot",
        "hr",
        "rr",
        "temp",
        "activity",
        "registerUser",
        "name",
        "surname",
        "username",
        "email",
        "password",
        "confirm",
        "login",
        "logout",
        "deleteAccount",
        "startActivity",
        "type",
        "finishActivity",
        "QVariantMap",
        "activities",
        "QVariantList",
        "history",
        "fromMs",
        "toMs",
        "kind",
        "limit",
        "series",
        "field",
        "maxPoints",
        "activitySeries",
        "activityId",
        "stats",
        "observations",
        "activityDistribution",
        "exportPending",
        "markSynced",
        "deleteMeasurements",
        "deleteEverything",
        "purgeOld",
        "days",
        "loggedIn",
        "userName",
        "activityActive",
        "activityType",
        "activitySeconds",
        "pendingCount",
        "lastSync"
    };

    QtMocHelpers::UintData qt_methods {
        // Signal 'sessionChanged'
        QtMocHelpers::SignalData<void()>(1, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'activityChanged'
        QtMocHelpers::SignalData<void()>(3, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'activityTick'
        QtMocHelpers::SignalData<void()>(4, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'dataChanged'
        QtMocHelpers::SignalData<void()>(5, 2, QMC::AccessPublic, QMetaType::Void),
        // Slot 'onSnapshot'
        QtMocHelpers::SlotData<void(double, double, double, int)>(6, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Double, 7 }, { QMetaType::Double, 8 }, { QMetaType::Double, 9 }, { QMetaType::Int, 10 },
        }}),
        // Method 'registerUser'
        QtMocHelpers::MethodData<QString(const QString &, const QString &, const QString &, const QString &, const QString &, const QString &)>(11, 2, QMC::AccessPublic, QMetaType::QString, {{
            { QMetaType::QString, 12 }, { QMetaType::QString, 13 }, { QMetaType::QString, 14 }, { QMetaType::QString, 15 },
            { QMetaType::QString, 16 }, { QMetaType::QString, 17 },
        }}),
        // Method 'login'
        QtMocHelpers::MethodData<bool(const QString &, const QString &)>(18, 2, QMC::AccessPublic, QMetaType::Bool, {{
            { QMetaType::QString, 14 }, { QMetaType::QString, 16 },
        }}),
        // Method 'logout'
        QtMocHelpers::MethodData<void()>(19, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteAccount'
        QtMocHelpers::MethodData<bool()>(20, 2, QMC::AccessPublic, QMetaType::Bool),
        // Method 'startActivity'
        QtMocHelpers::MethodData<void(const QString &)>(21, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::QString, 22 },
        }}),
        // Method 'finishActivity'
        QtMocHelpers::MethodData<QVariantMap()>(23, 2, QMC::AccessPublic, 0x80000000 | 24),
        // Method 'activities'
        QtMocHelpers::MethodData<QVariantList()>(25, 2, QMC::AccessPublic, 0x80000000 | 26),
        // Method 'history'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, int)>(27, 2, QMC::AccessPublic, 0x80000000 | 26, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 }, { QMetaType::QString, 30 }, { QMetaType::Int, 31 },
        }}),
        // Method 'history'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &)>(27, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 26, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 }, { QMetaType::QString, 30 },
        }}),
        // Method 'series'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, int)>(32, 2, QMC::AccessPublic, 0x80000000 | 26, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 }, { QMetaType::QString, 33 }, { QMetaType::Int, 34 },
        }}),
        // Method 'series'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &)>(32, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 26, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 }, { QMetaType::QString, 33 },
        }}),
        // Method 'activitySeries'
        QtMocHelpers::MethodData<QVariantList(qint64, const QString &)>(35, 2, QMC::AccessPublic, 0x80000000 | 26, {{
            { QMetaType::LongLong, 36 }, { QMetaType::QString, 33 },
        }}),
        // Method 'stats'
        QtMocHelpers::MethodData<QVariantMap(qint64, qint64)>(37, 2, QMC::AccessPublic, 0x80000000 | 24, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 },
        }}),
        // Method 'observations'
        QtMocHelpers::MethodData<QStringList(qint64, qint64)>(38, 2, QMC::AccessPublic, QMetaType::QStringList, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 },
        }}),
        // Method 'activityDistribution'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64)>(39, 2, QMC::AccessPublic, 0x80000000 | 26, {{
            { QMetaType::LongLong, 28 }, { QMetaType::LongLong, 29 },
        }}),
        // Method 'exportPending'
        QtMocHelpers::MethodData<QString()>(40, 2, QMC::AccessPublic, QMetaType::QString),
        // Method 'markSynced'
        QtMocHelpers::MethodData<void()>(41, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteMeasurements'
        QtMocHelpers::MethodData<void()>(42, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteEverything'
        QtMocHelpers::MethodData<void()>(43, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'purgeOld'
        QtMocHelpers::MethodData<void(int)>(44, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Int, 45 },
        }}),
        // Method 'purgeOld'
        QtMocHelpers::MethodData<void()>(44, 2, QMC::AccessPublic | QMC::MethodCloned, QMetaType::Void),
    };
    QtMocHelpers::UintData qt_properties {
        // property 'loggedIn'
        QtMocHelpers::PropertyData<bool>(46, QMetaType::Bool, QMC::DefaultPropertyFlags, 0),
        // property 'userName'
        QtMocHelpers::PropertyData<QString>(47, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'activityActive'
        QtMocHelpers::PropertyData<bool>(48, QMetaType::Bool, QMC::DefaultPropertyFlags, 1),
        // property 'activityType'
        QtMocHelpers::PropertyData<QString>(49, QMetaType::QString, QMC::DefaultPropertyFlags, 1),
        // property 'activitySeconds'
        QtMocHelpers::PropertyData<int>(50, QMetaType::Int, QMC::DefaultPropertyFlags, 2),
        // property 'pendingCount'
        QtMocHelpers::PropertyData<int>(51, QMetaType::Int, QMC::DefaultPropertyFlags, 3),
        // property 'lastSync'
        QtMocHelpers::PropertyData<qint64>(52, QMetaType::LongLong, QMC::DefaultPropertyFlags, 3),
    };
    QtMocHelpers::UintData qt_enums {
    };
    return QtMocHelpers::metaObjectData<DatabaseManager, qt_meta_tag_ZN15DatabaseManagerE_t>(QMC::MetaObjectFlag{}, qt_stringData,
            qt_methods, qt_properties, qt_enums);
}
Q_CONSTINIT const QMetaObject DatabaseManager::staticMetaObject = { {
    QMetaObject::SuperData::link<QObject::staticMetaObject>(),
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN15DatabaseManagerE_t>.stringdata,
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN15DatabaseManagerE_t>.data,
    qt_static_metacall,
    nullptr,
    qt_staticMetaObjectRelocatingContent<qt_meta_tag_ZN15DatabaseManagerE_t>.metaTypes,
    nullptr
} };

void DatabaseManager::qt_static_metacall(QObject *_o, QMetaObject::Call _c, int _id, void **_a)
{
    auto *_t = static_cast<DatabaseManager *>(_o);
    if (_c == QMetaObject::InvokeMetaMethod) {
        switch (_id) {
        case 0: _t->sessionChanged(); break;
        case 1: _t->activityChanged(); break;
        case 2: _t->activityTick(); break;
        case 3: _t->dataChanged(); break;
        case 4: _t->onSnapshot((*reinterpret_cast<std::add_pointer_t<double>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4]))); break;
        case 5: { QString _r = _t->registerUser((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[5])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[6])));
            if (_a[0]) *reinterpret_cast<QString*>(_a[0]) = std::move(_r); }  break;
        case 6: { bool _r = _t->login((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])));
            if (_a[0]) *reinterpret_cast<bool*>(_a[0]) = std::move(_r); }  break;
        case 7: _t->logout(); break;
        case 8: { bool _r = _t->deleteAccount();
            if (_a[0]) *reinterpret_cast<bool*>(_a[0]) = std::move(_r); }  break;
        case 9: _t->startActivity((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1]))); break;
        case 10: { QVariantMap _r = _t->finishActivity();
            if (_a[0]) *reinterpret_cast<QVariantMap*>(_a[0]) = std::move(_r); }  break;
        case 11: { QVariantList _r = _t->activities();
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 12: { QVariantList _r = _t->history((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 13: { QVariantList _r = _t->history((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 14: { QVariantList _r = _t->series((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 15: { QVariantList _r = _t->series((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 16: { QVariantList _r = _t->activitySeries((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 17: { QVariantMap _r = _t->stats((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantMap*>(_a[0]) = std::move(_r); }  break;
        case 18: { QStringList _r = _t->observations((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QStringList*>(_a[0]) = std::move(_r); }  break;
        case 19: { QVariantList _r = _t->activityDistribution((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 20: { QString _r = _t->exportPending();
            if (_a[0]) *reinterpret_cast<QString*>(_a[0]) = std::move(_r); }  break;
        case 21: _t->markSynced(); break;
        case 22: _t->deleteMeasurements(); break;
        case 23: _t->deleteEverything(); break;
        case 24: _t->purgeOld((*reinterpret_cast<std::add_pointer_t<int>>(_a[1]))); break;
        case 25: _t->purgeOld(); break;
        default: ;
        }
    }
    if (_c == QMetaObject::IndexOfMethod) {
        if (QtMocHelpers::indexOfMethod<void (DatabaseManager::*)()>(_a, &DatabaseManager::sessionChanged, 0))
            return;
        if (QtMocHelpers::indexOfMethod<void (DatabaseManager::*)()>(_a, &DatabaseManager::activityChanged, 1))
            return;
        if (QtMocHelpers::indexOfMethod<void (DatabaseManager::*)()>(_a, &DatabaseManager::activityTick, 2))
            return;
        if (QtMocHelpers::indexOfMethod<void (DatabaseManager::*)()>(_a, &DatabaseManager::dataChanged, 3))
            return;
    }
    if (_c == QMetaObject::ReadProperty) {
        void *_v = _a[0];
        switch (_id) {
        case 0: *reinterpret_cast<bool*>(_v) = _t->loggedIn(); break;
        case 1: *reinterpret_cast<QString*>(_v) = _t->userName(); break;
        case 2: *reinterpret_cast<bool*>(_v) = _t->activityActive(); break;
        case 3: *reinterpret_cast<QString*>(_v) = _t->activityType(); break;
        case 4: *reinterpret_cast<int*>(_v) = _t->activitySeconds(); break;
        case 5: *reinterpret_cast<int*>(_v) = _t->pendingCount(); break;
        case 6: *reinterpret_cast<qint64*>(_v) = _t->lastSync(); break;
        default: break;
        }
    }
}

const QMetaObject *DatabaseManager::metaObject() const
{
    return QObject::d_ptr->metaObject ? QObject::d_ptr->dynamicMetaObject() : &staticMetaObject;
}

void *DatabaseManager::qt_metacast(const char *_clname)
{
    if (!_clname) return nullptr;
    if (!strcmp(_clname, qt_staticMetaObjectStaticContent<qt_meta_tag_ZN15DatabaseManagerE_t>.strings))
        return static_cast<void*>(this);
    return QObject::qt_metacast(_clname);
}

int DatabaseManager::qt_metacall(QMetaObject::Call _c, int _id, void **_a)
{
    _id = QObject::qt_metacall(_c, _id, _a);
    if (_id < 0)
        return _id;
    if (_c == QMetaObject::InvokeMetaMethod) {
        if (_id < 26)
            qt_static_metacall(this, _c, _id, _a);
        _id -= 26;
    }
    if (_c == QMetaObject::RegisterMethodArgumentMetaType) {
        if (_id < 26)
            *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType();
        _id -= 26;
    }
    if (_c == QMetaObject::ReadProperty || _c == QMetaObject::WriteProperty
            || _c == QMetaObject::ResetProperty || _c == QMetaObject::BindableProperty
            || _c == QMetaObject::RegisterPropertyMetaType) {
        qt_static_metacall(this, _c, _id, _a);
        _id -= 7;
    }
    return _id;
}

// SIGNAL 0
void DatabaseManager::sessionChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 0, nullptr);
}

// SIGNAL 1
void DatabaseManager::activityChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 1, nullptr);
}

// SIGNAL 2
void DatabaseManager::activityTick()
{
    QMetaObject::activate(this, &staticMetaObject, 2, nullptr);
}

// SIGNAL 3
void DatabaseManager::dataChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 3, nullptr);
}
QT_WARNING_POP
