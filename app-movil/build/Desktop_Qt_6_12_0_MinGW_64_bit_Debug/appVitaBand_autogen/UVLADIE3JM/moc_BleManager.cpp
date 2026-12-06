/****************************************************************************
** Meta object code from reading C++ file 'BleManager.h'
**
** Created by: The Qt Meta Object Compiler version 69 (Qt 6.12.0)
**
** WARNING! All changes made in this file will be lost!
*****************************************************************************/

#include "../../../../src/BleManager.h"
#include <QtCore/qmetatype.h>

#include <QtCore/qtmochelpers.h>

#include <memory>


#include <QtCore/qxptype_traits.h>
#if !defined(Q_MOC_OUTPUT_REVISION)
#error "The header file 'BleManager.h' doesn't include <QObject>."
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
struct qt_meta_tag_ZN10BleManagerE_t {};
} // unnamed namespace

template <> constexpr inline auto BleManager::qt_create_metaobjectdata<qt_meta_tag_ZN10BleManagerE_t>()
{
    namespace QMC = QtMocConstants;
    QtMocHelpers::StringRefStorage qt_stringData {
        "BleManager",
        "stateChanged",
        "",
        "devicesChanged",
        "vitalsChanged",
        "ecgFilterChanged",
        "streamingChanged",
        "ecgSampleChanged",
        "ecgSample",
        "value",
        "unexpectedDisconnect",
        "snapshot",
        "hr",
        "rr",
        "temp",
        "activity",
        "ecgSnapshot",
        "QVariantList",
        "samples",
        "onDeviceDiscovered",
        "QBluetoothDeviceInfo",
        "info",
        "onScanFinished",
        "onScanError",
        "onServiceDiscovered",
        "QBluetoothUuid",
        "uuid",
        "onServiceStateChanged",
        "QLowEnergyService::ServiceState",
        "s",
        "onCharacteristicChanged",
        "QLowEnergyCharacteristic",
        "c",
        "onControllerError",
        "QLowEnergyController::Error",
        "e",
        "onControllerDisconnected",
        "simulationTick",
        "snapshotTick",
        "recentEcgSamples",
        "startScan",
        "connectTo",
        "index",
        "disconnectDevice",
        "startSimulation",
        "stopSimulation",
        "state",
        "deviceName",
        "errorText",
        "devices",
        "simulated",
        "heartRate",
        "respRate",
        "temperature",
        "avgHeartRate",
        "alert",
        "ecgFilterOff",
        "streaming",
        "ecgSampleRate",
        "rrIntervalMs",
        "ecgMillivolts"
    };

    QtMocHelpers::UintData qt_methods {
        // Signal 'stateChanged'
        QtMocHelpers::SignalData<void()>(1, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'devicesChanged'
        QtMocHelpers::SignalData<void()>(3, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'vitalsChanged'
        QtMocHelpers::SignalData<void()>(4, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'ecgFilterChanged'
        QtMocHelpers::SignalData<void()>(5, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'streamingChanged'
        QtMocHelpers::SignalData<void()>(6, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'ecgSampleChanged'
        QtMocHelpers::SignalData<void()>(7, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'ecgSample'
        QtMocHelpers::SignalData<void(int)>(8, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Int, 9 },
        }}),
        // Signal 'unexpectedDisconnect'
        QtMocHelpers::SignalData<void()>(10, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'snapshot'
        QtMocHelpers::SignalData<void(double, double, double, int)>(11, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Double, 12 }, { QMetaType::Double, 13 }, { QMetaType::Double, 14 }, { QMetaType::Int, 15 },
        }}),
        // Signal 'ecgSnapshot'
        QtMocHelpers::SignalData<void(double, double, double, int, const QVariantList &)>(16, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Double, 12 }, { QMetaType::Double, 13 }, { QMetaType::Double, 14 }, { QMetaType::Int, 15 },
            { 0x80000000 | 17, 18 },
        }}),
        // Slot 'onDeviceDiscovered'
        QtMocHelpers::SlotData<void(const QBluetoothDeviceInfo &)>(19, 2, QMC::AccessPrivate, QMetaType::Void, {{
            { 0x80000000 | 20, 21 },
        }}),
        // Slot 'onScanFinished'
        QtMocHelpers::SlotData<void()>(22, 2, QMC::AccessPrivate, QMetaType::Void),
        // Slot 'onScanError'
        QtMocHelpers::SlotData<void()>(23, 2, QMC::AccessPrivate, QMetaType::Void),
        // Slot 'onServiceDiscovered'
        QtMocHelpers::SlotData<void(const QBluetoothUuid &)>(24, 2, QMC::AccessPrivate, QMetaType::Void, {{
            { 0x80000000 | 25, 26 },
        }}),
        // Slot 'onServiceStateChanged'
        QtMocHelpers::SlotData<void(QLowEnergyService::ServiceState)>(27, 2, QMC::AccessPrivate, QMetaType::Void, {{
            { 0x80000000 | 28, 29 },
        }}),
        // Slot 'onCharacteristicChanged'
        QtMocHelpers::SlotData<void(const QLowEnergyCharacteristic &, const QByteArray &)>(30, 2, QMC::AccessPrivate, QMetaType::Void, {{
            { 0x80000000 | 31, 32 }, { QMetaType::QByteArray, 9 },
        }}),
        // Slot 'onControllerError'
        QtMocHelpers::SlotData<void(QLowEnergyController::Error)>(33, 2, QMC::AccessPrivate, QMetaType::Void, {{
            { 0x80000000 | 34, 35 },
        }}),
        // Slot 'onControllerDisconnected'
        QtMocHelpers::SlotData<void()>(36, 2, QMC::AccessPrivate, QMetaType::Void),
        // Slot 'simulationTick'
        QtMocHelpers::SlotData<void()>(37, 2, QMC::AccessPrivate, QMetaType::Void),
        // Slot 'snapshotTick'
        QtMocHelpers::SlotData<void()>(38, 2, QMC::AccessPrivate, QMetaType::Void),
        // Method 'recentEcgSamples'
        QtMocHelpers::MethodData<QVariantList() const>(39, 2, QMC::AccessPublic, 0x80000000 | 17),
        // Method 'startScan'
        QtMocHelpers::MethodData<void()>(40, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'connectTo'
        QtMocHelpers::MethodData<void(int)>(41, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Int, 42 },
        }}),
        // Method 'disconnectDevice'
        QtMocHelpers::MethodData<void()>(43, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'startSimulation'
        QtMocHelpers::MethodData<void()>(44, 2, QMC::AccessPublic, QMetaType::Void),
        // Method 'stopSimulation'
        QtMocHelpers::MethodData<void()>(45, 2, QMC::AccessPublic, QMetaType::Void),
    };
    QtMocHelpers::UintData qt_properties {
        // property 'state'
        QtMocHelpers::PropertyData<QString>(46, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'deviceName'
        QtMocHelpers::PropertyData<QString>(47, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'errorText'
        QtMocHelpers::PropertyData<QString>(48, QMetaType::QString, QMC::DefaultPropertyFlags, 0),
        // property 'devices'
        QtMocHelpers::PropertyData<QVariantList>(49, 0x80000000 | 17, QMC::DefaultPropertyFlags | QMC::EnumOrFlag, 1),
        // property 'simulated'
        QtMocHelpers::PropertyData<bool>(50, QMetaType::Bool, QMC::DefaultPropertyFlags, 0),
        // property 'heartRate'
        QtMocHelpers::PropertyData<double>(51, QMetaType::Double, QMC::DefaultPropertyFlags, 2),
        // property 'respRate'
        QtMocHelpers::PropertyData<double>(52, QMetaType::Double, QMC::DefaultPropertyFlags, 2),
        // property 'temperature'
        QtMocHelpers::PropertyData<double>(53, QMetaType::Double, QMC::DefaultPropertyFlags, 2),
        // property 'avgHeartRate'
        QtMocHelpers::PropertyData<double>(54, QMetaType::Double, QMC::DefaultPropertyFlags, 2),
        // property 'activity'
        QtMocHelpers::PropertyData<int>(15, QMetaType::Int, QMC::DefaultPropertyFlags, 2),
        // property 'alert'
        QtMocHelpers::PropertyData<int>(55, QMetaType::Int, QMC::DefaultPropertyFlags, 2),
        // property 'ecgFilterOff'
        QtMocHelpers::PropertyData<bool>(56, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 3),
        // property 'streaming'
        QtMocHelpers::PropertyData<bool>(57, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 4),
        // property 'ecgSampleRate'
        QtMocHelpers::PropertyData<int>(58, QMetaType::Int, QMC::DefaultPropertyFlags | QMC::Constant),
        // property 'rrIntervalMs'
        QtMocHelpers::PropertyData<int>(59, QMetaType::Int, QMC::DefaultPropertyFlags, 2),
        // property 'ecgMillivolts'
        QtMocHelpers::PropertyData<double>(60, QMetaType::Double, QMC::DefaultPropertyFlags, 5),
    };
    QtMocHelpers::UintData qt_enums {
    };
    return QtMocHelpers::metaObjectData<BleManager, qt_meta_tag_ZN10BleManagerE_t>(QMC::MetaObjectFlag{}, qt_stringData,
            qt_methods, qt_properties, qt_enums);
}
Q_CONSTINIT const QMetaObject BleManager::staticMetaObject = { {
    QMetaObject::SuperData::link<QObject::staticMetaObject>(),
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN10BleManagerE_t>.stringdata,
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN10BleManagerE_t>.data,
    qt_static_metacall,
    nullptr,
    qt_staticMetaObjectRelocatingContent<qt_meta_tag_ZN10BleManagerE_t>.metaTypes,
    nullptr
} };

void BleManager::qt_static_metacall(QObject *_o, QMetaObject::Call _c, int _id, void **_a)
{
    auto *_t = static_cast<BleManager *>(_o);
    if (_c == QMetaObject::InvokeMetaMethod) {
        switch (_id) {
        case 0: _t->stateChanged(); break;
        case 1: _t->devicesChanged(); break;
        case 2: _t->vitalsChanged(); break;
        case 3: _t->ecgFilterChanged(); break;
        case 4: _t->streamingChanged(); break;
        case 5: _t->ecgSampleChanged(); break;
        case 6: _t->ecgSample((*reinterpret_cast<std::add_pointer_t<int>>(_a[1]))); break;
        case 7: _t->unexpectedDisconnect(); break;
        case 8: _t->snapshot((*reinterpret_cast<std::add_pointer_t<double>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4]))); break;
        case 9: _t->ecgSnapshot((*reinterpret_cast<std::add_pointer_t<double>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[2])),(*reinterpret_cast<std::add_pointer_t<double>>(_a[3])),(*reinterpret_cast<std::add_pointer_t<int>>(_a[4])),(*reinterpret_cast<std::add_pointer_t<QVariantList>>(_a[5]))); break;
        case 10: _t->onDeviceDiscovered((*reinterpret_cast<std::add_pointer_t<QBluetoothDeviceInfo>>(_a[1]))); break;
        case 11: _t->onScanFinished(); break;
        case 12: _t->onScanError(); break;
        case 13: _t->onServiceDiscovered((*reinterpret_cast<std::add_pointer_t<QBluetoothUuid>>(_a[1]))); break;
        case 14: _t->onServiceStateChanged((*reinterpret_cast<std::add_pointer_t<QLowEnergyService::ServiceState>>(_a[1]))); break;
        case 15: _t->onCharacteristicChanged((*reinterpret_cast<std::add_pointer_t<QLowEnergyCharacteristic>>(_a[1])),(*reinterpret_cast<std::add_pointer_t<QByteArray>>(_a[2]))); break;
        case 16: _t->onControllerError((*reinterpret_cast<std::add_pointer_t<QLowEnergyController::Error>>(_a[1]))); break;
        case 17: _t->onControllerDisconnected(); break;
        case 18: _t->simulationTick(); break;
        case 19: _t->snapshotTick(); break;
        case 20: { QVariantList _r = _t->recentEcgSamples();
            if (_a[0]) *reinterpret_cast<QVariantList*>(_a[0]) = std::move(_r); }  break;
        case 21: _t->startScan(); break;
        case 22: _t->connectTo((*reinterpret_cast<std::add_pointer_t<int>>(_a[1]))); break;
        case 23: _t->disconnectDevice(); break;
        case 24: _t->startSimulation(); break;
        case 25: _t->stopSimulation(); break;
        default: ;
        }
    }
    if (_c == QMetaObject::RegisterMethodArgumentMetaType) {
        switch (_id) {
        default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
        case 10:
            switch (*reinterpret_cast<int*>(_a[1])) {
            default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
            case 0:
                *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType::fromType< QBluetoothDeviceInfo >(); break;
            }
            break;
        case 13:
            switch (*reinterpret_cast<int*>(_a[1])) {
            default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
            case 0:
                *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType::fromType< QBluetoothUuid >(); break;
            }
            break;
        case 14:
            switch (*reinterpret_cast<int*>(_a[1])) {
            default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
            case 0:
                *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType::fromType< QLowEnergyService::ServiceState >(); break;
            }
            break;
        case 15:
            switch (*reinterpret_cast<int*>(_a[1])) {
            default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
            case 0:
                *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType::fromType< QLowEnergyCharacteristic >(); break;
            }
            break;
        case 16:
            switch (*reinterpret_cast<int*>(_a[1])) {
            default: *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType(); break;
            case 0:
                *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType::fromType< QLowEnergyController::Error >(); break;
            }
            break;
        }
    }
    if (_c == QMetaObject::IndexOfMethod) {
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::stateChanged, 0))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::devicesChanged, 1))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::vitalsChanged, 2))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::ecgFilterChanged, 3))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::streamingChanged, 4))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::ecgSampleChanged, 5))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)(int )>(_a, &BleManager::ecgSample, 6))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)()>(_a, &BleManager::unexpectedDisconnect, 7))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)(double , double , double , int )>(_a, &BleManager::snapshot, 8))
            return;
        if (QtMocHelpers::indexOfMethod<void (BleManager::*)(double , double , double , int , const QVariantList & )>(_a, &BleManager::ecgSnapshot, 9))
            return;
    }
    if (_c == QMetaObject::ReadProperty) {
        void *_v = _a[0];
        switch (_id) {
        case 0: *reinterpret_cast<QString*>(_v) = _t->state(); break;
        case 1: *reinterpret_cast<QString*>(_v) = _t->deviceName(); break;
        case 2: *reinterpret_cast<QString*>(_v) = _t->errorText(); break;
        case 3: *reinterpret_cast<QVariantList*>(_v) = _t->devices(); break;
        case 4: *reinterpret_cast<bool*>(_v) = _t->simulated(); break;
        case 5: *reinterpret_cast<double*>(_v) = _t->heartRate(); break;
        case 6: *reinterpret_cast<double*>(_v) = _t->respRate(); break;
        case 7: *reinterpret_cast<double*>(_v) = _t->temperature(); break;
        case 8: *reinterpret_cast<double*>(_v) = _t->avgHeartRate(); break;
        case 9: *reinterpret_cast<int*>(_v) = _t->activity(); break;
        case 10: *reinterpret_cast<int*>(_v) = _t->alert(); break;
        case 11: *reinterpret_cast<bool*>(_v) = _t->ecgFilterOff(); break;
        case 12: *reinterpret_cast<bool*>(_v) = _t->streaming(); break;
        case 13: *reinterpret_cast<int*>(_v) = _t->ecgSampleRate(); break;
        case 14: *reinterpret_cast<int*>(_v) = _t->rrIntervalMs(); break;
        case 15: *reinterpret_cast<double*>(_v) = _t->ecgMillivolts(); break;
        default: break;
        }
    }
    if (_c == QMetaObject::WriteProperty) {
        void *_v = _a[0];
        switch (_id) {
        case 11: _t->setEcgFilterOff(*reinterpret_cast<bool*>(_v)); break;
        case 12: _t->setStreaming(*reinterpret_cast<bool*>(_v)); break;
        default: break;
        }
    }
}

