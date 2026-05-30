from enum import Enum
from utils import log, to_ascii, ascii_list_str, is_int, to_string, reverse_bytes, reverse_list, \
    to_signed_int, to_unsigned_int


class RegisterType(Enum):
    COIL = 1
    DISCRETE_INPUT = 2
    HOLDING_REGISTER = 3
    INPUT_REGISTER = 4


class DataType(Enum):
    INT = -1  # signed integer
    UINT = 0  # unsigned integer
    ASCII = 1  # ascii string


class DataFormat(Enum):
    DECIMAL = 10
    HEXADECIMAL = 16
    BINARY = 2
    TEXT = 128


class Encoding(str, Enum):
    BigEndian = 'big'  # highest bits first
    LittleEndian = 'little'  # lowest bits first

    def __str__(self) -> str:
        return str.__str__(self)


# get the register's name from its first address
# address: int
# profiles: list of Profile
def get_register_name(address, profiles):
    for p in profiles:
        if p is not None and p.value != -1:
            for reg in p.get_registers():
                if reg.address == address:
                    return reg.name
    log.error("No register found at starting address " + str(address) + " for " + to_string(profiles))
    return None


# register_name: string
# profiles: list of Profile
# returns the profile to which the register belongs from the input profile list (profiles)
def get_register_profile(register_name, profiles):
    for p in profiles:
        if p is not None and p.value != -1:
            for reg in p.get_registers():
                if reg.name == register_name:
                    return p
    log.error("Register " + register_name + " can not be found in " + to_string(profiles))
    return None


# returns the register corresponding to the name given (register_name: string)
# returns None if no register with this name was found in the profile
# register_name: string
# profile: Profile
def get_register(register_name, profile):
    if isinstance(register_name, str):
        for reg in profile.get_registers():
            if register_name.lower() == reg.name.lower():
                return reg
        log.error("Register " + register_name + " does not exist")
    return None


