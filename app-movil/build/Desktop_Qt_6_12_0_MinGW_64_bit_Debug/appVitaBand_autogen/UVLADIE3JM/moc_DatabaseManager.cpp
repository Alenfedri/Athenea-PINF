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
        "onEcgSnapshot",
        "QVariantList",
        "samples",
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
        "history",
        "fromMs",
        "toMs",
        "kind",
        "limit",
        "filteredHistory",
        "paramType",
        "timeActivityFilter",
        "saveEcgRecord",
        "ecgSamples",
        "ecgRecords",
        "fieldStats",
        "field",
        "series",
        "maxPoints",
        "activitySeries",
        "activityId",
        "stats",
        "observations",
        "activityDistribution",
        "exportPending",
        "targetDir",
        "markSynced",
        "deleteMeasurements",
        "deleteEverything",
        "purgeOld",
        "days",
        "loggedIn",
        "userName",
        "userEmail",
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
        // Slot 'onEcgSnapshot'
        QtMocHelpers::SlotData<void(double, double, double, int, const QVariantList &)>(11, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Double, 7 }, { QMetaType::Double, 8 }, { QMetaType::Double, 9 }, { QMetaType::Int, 10 },
            { 0x80000000 | 12, 13 },
        }}),
        // Method 'registerUser'
        QtMocHelpers::MethodData<QString(const QString &, const QString &, const QString &, const QString &, const QString &, const QString &)>(14, 2, QMC::AccessPublic, QMetaType::QString, {{
            { QMetaType::QString, 15 }, { QMetaType::QString, 16 }, { QMetaType::QString, 17 }, { QMetaType::QString, 18 },
            { QMetaType::QString, 19 }, { QMetaType::QString, 20 },
        }}),
        // Method 'login'
        QtMocHelpers::MethodData<bool(const QString &, const QString &)>(21, 2, QMC::AccessPublic, QMetaType::Bool, {{
            { QMetaType::QString, 17 }, { QMetaType::QString, 19 },
        }}),
        // Method 'logout'
        QtMocHelpers::MethodData<void()>(22, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteAccount'
        QtMocHelpers::MethodData<bool()>(23, 2, QMC::AccessPublic, QMetaType::Bool),
        // Method 'startActivity'
        QtMocHelpers::MethodData<void(const QString &)>(24, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::QString, 25 },
        }}),
        // Method 'finishActivity'
        QtMocHelpers::MethodData<QVariantMap()>(26, 2, QMC::AccessPublic, 0x80000000 | 27),
        // Method 'activities'
        QtMocHelpers::MethodData<QVariantList()>(28, 2, QMC::AccessPublic, 0x80000000 | 12),
        // Method 'history'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, int)>(29, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 32 }, { QMetaType::Int, 33 },
        }}),
        // Method 'history'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &)>(29, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 32 },
        }}),
        // Method 'filteredHistory'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, const QString &, int)>(34, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 35 }, { QMetaType::QString, 36 },
            { QMetaType::Int, 33 },
        }}),
        // Method 'filteredHistory'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, const QString &)>(34, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 35 }, { QMetaType::QString, 36 },
        }}),
        // Method 'saveEcgRecord'
        QtMocHelpers::MethodData<bool(double, double, double, int, const QVariantList &)>(37, 2, QMC::AccessPublic, QMetaType::Bool, {{
            { QMetaType::Double, 7 }, { QMetaType::Double, 8 }, { QMetaType::Double, 9 }, { QMetaType::Int, 10 },
            { 0x80000000 | 12, 38 },
        }}),
        // Method 'ecgRecords'
        QtMocHelpers::MethodData<QVariantList(int)>(39, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::Int, 33 },
        }}),
        // Method 'ecgRecords'
        QtMocHelpers::MethodData<QVariantList()>(39, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 12),
        // Method 'fieldStats'
        QtMocHelpers::MethodData<QVariantMap(qint64, qint64, const QString &)>(40, 2, QMC::AccessPublic, 0x80000000 | 27, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 41 },
        }}),
        // Method 'series'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &, int)>(42, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 41 }, { QMetaType::Int, 43 },
        }}),
        // Method 'series'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64, const QString &)>(42, 2, QMC::AccessPublic | QMC::MethodCloned, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 }, { QMetaType::QString, 41 },
        }}),
        // Method 'activitySeries'
        QtMocHelpers::MethodData<QVariantList(qint64, const QString &)>(44, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::LongLong, 45 }, { QMetaType::QString, 41 },
        }}),
        // Method 'stats'
        QtMocHelpers::MethodData<QVariantMap(qint64, qint64)>(46, 2, QMC::AccessPublic, 0x80000000 | 27, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 },
        }}),
        // Method 'observations'
        QtMocHelpers::MethodData<QStringList(qint64, qint64)>(47, 2, QMC::AccessPublic, QMetaType::QStringList, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 },
        }}),
        // Method 'activityDistribution'
        QtMocHelpers::MethodData<QVariantList(qint64, qint64)>(48, 2, QMC::AccessPublic, 0x80000000 | 12, {{
            { QMetaType::LongLong, 30 }, { QMetaType::LongLong, 31 },
        }}),
        // Method 'exportPending'
        QtMocHelpers::MethodData<QString(const QString &)>(49, 2, QMC::AccessPublic, QMetaType::QString, {{
            { QMetaType::QString, 50 },
        }}),
        // Method 'exportPending'
        QtMocHelpers::MethodData<QString()>(49, 2, QMC::AccessPublic | QMC::MethodCloned, QMetaType::QString),
        // Method 'markSynced'
        QtMocHelpers::MethodData<void()>(51, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteMeasurements'
        QtMocHelpers::MethodData<void()>(52, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'deleteEverything'
        QtMocHelpers::MethodData<void()>(53, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'purgeOld'
        QtMocHelpers::MethodData<void(int)>(54, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Int, 55 },
        }}),
        // Method 'purgeOld'
        QtMocHelpers::MethodData<void()>(54, 2, QMC::AccessPublic | QMC::MethodCloned, QMetaType::Void),
    };
    QtMocHelpers::UintData qt_properties {
        // property 'loggedIn'
        QtMocHelpers::PropertyData<bool>(56, QMetaType::Bool, QMC::DefaultPropertyFlags, 0),
        // property 'userName'
        QtMocHelpers::PropertyData<QString>(57, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'userEmail'
        QtMocHelpers::PropertyData<QString>(58, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'activityActive'
        QtMocHelpers::PropertyData<bool>(59, QMetaType::Bool, QMC::DefaultPropertyFlags, 1),
        // property 'activityType'
        QtMocHelpers::PropertyData<QString>(60, QMetaType::QString, QMC::DefaultPropertyFlags, 1),
        // property 'activitySeconds'
        QtMocHelpers::PropertyData<int>(61, QMetaType::Int, QMC::DefaultPropertyFlags, 2),
        // property 'pendingCount'
        QtMocHelpers::PropertyData<int>(62, QMetaType::Int, QMC::DefaultPropertyFlags, 3),
        // property 'lastSync'
        QtMocHelpers::PropertyData<qint64>(63, QMetaType::LongLong, QMC::DefaultPropertyFlags, 3),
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
        case 5: _t->onEcgSnapshot((*reinterpret_cast<std::add_pointer_t<double>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<QVariantList>>(_a[5]))); break;
        case 6: { QString _r = _t->registerUser((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[5])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[6])));
            if (_a[0]) *reinterpret_cast<QString*>(_a[0]) = std::move(_r); }  break;
        case 7: { bool _r = _t->login((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])));
            if (_a[0]) *reinterpret_cast<bool*>(_a[0]) = std::move(_r); }  break;
        case 8: _t->logout(); break;
        case 9: { bool _r = _t->deleteAccount();
            if (_a[0]) *reinterpret_cast<bool*>(_a[0]) = std::move(_r); }  break;
        case 10: _t->startActivity((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1]))); break;
        case 11: { QVariantMap _r = _t->finishActivity();
            if (_a[0]) *reinterpret_cast<QVariantMap*>(_a[0]) = std::move(_r); }  break;
        case 12: { QVariantList _r = _t->activities();
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 13: { QVariantList _r = _t->history((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 14: { QVariantList _r = _t->history((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 15: { QVariantList _r = _t->filteredHistory((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[5])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 16: { QVariantList _r = _t->filteredHistory((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[4])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 17: { bool _r = _t->saveEcgRecord((*reinterpret_cast<std::add_pointer_t<double>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<QVariantList>>(_a[5])));
            if (_a[0]) *reinterpret_cast<bool*>(_a[0]) = std::move(_r); }  break;
        case 18: { QVariantList _r = _t->ecgRecords((*reinterpret_cast<std::add_pointer_t<int>>(_a[1])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 19: { QVariantList _r = _t->ecgRecords();
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 20: { QVariantMap _r = _t->fieldStats((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])));
            if (_a[0]) *reinterpret_cast<QVariantMap*>(_a[0]) = std::move(_r); }  break;
        case 21: { QVariantList _r = _t->series((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 22: { QVariantList _r = _t->series((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[3])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 23: { QVariantList _r = _t->activitySeries((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QString>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 24: { QVariantMap _r = _t->stats((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantMap*>(_a[0]) = std::move(_r); }  break;
        case 25: { QStringList _r = _t->observations((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QStringList*>(_a[0]) = std::move(_r); }  break;
        case 26: { QVariantList _r = _t->activityDistribution((*reinterpret_cast<std::add_pointer_t<qint64>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<qint64>>(_a[2])));
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 27: { QString _r = _t->exportPending((*reinterpret_cast<std::add_pointer_t<QString>>(_a[1])));
            if (_a[0]) *reinterpret_cast<QString*>(_a[0]) = std::move(_r); }  break;
        case 28: { QString _r = _t->exportPending();
            if (_a[0]) *reinterpret_cast<QString*>(_a[0]) = std::move(_r); }  break;
        case 29: _t->markSynced(); break;
        case 30: _t->deleteMeasurements(); break;
        case 31: _t->deleteEverything(); break;
        case 32: _t->purgeOld((*reinterpret_cast<std::add_pointer_t<int>>(_a[1]))); break;
        case 33: _t->purgeOld(); break;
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
        case 2: *reinterpret_cast<QString*>(_v) = _t->userEmail(); break;
        case 3: *reinterpret_cast<bool*>(_v) = _t->activityActive(); break;
        case 4: *reinterpret_cast<QString*>(_v) = _t->activityType(); break;
        case 5: *reinterpret_cast<int*>(_v) = _t->activitySeconds(); break;
        case 6: *reinterpret_cast<int*>(_v) = _t->pendingCount(); break;
        case 7: *reinterpret_cast<qint64*>(_v) = _t->lastSync(); break;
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
        if (_id < 34)
            qt_static_metacall(this, _c, _id, _a);
        _id -= 34;
    }
    if (_c == QMetaObject::RegisterMethodArgumentMetaType) {
        if (_id < 34)
            *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType();
        _id -= 34;
    }
    if (_c == QMetaObject::ReadProperty || _c == QMetaObject::WriteProperty
            || _c == QMetaObject::ResetProperty || _c == QMetaObject::BindableProperty
            || _c == QMetaObject::RegisterPropertyMetaType) {
        qt_static_metacall(this, _c, _id, _a);
        _id -= 8;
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
