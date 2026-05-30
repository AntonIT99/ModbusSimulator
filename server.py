from pymodbus.server.sync import ModbusTcpServer, ModbusSerialServer
from pymodbus.transaction import ModbusRtuFramer
from pymodbus.datastore import ModbusSparseDataBlock
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext
from profile import Profile, Protocol, COM_PORT_SERVER, TIMEOUT, BAUDRATE
from utils import log, to_string, ascii_list_str, to_hex, to_bin, to_ascii, int_hex, int_bin
from register import RegisterType, DataType, DataFormat, get_register


class Server:
    server = None
    context = None
    store = None
    profile = Profile.INVALID

    def run(self, profile):

        self.profile = profile

        input_registers = ModbusSparseDataBlock({
            reg.address_list[i]: reg.values_list[i] for reg in self.profile.get_registers() for i in range(reg.size)
            if reg.register_type == RegisterType.INPUT_REGISTER
        })
        holding_registers = ModbusSparseDataBlock({
            reg.address_list[i]: reg.values_list[i] for reg in self.profile.get_registers() for i in range(reg.size)
            if reg.register_type == RegisterType.HOLDING_REGISTER
        })
        coils = ModbusSparseDataBlock({
            reg.address_list[i]: reg.values_list[i] for reg in self.profile.get_registers() for i in range(reg.size)
            if reg.register_type == RegisterType.COIL
        })
        discrete_inputs = ModbusSparseDataBlock({
            reg.address_list[i]: reg.values_list[i] for reg in self.profile.get_registers() for i in range(reg.size)
            if reg.register_type == RegisterType.DISCRETE_INPUT
        })

        self.store = ModbusSlaveContext(di=discrete_inputs, co=coils, ir=input_registers, hr=holding_registers,
                                        zero_mode=True)
        self.context = ModbusServerContext(slaves=self.store, single=True)
        if self.profile.get_protocol() == Protocol.TCP:
            self.server = ModbusTcpServer(self.context, identity=self.profile.get_identity(),
                                          address=(self.profile.get_ip(), self.profile.get_port()))
        elif self.profile.get_protocol() == Protocol.RTU_OVER_TCP:
            self.server = ModbusTcpServer(self.context, identity=self.profile.get_identity(), framer=ModbusRtuFramer,
                                          address=(self.profile.get_ip(), self.profile.get_port()))
        elif self.profile.get_protocol() == Protocol.RTU:
            self.server = ModbusSerialServer(self.context, identity=self.profile.get_identity(), framer=ModbusRtuFramer,
                                             port=COM_PORT_SERVER, timeout=TIMEOUT, baudrate=BAUDRATE)
        self.server.serve_forever()

    def stop(self):
        if self.profile.get_protocol() == Protocol.TCP or self.profile.get_protocol() == Protocol.RTU_OVER_TCP:
            self.server.shutdown()
        self.server.server_close()

    # register_name: string, value: string, values: list of int or string
    # numeric ascii: boolean - will print ascii code of ascii register instead of text if True
    # input format: DataFormat - defines the base of input numeric values, not relevant if input is text
    def write_register(self, register_name, value, values=None, input_format=None):

        reg = get_register(register_name, self.profile)
        if reg is not None:

            if input_format is None:
                input_format = reg.dataformat
            reg.set_values(value=value, values=values, context=self.store, dataformat=input_format)
            reg.get_values(context=self.store, dataformat=input_format)

            if values is not None:
                if input_format == DataFormat.DECIMAL or input_format == DataFormat.HEXADECIMAL or \
                        input_format == DataFormat.BINARY:
                    log.info(reg.get_address() + reg.name + " set to " + to_string(reg.values_list))
                elif input_format == DataFormat.TEXT:
                    log.info(reg.get_address() + reg.name + " set to " + ascii_list_str(reg.values_list))

            else:
                log.debug("values of " + reg.name + " are: " + to_string(reg.values_list))
                log.info(reg.get_address() + reg.name + " set to " + str(reg.value))

    # profile: enum/int, register_name: string
    # display_separately: boolean to display the value of registers of size > 1 as separate values
    # display_format: DataFormat
    def read_register(self, register_name, display_format=None, display_separately=False):

        reg = get_register(register_name, self.profile)
        if reg is not None:

            if display_format is None:
                display_format = reg.dataformat
            reg.get_values(context=self.store, dataformat=display_format)

            if display_format == DataFormat.TEXT:
                if display_separately:
                    display = to_string(ascii_list_str(reg.values_list))
                else:
                    display = reg.value
            else:
                if display_separately:
                    if display_format == DataFormat.HEXADECIMAL:
                        display = to_string(to_hex(reg.values_list))
                    elif display_format == DataFormat.BINARY:
                        display = to_string(to_bin(reg.values_list))
                    else:
                        display = to_string(reg.values_list)
                else:
                    if reg.datatype == DataType.ASCII:
                        value = to_ascii(reg.value)
                    else:
                        value = reg.value
                    if display_format == DataFormat.HEXADECIMAL:
                        display = str(int_hex(value, reg.size * reg.bits))
                    elif display_format == DataFormat.BINARY:
                        display = str(int_bin(value, reg.size * reg.bits))
                    else:
                        display = str(value)
            return reg.get_address() + register_name + ": " + display

        else:
            return "Nothing to print"


if __name__ == '__main__':
    Server().run(Profile.DEBUG)
