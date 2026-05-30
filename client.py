from pymodbus.client.sync import ModbusTcpClient, ModbusSerialClient
from pymodbus.transaction import ModbusRtuFramer
from profile import Profile, Protocol, COM_PORT_CLIENT, TIMEOUT, BAUDRATE
from register import RegisterType
from utils import to_string, log


def reading_client(profiles):
    for p in profiles:
        if p != Profile.INVALID:
            if p.get_protocol() == Protocol.TCP:
                client = ModbusTcpClient(p.get_ip(), port=p.get_port())
            elif p.get_protocol() == Protocol.RTU_OVER_TCP:
                client = ModbusTcpClient(p.get_ip(), port=p.get_port(), framer=ModbusRtuFramer)
            elif p.get_protocol() == Protocol.RTU:
                client = ModbusSerialClient(method='rtu', port=COM_PORT_CLIENT, timeout=TIMEOUT, baudrate=BAUDRATE)
            client.connect()
            log.info("Registers of " + p.name + ":")
            for reg in p.get_registers():
                if reg.register_type == RegisterType.INPUT_REGISTER:
                    read = client.read_input_registers(reg.address, count=reg.size, unit=1)
                    log.info(reg.get_address() + reg.name + ": " + to_string([r for r in read.registers]))
                elif reg.register_type == RegisterType.HOLDING_REGISTER:
                    read = client.read_holding_registers(reg.address, count=reg.size, unit=1)
                    log.info(reg.get_address() + reg.name + ": " + to_string([r for r in read.registers]))
                elif reg.register_type == RegisterType.COIL:
                    read = client.read_coils(reg.address, count=reg.size, unit=1)
                    log.info(reg.get_address() + reg.name + ": " + to_string([b for b in read.bits]))
                elif reg.register_type == RegisterType.DISCRETE_INPUT:
                    read = client.read_discrete_inputs(reg.address, count=reg.size, unit=1)
                    log.info(reg.get_address() + reg.name + ": " + to_string([b for b in read.bits]))
            client.close()


if __name__ == '__main__':
    reading_client([Profile.DEBUG])
