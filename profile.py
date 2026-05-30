from enum import Enum
from register import ModbusRegister, RegisterType, DataType, Encoding, get_register
from pymodbus.device import ModbusDeviceIdentification
from pymodbus.version import version
from utils import log, get_local_ip

# IP address and port for server & client
IP_CHARGER = get_local_ip()
IP_METER = get_local_ip()
IP_VEHICLE = get_local_ip()
PORT_CHARGER = 502
PORT_METER = 503
PORT_VEHICLE = 504
COM_PORT_SERVER = 'COM2'
COM_PORT_CLIENT = 'COM1'
TIMEOUT = 0.1
BAUDRATE = 19200


class State(Enum):
    DISCONNECTED = 0
    CONNECTED = 1
    CHARGING = 2


class Protocol(Enum):
    TCP = 0
    RTU = 1
    RTU_OVER_TCP = 2


class Profile(Enum):
    INVALID = -1
    DEBUG = 0
    GO_ECHARGER = 1
    HEIDELBERG = 2
    HEIDELBERG_TCP = 3
    WALLBE = 4
    GENERIC_METER = 10
    E3DC = 11
    GENERIC_CAR = 20

    def is_charger(self):
        if self in [Profile.DEBUG, Profile.GO_ECHARGER, Profile.HEIDELBERG, Profile.HEIDELBERG_TCP, Profile.WALLBE]:
            return True
        else:
            return False

    def is_meter(self):
        if self in [Profile.GENERIC_METER, Profile.E3DC]:
            return True
        else:
            return False

    def is_vehicle(self):
        if self in [Profile.GENERIC_CAR]:
            return True
        else:
            return False

    def get_ip(self):
        if self.is_charger():
            return IP_CHARGER
        elif self.is_meter():
            return IP_METER
        elif self.is_vehicle():
            return IP_VEHICLE

    def get_port(self):
        if self.is_charger():
            return PORT_CHARGER
        elif self.is_meter():
            return PORT_METER
        elif self.is_vehicle():
            return PORT_VEHICLE

    def get_protocol(self):
        if self.value == Profile.HEIDELBERG.value:
            return Protocol.RTU
        elif self.value == Profile.HEIDELBERG_TCP.value:
            return Protocol.RTU_OVER_TCP
        else:
            return Protocol.TCP

    # returns a list containing all profile names (lowercase)
    def get_names(self):
        if self.value == Profile.DEBUG.value:
            return [self.name.lower(), 'd']
        elif self.value == Profile.GO_ECHARGER.value:
            return [self.name.lower(), 'goe', 'go-e', 'go_e', 'go-echarger', 'goecharger', 'g']
        elif self.value == Profile.HEIDELBERG.value:
            return [self.name.lower(), 'heidelberg', 'h']
        elif self.value == Profile.HEIDELBERG_TCP.value:
            return [self.name.lower(), 'heidelberg-tcp', 'heidelbergtcp', 'h-tcp', 'htcp', 'h_tcp']
        elif self.value == Profile.WALLBE.value:
            return [self.name.lower(), 'wallbe-pro', 'wallbe-eco', 'w']
        elif self.value != Profile.INVALID.value:
            return [self.name.lower()]
        else:
            return [Profile.INVALID.name.lower(), 'invalid']

    def get_identity(self):
        identity = ModbusDeviceIdentification()
        if self.value == Profile.DEBUG.value:
            identity.VendorName = 'Debug'
            identity.ProductCode = ''
            identity.VendorUrl = ''
            identity.ProductName = 'test'
            identity.ModelName = 'test'
            identity.MajorMinorRevision = version.short()
        elif self.value == Profile.GO_ECHARGER.value:
            identity.VendorName = 'go-e GmbH'
            identity.ProductCode = ''
            identity.VendorUrl = 'https://go-e.co/'
            identity.ProductName = 'go-eCharger'
            identity.ModelName = 'go-eCharger'
            identity.MajorMinorRevision = version.short()
        elif self.value == Profile.HEIDELBERG.value or self.value == Profile.HEIDELBERG_TCP.value:
            identity.VendorName = 'Heidelberg Engineering GmbH'
            identity.ProductCode = ''
            identity.VendorUrl = 'https://www.heidelberg-wallbox.eu/'
            identity.ProductName = 'Heidelberg Wallbox Energy Control'
            identity.ModelName = 'Heidelberg Wallbox Energy Control'
            identity.MajorMinorRevision = version.short()
        elif self.value == Profile.WALLBE.value:
            identity.VendorName = 'Compleo Charging Solutions AG'
            identity.ProductCode = ''
            identity.VendorUrl = 'https://www.wallbe.de/'
            identity.ProductName = 'Wallbe Eco/Pro'
            identity.ModelName = 'Wallbe Eco/Pro'
            identity.MajorMinorRevision = version.short()
        else:
            identity.VendorName = ''
            identity.ProductCode = ''
            identity.VendorUrl = ''
            identity.ProductName = ''
            identity.ModelName = ''
            identity.MajorMinorRevision = version.short()
        return identity

    def get_registers(self):
        if self.value == Profile.DEBUG.value:
            registers = [
                ModbusRegister(name="TEST1", size=1, address=1, value=1,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Input register of size 1"),

                ModbusRegister(name="TEST2", size=2, address=10, value=1000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Input register of size 2"),

                ModbusRegister(name="TEST3", size=4, address=20, value=250000,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Holding register of size 4"),

                ModbusRegister(name="TEST4", size=4, address=25, value=1450000,
                               register_type=RegisterType.HOLDING_REGISTER, word_order=Encoding.LittleEndian,
                               desc="Holding register of size 4 with Little Endian"),

                ModbusRegister(name="TEST5", size=1, address=30, value="ab",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="ASCII input register of size 1", datatype=DataType.ASCII),

                ModbusRegister(name="TEST6", size=5, address=40, value="localhost",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="ASCII input register of size 5", datatype=DataType.ASCII)
            ]
        elif self.value == Profile.GO_ECHARGER.value:
            registers = [
                ModbusRegister(name="CAR_STATE", size=1, address=100, value=1,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Status PWM signaling"),

                ModbusRegister(name="PP_CABLE", size=1, address=101, value=13,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="FWV", size=2, address=105, value="1000",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="", datatype=DataType.ASCII),

                ModbusRegister(name="ERROR", size=1, address=107, value=10,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="VOLT_L1", size=2, address=108, value=238,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="VOLT_L2", size=2, address=110, value=8,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="VOLT_L3", size=2, address=112, value=258,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="AMP_L1", size=2, address=114, value=123,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="AMP_L2", size=2, address=116, value=123,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="AMP_L3", size=2, address=118, value=123,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_TOTAL", size=2, address=120, value=360,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Total power in 0.01kW (360 corresponds to 3.6kW)"),

                ModbusRegister(name="ENERGY_TOTAL", size=2, address=128, value=3000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Total power in 0.01kW (360 corresponds to 3.6kW)"),

                ModbusRegister(name="ENERGY_CHARGE", size=2, address=132, value=100000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Amount of energy charged in Deca-Watt-Seconds\nExample: 100, 000 means"
                                    " 1, 000, 000 Ws (= 277Wh = 0.277kWh) were loaded in this charging process."),

                ModbusRegister(name="VOLT_N", size=2, address=144, value=230,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_L1", size=2, address=146, value=36,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_L2", size=2, address=148, value=36,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_L3", size=2, address=150, value=36,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_FACTOR_L1", size=2, address=152, value=64,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_FACTOR_L2", size=2, address=154, value=64,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_FACTOR_L3", size=2, address=156, value=64,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="POWER_FACTOR_N", size=2, address=158, value=64,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="ADAPTER_INPUT", size=1, address=202, value=1,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="UNLOCKED_BY", size=1, address=203, value=1,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="PHASES", size=1, address=205, value=0xC,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="MAC", size=3, address=301, value=0x0A0B0C,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="SNR", size=6, address=304, value="148378457553",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="", datatype=DataType.ASCII),

                ModbusRegister(name="HOSTNAME", size=5, address=310, value="localhost",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="", datatype=DataType.ASCII),

                ModbusRegister(name="IP", size=4, address=315, values_list=[192, 168, 178, 34],
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="SUBNET", size=4, address=319, values_list=[255, 255, 255, 0],
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="GATEWAY", size=4, address=323, values_list=[192, 168, 178, 1],
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="ALLOW", size=1, address=200, value=1,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="ACCESS_STATE", size=1, address=201, value=2,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="CABLE_LOCK_MODE", size=1, address=204, value=1,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="LED_BRIGHTNESS", size=1, address=206, value=255,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="LED_SAVE_ENERGY", size=1, address=207, value=1,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="ELECTRICITY_PRICES_HOURS", size=1, address=208, value=2,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="ELECTRICITY_PRICES_FINISHED", size=1, address=209, value=7,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="ELECTRICITY_PRICES_ZONE", size=1, address=210, value=1,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_MAX", size=1, address=211, value=20,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_L1", size=1, address=212, value=6,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_L2", size=1, address=213, value=12,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_L3", size=1, address=214, value=30,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_L4", size=1, address=215, value=18,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_L5", size=1, address=216, value=0,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="CLOUD_DISABLED", size=1, address=217, value=0,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="NORWAY_MODE", size=1, address=218, value=0,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_VOLATILE", size=1, address=299, value=16,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc=""),

                ModbusRegister(name="AMPERE_EEPROM", size=1, address=300, value=16,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="")
            ]
        elif self.value == Profile.HEIDELBERG.value or self.value == Profile.HEIDELBERG_TCP.value:
            registers = [

                ModbusRegister(name="FIRMWARE", size=2, address=1, value=0x12345678,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Register for EVCC"),

                ModbusRegister(name="VERSION", size=1, address=4, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Modbus Register-Layouts Version"),

                ModbusRegister(name="CHARGING_STATE", size=1, address=5, value=2,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Charging state"),

                ModbusRegister(name="L1_CURRENT", size=1, address=6, value=16,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="L1 - Current RMS"),

                ModbusRegister(name="L2_CURRENT", size=1, address=7, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="L2 - Current RMS"),

                ModbusRegister(name="L3_CURRENT", size=1, address=8, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="L3 - Current RMS"),

                ModbusRegister(name="PCB_TEMP", size=1, address=9, value=325,
                               register_type=RegisterType.INPUT_REGISTER, datatype=DataType.INT,
                               desc="PCB Temperature"),

                ModbusRegister(name="L1_VOLT", size=1, address=10, value=230,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Voltage L1 - N rms in Volt"),

                ModbusRegister(name="L2_VOLT", size=1, address=11, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Voltage L2 - N rms in Volt"),

                ModbusRegister(name="L3_VOLT", size=1, address=12, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Voltage L3 - N rms in Volt"),

                ModbusRegister(name="EXTERN_LOCK_STATE", size=1, address=13, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Extern Lock State"),

                ModbusRegister(name="POWER", size=1, address=14, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Power (L1+L2+L3) in VA"),

                ModbusRegister(name="ENERGY_POWERON", size=2, address=15, value=1000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Energy since PowerOn"),

                ModbusRegister(name="ENERGY_INSTALL", size=2, address=17, value=1000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Energy since Installation"),

                ModbusRegister(name="MAX_CURRENT", size=1, address=100, value=16,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Hardware configuration maximal current (A)"),

                ModbusRegister(name="MIN_CURRENT", size=1, address=101, value=6,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Hardware configuration minimal current (A)"),

                ModbusRegister(name="LOGISTIC", size=32, address=102, value="Logistic",
                               register_type=RegisterType.INPUT_REGISTER, datatype=DataType.ASCII,
                               desc="Logistic - reserved manufacturer"),

                ModbusRegister(name="HW_VARIANT", size=1, address=200, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Hardware-Variant - reserved manufacturer"),

                ModbusRegister(name="SW_SVN", size=1, address=203, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Application Software svn-revNo - reserved manufacturer"),

                ModbusRegister(name="SUPPORT", size=19, address=300, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Support Diagnostic Data - reserved manufacturer"),

                ModbusRegister(name="ERROR", size=319, address=500, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="640 Bytes Error Memory - reserved manufacturer"),

                ModbusRegister(name="TIMEOUT", size=1, address=257, value=15000,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="ModBus-Master WatchDog Timeout in ms"),

                ModbusRegister(name="STANDBY", size=1, address=258, value=0,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Standby Function Control (Power Saving if no car plugged)"),

                ModbusRegister(name="REMOTE_LOCK", size=1, address=259, value=1,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Remote lock (only if extern lock unlocked)"),

                ModbusRegister(name="CURRENT_COMMAND", size=1, address=261, value=0,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Maximal current command (0.1 A)"),

                ModbusRegister(name="FAILSAFE_CURRENT", size=1, address=262, value=16,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="FailSafe Current configuration (in case loss of Modbus communication)")

            ]
        elif self.value == Profile.WALLBE.value:
            registers = [
                ModbusRegister(name="STATUS", size=1, address=100, value="A",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Status: A= standby, B= vehicle detected,  C= ready (charging)"
                                    "D= with ventilation, E= no power (shut off), F= error",
                               datatype=DataType.ASCII),

                ModbusRegister(name="PROXIMITY_PLUG", size=1, address=101, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc=""),

                ModbusRegister(name="LOAD_TIME", size=2, address=102, value=3600,
                               register_type=RegisterType.INPUT_REGISTER, word_order=Encoding.LittleEndian,
                               desc=""),

                ModbusRegister(name="DIP_SWITCH", size=1, address=104, value=0,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="DIP-switch Configuration"),

                ModbusRegister(name="VERSION", size=2, address=105, value=1000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Firmware version"),

                ModbusRegister(name="ERROR", size=1, address=107, value=0x2,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Error Codes: 0x0 to 0xE"),

                ModbusRegister(name="V1", size=2, address=108, value=230,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Voltage V1 [V]"),

                ModbusRegister(name="V2", size=2, address=110, value=230,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Voltage V2 [V]"),

                ModbusRegister(name="V3", size=2, address=112, value=230,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Voltage V3 [V]"),

                ModbusRegister(name="I1", size=2, address=114, value=10,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I1 [A]"),

                ModbusRegister(name="I2", size=2, address=116, value=10,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I2 [A]"),

                ModbusRegister(name="I3", size=2, address=118, value=10,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I3 [A]"),

                ModbusRegister(name="ACTIVE_POWER", size=2, address=120, value=3700,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Active Power [W]"),

                ModbusRegister(name="REACTIVE_POWER", size=2, address=122, value=300,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Reactive Power [W]"),

                ModbusRegister(name="APPARENT_POWER", size=2, address=124, value=1300,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Apparent Power [W]"),

                ModbusRegister(name="ACTIVE_FACTOR", size=2, address=126, value=1,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM active factor - cos(phi)"),

                ModbusRegister(name="ENERGY_STARTUP", size=2, address=128, value=1000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Energy since Startup [kWh]"),

                ModbusRegister(name="MAX_POWER", size=2, address=130, value=11000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM maximum Power (actual charge) [W]"),

                ModbusRegister(name="LOAD_ENERGY", size=2, address=132, value=3000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM active Load Energy [kWh]"),

                ModbusRegister(name="NET_FREQ", size=2, address=134, value=100000,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Net-Frequency [Hz]"),

                ModbusRegister(name="I1_MAX", size=2, address=136, value=16,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I1 max"),

                ModbusRegister(name="I2_MAX", size=2, address=138, value=16,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I2 max"),

                ModbusRegister(name="I3_MAX", size=2, address=140, value=16,
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="EM Current I3 max"),

                ModbusRegister(name="FIRMWARE", size=6, address=149, value="abc",
                               register_type=RegisterType.INPUT_REGISTER,
                               byte_order=Encoding.LittleEndian,
                               desc="Firmware", datatype=DataType.ASCII),

                ModbusRegister(name="CHARGE_ENABLE", size=1, address=400, value=0,
                               register_type=RegisterType.COIL,
                               desc="Charge Enable"),

                ModbusRegister(name="MAX_CURRENT", size=1, address=528, value=16,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Maximal Charging Current"),

                ModbusRegister(name="ENERGY_DEC", size=1, address=904, value=2000,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Energy Decimals")

            ]
        elif self.value == Profile.E3DC.value:
            registers = [
                ModbusRegister(name="HOME_POWER", size=2, address=40073, value=5000,
                               register_type=RegisterType.HOLDING_REGISTER, word_order=Encoding.LittleEndian,
                               desc="Home Consumption Power (W)"),

                ModbusRegister(name="PV_POWER", size=2, address=40067, value=8000,
                               register_type=RegisterType.HOLDING_REGISTER, word_order=Encoding.LittleEndian,
                               desc="Photovoltaics Power (W)"),

                ModbusRegister(name="BATTERY_POWER", size=2, address=40069, value=1000,
                               register_type=RegisterType.HOLDING_REGISTER, word_order=Encoding.LittleEndian,
                               desc="Battery Power (W)"),

                ModbusRegister(name="BATTERY_SOC", size=1, address=40082, value=50,
                               register_type=RegisterType.HOLDING_REGISTER, word_order=Encoding.LittleEndian,
                               desc="Battery State of Charge in %")
            ]
        elif self.value == Profile.GENERIC_METER.value:
            registers = [
                ModbusRegister(name="GRID_POWER", size=2, address=10000, value=5000,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Grid Consumption Power (W)"),

                ModbusRegister(name="PV_POWER", size=2, address=10002, value=2000,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Photovoltaics Power (W)"),

                ModbusRegister(name="BATTERY_POWER", size=2, address=10004, value=0,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Battery Power (W)"),

                ModbusRegister(name="BATTERY_SOC", size=1, address=10006, value=0,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Battery State of Charge in %")
            ]
        elif self.value == Profile.GENERIC_CAR.value:
            registers = [
                ModbusRegister(name="VEHICLE_SOC", size=1, address=20000, value=72,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Vehicle Battery State of Charge in %"),

                ModbusRegister(name="VEHICLE_STATUS", size=1, address=20001, value="A",
                               register_type=RegisterType.INPUT_REGISTER,
                               desc="Vehicle Charge Status", datatype=DataType.ASCII),

                ModbusRegister(name="VEHICLE_RANGE", size=1, address=20002, value=150,
                               register_type=RegisterType.HOLDING_REGISTER, datatype=DataType.INT,
                               desc="Electric Range (km)"),

                ModbusRegister(name="VEHICLE_CAPACITY", size=2, address=20003, value=1000,
                               register_type=RegisterType.HOLDING_REGISTER,
                               desc="Vehicle Battery Capacity (Wh)")
            ]
        else:
            registers = None
        return registers

    # Register: Remaining charging time
    def get_load_time_register(self):
        if self == Profile.WALLBE:
            return get_register("LOAD_TIME", self)
        else:
            log.debug("Load Time not implemented on profile " + self.name)
            return None

    # Register: status of charger and vehicle
    def get_state_register(self):
        if self == Profile.WALLBE:
            return get_register("STATUS", self)
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return get_register("CHARGING_STATE", self)
        elif self == Profile.GO_ECHARGER:
            return get_register("CAR_STATE", self)
        else:
            log.debug("Vehicle State not implemented on profile " + self.name)
            return None

    # state: State
    def get_state_values(self, state=None):
        values = [None] * 3
        if self == Profile.WALLBE:
            values[State.DISCONNECTED.value] = ["A"]
            values[State.CONNECTED.value] = ["B"]
            values[State.CHARGING.value] = ["C"]
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            values[State.DISCONNECTED.value] = [2, 3]
            values[State.CONNECTED.value] = [4, 5, 6]
            values[State.CHARGING.value] = [7]
        elif self == Profile.GO_ECHARGER:
            values[State.DISCONNECTED.value] = [1, 0]
            values[State.CONNECTED.value] = [3, 4]
            values[State.CHARGING.value] = [2]
        if state is not None and 0 <= state.value <= 2:
            return values[state.value]
        elif state is None:
            return values
        else:
            return None

    # Register: "set point" of current to provide
    def get_current_command_register(self):
        if self == Profile.WALLBE:
            return get_register("MAX_CURRENT", self)
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return get_register("CURRENT_COMMAND", self)
        elif self == Profile.GO_ECHARGER:
            return get_register("AMPERE_EEPROM", self)
        else:
            log.debug("Command current not implemented on profile " + self.name)
            return None

    def current_command_scale(self):
        if self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP: # conversion from [1 = 0.1A] to [1 = 1A]
            return 0.1
        else:
            return 1

    # Register: "enable" signal
    def get_enable_register(self):
        if self == Profile.WALLBE:
            return get_register("CHARGE_ENABLE", self)
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return get_register("STANDBY", self)
        elif self == Profile.GO_ECHARGER:
            return get_register("ALLOW", self)
        else:
            log.debug("Command current not implemented on profile " + self.name)
            return None

    def enable_value(self):
        if self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return 4
        else:
            return 1

    def disable_value(self):
        return 0

    # max current supported by the hardware
    def get_max_current_register(self):
        if self == Profile.WALLBE:
            return get_register("I1_MAX", self)
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return get_register("MAX_CURRENT", self)
        elif self == Profile.GO_ECHARGER:
            return get_register("AMPERE_MAX", self)
        else:
            log.debug("Max current not defined on profile " + self.name)
            return None

    # Register: actual charge power
    def get_charge_power_register(self):
        if self == Profile.WALLBE:
            return get_register("ACTIVE_POWER", self)
        elif self == Profile.HEIDELBERG or self == Profile.HEIDELBERG_TCP:
            return get_register("POWER", self)
        elif self == Profile.GO_ECHARGER:
            return get_register("POWER_TOTAL", self)
        else:
            log.debug("Charge power not defined on profile " + self.name)
            return None

    def charge_power_scale(self):
        if self == Profile.GO_ECHARGER:  # conversion from [1 = 10W] to [1 = 1W]
            return 10
        else:
            return 1

    # Register: Vehicle State of Charge (%)
    def get_vehicle_soc_register(self):
        if self == Profile.GENERIC_CAR:
            return get_register("VEHICLE_SOC", self)
        else:
            log.debug("Vehicle State of Charge not defined on profile " + self.name)
            return None

    # Register: Vehicle Capacity (Wh)
    def get_vehicle_capacity_register(self):
        if self == Profile.GENERIC_CAR:
            return get_register("VEHICLE_CAPACITY", self)
        else:
            log.debug("Vehicle Capacity not defined on profile " + self.name)
            return None


# select a profile with a string input (arg), returns the corresponding profile
def get_profile(arg):
    for p in Profile:
        if arg.lower() in p.get_names():
            return p
    log.error(arg + " is not a valid profile.")
    return Profile.INVALID