class ModbusRegister:

    # Fields
    # name = "register"
    # size: int - number of addresses
    # address: int - starting address
    # address_list: list of int - contains all used addresses of the register
    # value: int or string
    # values_list: list of int that is actually read and written by the Modbus server -
    # (use method ascii_list_str to convert into a list of strings)
    # register_type: RegisterType
    # desc: string - description
    # word_order: Encoding - example: 0xAB 0xCD 0xEF will become 0xEF 0xCD 0xAB if LittleEndian
    # byte_order: Encoding - example: 0xABCDEF will become 0xEFCDAB if LittleEndian
    # datatype = DataType
    # display_format = DataFormat - default display format, will be DataFormat.TEXT if datatype is DataType.ASCII
    # read_separately : boolean - values at each address are displayed separate from each other by default
    # bits: number of bits per address, defined by register_type

    # argument values_list can be set as a list of strings despite the field values_list being a list of int
    def __init__(self, name, size, address, value=0, register_type=RegisterType.INPUT_REGISTER, desc="",
                 values_list=None, word_order=Encoding.BigEndian, byte_order=Encoding.BigEndian,
                 datatype=DataType.UINT, dataformat=None):

        self.name = name
        self.size = size
        self.address = address
        self.address_list = [address + i for i in range(size)]
        self.value = 0
        self.values_list = None
        self.bits = 0
        self.register_type = register_type
        self.desc = desc
        self.word_order = word_order
        self.byte_order = byte_order
        self.datatype = datatype
        self.dataformat = dataformat
        self.read_separately = False

        if dataformat is None:
            self.dataformat = DataFormat.TEXT if self.datatype == DataType.ASCII else DataFormat.DECIMAL

        if values_list is not None:
            self.read_separately = True

        if self.register_type == RegisterType.INPUT_REGISTER or self.register_type == RegisterType.HOLDING_REGISTER:
            self.bits = 16
        elif self.register_type == RegisterType.COIL or self.register_type == RegisterType.DISCRETE_INPUT:
            self.bits = 1

        self.set_values(value, values_list, dataformat=self.dataformat)

    # encodes a value into values that fit into the register over several addresses
    # reads self.value: int or string
    # writes self.values_list: list of int
    def __encode(self):
        self.values_list = []

        nb_bytes = (self.size * self.bits) // 8
        nb_bytes += (0 if self.bits % 8 == 0 else 1)

        if self.size == 1:
            value = self.value

            if self.datatype == DataType.INT:
                value = to_unsigned_int(self.value, nb_bytes)
            elif self.datatype == DataType.ASCII and isinstance(value, str):
                value = to_ascii(value)

            if self.byte_order == Encoding.LittleEndian:
                value = reverse_bytes(value, nb_bytes)

            if isinstance(self.value, int):
                self.values_list = [value]
            elif isinstance(self.value, str):
                self.values_list = [to_ascii(self.value[0:self.bits // 8])]
        else:
            if isinstance(self.value, int):
                value = self.value
                if self.datatype == DataType.INT:
                    value = to_unsigned_int(self.value, nb_bytes)
                temp_list = []
                if self.word_order == Encoding.BigEndian:
                    temp_list = [(value & ((2 ** self.bits) - 1) << (self.bits * (self.size - 1 - i)))
                                 >> (self.bits * (self.size - 1 - i)) for i in range(self.size)]
                elif self.word_order == Encoding.LittleEndian:
                    temp_list = [(value & ((2 ** self.bits) - 1) << (self.bits * i)) >> (self.bits * i)
                                 for i in range(self.size)]
                for i in range(len(temp_list)):
                    if self.byte_order == Encoding.LittleEndian:
                        self.values_list.append(reverse_bytes(temp_list[i], nb_bytes))
                    else:
                        self.values_list.append(temp_list[i])

            elif isinstance(self.value, str):
                # ASCII characters are encoded over 8 bits
                if self.bits % 8 == 0:

                    temp_list = []
                    chars_per_address = self.bits // 8
                    for i in range(self.size):
                        temp_list.append(to_ascii(self.value[chars_per_address * i: chars_per_address * (i + 1)]))

                    if self.byte_order == Encoding.LittleEndian:
                        for i in range(self.size):
                            temp_list[i] = reverse_bytes(temp_list[i], chars_per_address)

                    if self.word_order == Encoding.BigEndian:
                        self.values_list = temp_list.copy()

                    elif self.word_order == Encoding.LittleEndian:
                        self.values_list = reverse_list(temp_list)

                        # Should not happen
                    if len(self.values_list) != self.size:
                        log.warning("Values stored exceed the size of register " + self.name)

                else:
                    log.error("Could not encode ascii text into " + str(self.bits) + " bits registers")
            else:
                log.error("Could not encode value \"" + str(self.value) + "\": is neither an int nor a string")

    # decode values into a single value
    # reads self.values_list: list of int
    # writes self.value: int or string
    # dataformat: DataFormat - set to DataFormat.DECIMAL will for example enforce return value as an int
    # despite the register having the datatype ASCII. By default, dataformat will take the value of self.display_format
    def __decode(self, dataformat=None):

        value = 0
        nb_bytes = (self.size * self.bits) // 8
        nb_bytes += (0 if self.bits % 8 == 0 else 1)

        if dataformat is None:
            dataformat = self.dataformat
        else:
            dataformat = DataFormat.TEXT if self.datatype == DataType.ASCII else DataFormat.DECIMAL

        if dataformat == DataFormat.DECIMAL or dataformat == DataFormat.HEXADECIMAL or dataformat == DataFormat.BINARY:

            if self.size == 1:
                if self.bits <= 8:
                    value = self.values_list[0]
                else:
                    if self.byte_order == Encoding.LittleEndian:
                        value = reverse_bytes(self.values_list[0], nb_bytes)
                    else:
                        value = self.values_list[0]

            else:
                temp_list = []
                if self.word_order == Encoding.BigEndian:
                    temp_list = self.values_list.copy()
                elif self.word_order == Encoding.LittleEndian:
                    temp_list = reverse_list(self.values_list)
                for i in range(self.size):
                    if self.byte_order == Encoding.LittleEndian:
                        temp_list[i] = reverse_bytes(temp_list[i], nb_bytes)
                    value += temp_list[i] << self.bits * (self.size - 1 - i)

            if self.datatype == DataType.INT:
                self.value = to_signed_int(value, nb_bytes)
            elif self.datatype == DataType.UINT:
                self.value = value

        elif dataformat == DataFormat.TEXT:

            temp_list = []
            if self.word_order == Encoding.BigEndian:
                temp_list = self.values_list.copy()
            elif self.word_order == Encoding.LittleEndian:
                temp_list = reverse_list(self.values_list)
            if self.byte_order == Encoding.LittleEndian:
                for i in range(self.size):
                    temp_list[i] = reverse_bytes(temp_list[i], nb_bytes)

            self.value = to_string(ascii_list_str(temp_list), separator="")

    # returns a pre-formatted string corresponding to the register's address(es)
    def get_address(self):
        if self.size > 1:
            return "@[" + str(self.address_list[0]) + "-" + str(self.address_list[self.size - 1]) + "] "
        elif self.size == 1:
            return "@[" + str(self.address) + "] "

    # sets the values and if context is not None writes them on the server side
    # uses either value for a single value or values for a list of values
    # context: ModbusSlaveContext
    # dataformat: format of input values
    def set_values(self, value=0, values=None, context=None, dataformat=None):

        if dataformat is None:
            dataformat = self.dataformat

        if values is not None:

            # register size check
            if self.size != len(values):
                log.warning("Incorrect number of values given, should be " + str(self.size) + " instead of " +
                            str(len(values)) + ". Additional values will be ignored")

            self.values_list = []

            for i in range(self.size):

                if dataformat == DataFormat.DECIMAL or dataformat == DataFormat.HEXADECIMAL \
                        or dataformat == DataFormat.BINARY:

                    if isinstance(values[i], int):
                        if values[i] >= 0:
                            self.values_list.append(values[i])
                        else:
                            log.error("Negative values not allowed: " + str(values[i]))
                        self.values_list.append(values[i])
                    elif isinstance(values[i], str):
                        if is_int(values[i], dataformat.value):
                            if int(values[i], dataformat.value) >= 0:
                                self.values_list.append(int(values[i], dataformat.value))
                            else:
                                log.error("Negative values not allowed: " + values[i])
                        elif values[i].lower() == "true":
                            self.values_list.append(1)
                        elif values[i].lower() == "false":
                            self.values_list.append(0)
                        else:
                            log.error("Value \"" + values[i] + "\" can not be cast into int. "
                                                               "Will be set to 0 instead.")
                            self.values_list.append(0)

                elif dataformat == DataFormat.TEXT:

                    if isinstance(values[i], int):
                        self.values_list.append(to_ascii(str(values[i])))
                    elif isinstance(values[i], str):
                        self.values_list.append(to_ascii(values[i]))

            self.__decode()

        else:
            if dataformat == DataFormat.DECIMAL or dataformat == DataFormat.HEXADECIMAL \
                    or dataformat == DataFormat.BINARY:

                if isinstance(value, str):
                    if is_int(value, dataformat.value):
                        value = int(value, dataformat.value)
                    elif value.lower() == "true":
                        value = 1
                    elif value.lower() == "false":
                        value = 0
                    else:
                        log.error("Value \"" + value + "\" can not be cast into int. Will be set to 0 instead.")
                        value = 0

                if isinstance(value, int):

                    if self.datatype == DataType.UINT or self.datatype == DataType.INT:
                        min_value = 0
                        max_value = (2 ** (self.size * self.bits)) - 1
                        if self.datatype == DataType.INT:  # since negative input is allowed
                            min_value = - (2 ** (self.size * self.bits - 1))
                        if value > max_value:
                            log.error("Exceeding maximum value allowed by the size of the register " + self.name)
                            log.warning("Register value will be set to " + str(max_value))
                            self.value = max_value
                        elif value < min_value:
                            log.error("Exceeding minimum value allowed by the size of the register " + self.name)
                            log.warning("Register value will be set to " + str(min_value))
                            self.value = min_value
                        else:
                            self.value = value
                    else:
                        self.value = value

            elif dataformat == DataFormat.TEXT:

                self.value = ""

                if len(value) < (self.bits // 8) * self.size:
                    for i in range(len(value), (self.bits // 8) * self.size, 1):
                        self.value += chr(0)
                if len(value) <= (self.bits // 8) * self.size:
                    self.value += value
                if len(value) > (self.bits // 8) * self.size:
                    log.error("Exceeding size of register " + self.name)
                    log.warning("Register value will be set to " + value[0:(self.bits // 8) * self.size])
                    self.value = value[0:(self.bits // 8) * self.size]

            self.__encode()

        if context is not None:
            context.setValues(self.register_type.value, self.address, self.values_list)

    # synchronizes the values with the server
    # context: ModbusSlaveContext
    def get_values(self, context=None, dataformat=None):
        if context is not None:
            self.values_list = context.getValues(self.register_type.value, self.address, count=self.size)
        self.__decode(dataformat)
