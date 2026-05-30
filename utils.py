import logging
import socket

# format and level of the console and file logs
FORMAT = '[%(asctime)s] [%(levelname)s]       %(message)s'
CONSOLE_LEVEL = logging.INFO
FILE_LEVEL = logging.DEBUG
LOG_FILE = 'ModbusSimulator.log'
log = logging.getLogger()


# get LAN ip address of localhost
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(0)
    try:
        s.connect(('10.255.255.255', 1))
        ip_address = s.getsockname()[0]
    except Exception:
        ip_address = '127.0.0.1'
    finally:
        s.close()
    return ip_address


class Time:

    # minutes will be converted to hours if >= 60
    # seconds will be converted to minutes if >= 60 and to hours if >= 3600
    def __init__(self, hours=0, mins=0, secs=0):
        self.hours = hours + mins // 60 + secs // 3600
        self.minutes = mins % 60 + (secs % 3600) // 60
        self.seconds = secs % 60

    # returns string "hours:minutes:seconds"
    def to_string(self):
        s = [str(self.hours), str(self.minutes), str(self.seconds)]
        if len(s[1]) == 1:
            s[1] = "0" + s[1]
        if len(s[2]) == 1:
            s[2] = "0" + s[2]
        return s[0] + ":" + s[1] + ":" + s[2]

    # return the total number of seconds contained in this object
    def get_seconds(self):
        return 3600*self.hours + 60*self.minutes + self.seconds


# returns the ascii code (int) of the string
def to_ascii(_string_):
    return int.from_bytes(bytes(_string_, 'ascii'), "big")


# returns the string associated with the ascii input code (int)
def ascii_to_string(_int_):
    nb_char = 1
    value = _int_
    text = ""
    while (value >> 8) > 0:
        nb_char += 1
        value = value >> 8
    for i in range(nb_char):
        text += chr((_int_ & 0xFF << 8*(nb_char - 1 - i)) >> 8*(nb_char - 1 - i))
    return text


# converts a list of ascii values (list of int) into a list of strings
def ascii_list_str(_int_list_):
    return [ascii_to_string(i) for i in _int_list_]


# returns a string containing all elements from the input list
def to_string(_list_, separator=" "):
    return '%s' % separator.join(map(str, _list_))


# converts an int list into a string list of hex values
def to_hex(_int_list_):
    return [str(hex(i)) for i in _int_list_]


# converts a signed int into its hex value
def int_hex(val, bits):
    return hex((val + (1 << bits)) % (1 << bits))


# converts an int list into a string list of bin values
def to_bin(_int_list_):
    return [str(bin(i)) for i in _int_list_]


# converts a signed int into its bin value
def int_bin(val, bits):
    return bin((val + (1 << bits)) % (1 << bits))


# returns False if the string param can not be cast into an int, True otherwise
def is_int(_string_, base=10):
    try:
        int(_string_, base)
        return True
    except ValueError:
        return False


# reverse order of a list
def reverse_list(_list_):
    return [_list_[len(_list_) - 1 - i] for i in range(len(_list_))]


# reverse order of bytes of an integer
def reverse_bytes(_int_, nb_bytes):
    return int.from_bytes(_int_.to_bytes(length=nb_bytes, byteorder='little'), byteorder='big', signed=False)


# get signed int from bytes of a unsigned integer
def to_signed_int(_int_, nb_bytes):
    return int.from_bytes(_int_.to_bytes(nb_bytes, 'big', signed=False), byteorder='big', signed=True)


# get unsigned int from bytes of a signed integer
def to_unsigned_int(_int_, nb_bytes):
    return int.from_bytes(_int_.to_bytes(nb_bytes, 'big', signed=True), byteorder='big', signed=False)


# get boolean from string
def to_bool(_str_):
    return _str_.lower() in ["yes", "true", "1"]