const QMetaObject *BleManager::metaObject() const
{
    return QObject::d_ptr->metaObject ? QObject::d_ptr->dynamicMetaObject() : &staticMetaObject;
}

void *BleManager::qt_metacast(const char *_clname)
{
    if (!_clname) return nullptr;
    if (!strcmp(_clname, qt_staticMetaObjectStaticContent<qt_meta_tag_ZN10BleManagerE_t>.strings))
        return static_cast<void*>(this);
    return QObject::qt_metacast(_clname);
}

int BleManager::qt_metacall(QMetaObject::Call _c, int _id, void **_a)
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
            qt_static_metacall(this, _c, _id, _a);
        _id -= 26;
    }
    if (_c == QMetaObject::ReadProperty || _c == QMetaObject::WriteProperty
            || _c == QMetaObject::ResetProperty || _c == QMetaObject::BindableProperty
            || _c == QMetaObject::RegisterPropertyMetaType) {
        qt_static_metacall(this, _c, _id, _a);
        _id -= 16;
    }
    return _id;
}

// SIGNAL 0
void BleManager::stateChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 0, nullptr);
}

// SIGNAL 1
void BleManager::devicesChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 1, nullptr);
}

// SIGNAL 2
void BleManager::vitalsChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 2, nullptr);
}

// SIGNAL 3
void BleManager::ecgFilterChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 3, nullptr);
}

// SIGNAL 4
void BleManager::streamingChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 4, nullptr);
}

// SIGNAL 5
void BleManager::ecgSampleChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 5, nullptr);
}

// SIGNAL 6
void BleManager::ecgSample(int _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 6, nullptr, _t1);
}

// SIGNAL 7
void BleManager::unexpectedDisconnect()
{
    QMetaObject::activate(this, &staticMetaObject, 7, nullptr);
}

// SIGNAL 8
void BleManager::snapshot(double _t1, double _t2, double _t3, int _t4)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 8, nullptr, _t1, _t2, _t3, _t4);
}

// SIGNAL 9
void BleManager::ecgSnapshot(double _t1, double _t2, double _t3, int _t4, const QVariantList & _t5)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 9, nullptr, _t1, _t2, _t3, _t4, _t5);
}
QT_WARNING_POP
