from profile import Profile, Protocol, State, get_profile, COM_PORT_SERVER, BAUDRATE
from server import Server
from client import reading_client
from threading import Thread, Event
from utils import log, to_string, is_int, Time
from register import DataFormat, get_register, get_register_name, get_register_profile
from charger import get_load_time, set_load_time, get_state, set_state, update_state, increment_soc, time_soc, \
    charge_now, charge_stop
from config import Config
import cmd
import time


class Shell(cmd.Cmd):
    intro = 'Welcome to the Modbus Simulator shell.\nType "help" or "?" to list commands.\nType "quit" to quit.\n'
    prompt = '(Modbus Simulator)\n'
    charger_profile = Profile.INVALID
    meter_profile = Profile.INVALID
    vehicle_profile = Profile.INVALID
    charger = Server()
    meter = Server()
    vehicle = Server()
    chargerThread = None
    meterThread = None
    vehicleThread = None
    loopThread1 = None
    loopThread2 = None
    chargerIsRunning = False
    meterIsRunning = False
    vehicleIsRunning = False
    loop_wait_time = 1
    state = State.DISCONNECTED
    exit = Event()
    config = None

    def __init__(self):
        super(Shell, self).__init__()
        self.config = Config()
        self.loopThread1 = Thread(target=self.state_loop)
        self.loopThread2 = Thread(target=self.soc_loop)
        self.loopThread2.start()
        self.loopThread1.start()
        if self.config.charger_profile != Profile.INVALID and self.config.charger_profile is not None:
            self.do_charger(self.config.charger_profile.name)
            if self.config.is_vehicle_plugged:
                self.do_plug()
        if self.config.meter_profile != Profile.INVALID and self.config.meter_profile is not None:
            self.do_meter(self.config.meter_profile.name)
        if self.config.vehicle_profile != Profile.INVALID and self.config.vehicle_profile is not None:
            self.do_vehicle(self.config.vehicle_profile.name)

    def get_server(self, profile):
        if profile.is_charger():
            return self.charger
        elif profile.is_meter():
            return self.meter
        elif profile.is_vehicle():
            return self.vehicle
        else:
            return None

    def has_running_server(self):
        if (self.charger_profile != Profile.INVALID and self.chargerIsRunning) or \
                (self.meter_profile != Profile.INVALID and self.meterIsRunning) or \
                (self.vehicle_profile != Profile.INVALID and self.vehicleIsRunning):
            return True
        else:
            return False

    def do_charger(self, line):
        """
        Run the charger modbus server simulation
        Usage:
        charger [profile] -> run the designated profile
        charger -> run the debug profile
        """
        if self.chargerIsRunning:
            self.chargerIsRunning = False
            self.charger.stop()
            self.chargerThread.join()
            log.info("Charger simulation server stopped")
        args = line.split()
        if len(args) == 0:
            self.charger_profile = Profile.DEBUG
        elif len(args) == 1:
            self.charger_profile = get_profile(args[0])
            if not self.charger_profile.is_charger():
                log.error(self.charger_profile.name + " is not a charger profile")
                self.charger_profile = Profile.INVALID
        else:
            self.charger_profile = Profile.INVALID
            log.error("Too much arguments")
        if self.charger_profile != Profile.INVALID:
            self.chargerThread = Thread(target=self.charger.run, args=(self.charger_profile,))
            self.chargerThread.start()
            self.chargerIsRunning = True
            log.info("Charger simulation " + self.charger_profile.get_protocol().name + " server started with profile "
                     + self.charger_profile.name + "...")
            if self.charger_profile.get_protocol() == Protocol.TCP \
                    or self.charger_profile.get_protocol() == Protocol.RTU_OVER_TCP:
                log.info("Server IP:  " + str(self.charger_profile.get_ip()) + ":" +
                         str(self.charger_profile.get_port()))
            elif self.charger_profile.get_protocol() == Protocol.RTU:
                log.info("Server Serial Port:  " + str(COM_PORT_SERVER))
                log.info("Baud Rate:  " + str(BAUDRATE))

    def do_meter(self, line):
        """
        Run the meter modbus server simulation
        Usage:
        meter [profile] -> run the designated profile
        meter -> run the ed3c profile
        """
        if self.meterIsRunning:
            self.meterIsRunning = False
            self.meter.stop()
            self.meterThread.join()
            log.info("Meter simulation server stopped")
        args = line.split()
        if len(args) == 0:
            self.meter_profile = Profile.GENERIC_METER
        elif len(args) == 1:
            self.meter_profile = get_profile(args[0])
            if not self.meter_profile.is_meter():
                log.error(self.meter_profile.name + " is not a meter profile")
                self.meter_profile = Profile.INVALID
        else:
            self.meter_profile = Profile.INVALID
            log.error("Too much arguments")
        if self.meter_profile != Profile.INVALID:
            self.meterThread = Thread(target=self.meter.run, args=(self.meter_profile,))
            self.meterThread.start()
            self.meterIsRunning = True
            log.info("Meter simulation " + self.meter_profile.get_protocol().name + " server started with profile "
                     + self.meter_profile.name + "...")
            if self.meter_profile.get_protocol() == Protocol.TCP \
                    or self.meter_profile.get_protocol() == Protocol.RTU_OVER_TCP:
                log.info("Server IP:  " + str(self.meter_profile.get_ip()) + ":" + str(self.meter_profile.get_port()))
            elif self.meter_profile.get_protocol() == Protocol.RTU:
                log.info("Server Serial Port:  " + str(COM_PORT_SERVER))
                log.info("Baud Rate:  " + str(BAUDRATE))

    def do_vehicle(self, line):
        """
        Run the vehicle modbus server simulation
        Usage:
        vehicle [profile] -> run the designated profile
        vehicle -> run the car default profile
        """
        if self.vehicleIsRunning:
            self.vehicleIsRunning = False
            self.vehicle.stop()
            self.vehicleThread.join()
            log.info("Vehicle simulation server stopped")
        args = line.split()
        if len(args) == 0:
            self.vehicle_profile = Profile.GENERIC_CAR
        elif len(args) == 1:
            self.vehicle_profile = get_profile(args[0])
            if not self.vehicle_profile.is_vehicle():
                log.error(self.vehicle_profile.name + " is not a vehicle profile")
                self.vehicle_profile = Profile.INVALID
        else:
            self.vehicle_profile = Profile.INVALID
            log.error("Too much arguments")
        if self.vehicle_profile != Profile.INVALID:
            self.vehicleThread = Thread(target=self.vehicle.run, args=(self.vehicle_profile,))
            self.vehicleThread.start()
            self.vehicleIsRunning = True
            log.info("Vehicle simulation " + self.vehicle_profile.get_protocol().name + " server started with profile "
                     + self.vehicle_profile.name + "...")
            if self.vehicle_profile.get_protocol() == Protocol.TCP \
                    or self.vehicle_profile.get_protocol() == Protocol.RTU_OVER_TCP:
                log.info("Server IP:  " + str(self.vehicle_profile.get_ip()) + ":" +
                         str(self.vehicle_profile.get_port()))
            elif self.vehicle_profile.get_protocol() == Protocol.RTU:
                log.info("Server Serial Port:  " + str(COM_PORT_SERVER))
                log.info("Baud Rate:  " + str(BAUDRATE))

    def do_client(self, arg=None):
        """
        Run a client to read registers of current running simulation servers
        """
        profiles = []
        if self.chargerIsRunning:
            profiles.append(self.charger_profile)
        elif self.meterIsRunning:
            profiles.append(self.meter_profile)
        elif self.vehicleIsRunning:
            profiles.append(self.vehicle_profile)
        if len(profiles) > 0:
            log.info("Client started...")
            reading_client(profiles)
        else:
            log.error("No simulation server running")

    def do_get(self, line):
        """
        Get the value(s) of the specified register
        -n: get the values separately
        -d: display in decimal
        -x: display in hexadecimal
        -b: display in binary
        <> are required arguments
        [] are optional arguments
        Usage: get [-option 1] [-option 2] <register name or address>
        """
        args = line.split()
        if self.has_running_server():

            if len(args) == 0:
                log.error("No register specified")
            elif len(args) == 1:
                identifier = args[0]
                if is_int(identifier):
                    identifier = get_register_name(int(identifier), [self.charger_profile, self.meter_profile,
                                                                     self.vehicle_profile])
                profile = get_register_profile(identifier, [self.charger_profile, self.meter_profile,
                                                            self.vehicle_profile])
                log.info(self.get_server(profile).read_register(identifier, None))
            elif len(args) == 2 or len(args) == 3:
                if len(args) == 3:
                    identifier = args[2]
                    if not args[1] in ["-n", "-d", "-x", "-b"]:
                        log.warning("Invalid Argument " + args[1])
                else:
                    identifier = args[1]
                    if not args[0] in ["-n", "-d", "-x", "-b"]:
                        log.warning("Invalid Argument " + args[0])
                display_format = None
                display_separately = (args[0] == "-n" or args[1] == "-n")
                if is_int(identifier):
                    identifier = get_register_name(int(identifier), [[self.charger_profile, self.meter_profile,
                                                                     self.vehicle_profile]])
                if args[0] == "-d" or args[1] == "-d":
                    display_format = DataFormat.DECIMAL
                elif args[0] == "-x" or args[1] == "-x":
                    display_format = DataFormat.HEXADECIMAL
                elif args[0] == "-b" or args[1] == "-b":
                    display_format = DataFormat.BINARY
                profile = get_register_profile(identifier, [[self.charger_profile, self.meter_profile,
                                                            self.vehicle_profile]])
                log.info(self.get_server(profile).read_register(identifier, display_format, display_separately))
            else:
                log.error("Too much arguments")
        else:
            log.error("No simulation server running")

    def do_set(self, line):
        """
        Set the value of the specified register
        -n: set the values separately
        -d: use decimal values
        -x: use hexadecimal values
        -b: use binary values
        <> are required arguments
        [] are optional arguments
        Usage: set [-option 1] [-option 2] <register name or address> <value> [value 2] ... [value n]:
        """
        args = line.split()
        if self.has_running_server():

            if len(args) == 0:
                log.error("No register specified")
            elif len(args) == 1:
                log.error("No value specified")
            elif len(args) == 2:
                identifier = args[0]
                value = args[1]
                if is_int(identifier):
                    identifier = get_register_name(int(identifier), [self.charger_profile, self.meter_profile,
                                                                     self.vehicle_profile])
                profile = get_register_profile(identifier, [self.charger_profile, self.meter_profile,
                                                            self.vehicle_profile])
                self.get_server(profile).write_register(identifier, value)
            elif len(args) > 2:
                values = None
                starting_index_values = None
                identifier = None
                input_format = None

                if args[2] in ["-n", "-d", "-x", "-b"]:
                    identifier = args[3]
                    starting_index_values = 4
                elif args[1] in ["-n", "-d", "-x", "-b"]:
                    identifier = args[2]
                    starting_index_values = 3
                elif args[0] in ["-n", "-d", "-x", "-b"]:
                    identifier = args[1]
                    starting_index_values = 2
                else:
                    log.error("Invalid syntax")
                    log.info("Use set -n for setting multiple values")

                value = args[starting_index_values]

                for i in range(3):
                    if args[i] == "-d":
                        input_format = DataFormat.DECIMAL
                    elif args[i] == "-n":
                        values = []
                        for n in range(len(args)):
                            if n >= starting_index_values:
                                values.append(args[n])
                    elif args[i] == "-x":
                        input_format = DataFormat.HEXADECIMAL
                    elif args[i] == "-b":
                        input_format = DataFormat.BINARY

                # for using register addresses instead of register names
                if is_int(identifier):
                    identifier = get_register_name(int(identifier), [self.charger_profile, self.meter_profile,
                                                                     self.vehicle_profile])
                profile = get_register_profile(identifier, [self.charger_profile, self.meter_profile,
                                                            self.vehicle_profile])
                self.get_server(profile).write_register(identifier, value, values=values,
                                                        input_format=input_format)

        else:
            log.error("No simulation server running")

    def do_info(self, line):
        """
        Display info about the specified register
        Usage: info <register name or address>
        """
        args = line.split()
        if len(args) == 0:
            log.error("No register specified")
        else:
            # for using register addresses instead of register names
            if is_int(args[0]):
                args[0] = get_register_name(int(args[0]),
                                            [self.charger_profile, self.meter_profile, self.vehicle_profile])

            if self.has_running_server():
                profile = get_register_profile(args[0],
                                               [self.charger_profile, self.meter_profile, self.vehicle_profile])
                reg = get_register(args[0], profile)
                if reg is not None:
                    log.info("Displaying info about register " + reg.name + " in profile " + profile.name + "...")
                    log.info("name:         " + reg.name)
                    log.info("address(es):  " + to_string(reg.address_list))
                    log.info("size:         " + str(reg.size) + " (" + str(reg.size * 16) + " bits)")
                    log.info("default value:   " + str(reg.value))
                    log.info("profile:      " + profile.name)
                    log.info("description:  " + reg.desc)
                    log.info("type:         " + reg.register_type.name)
                    log.info("data type:    " + reg.datatype.name)
                    log.info("word endianness:    " + reg.word_order.name)
                    log.info("byte endianness:    " + reg.byte_order.name)
            else:
                log.error("No server running")

    def do_list(self, line):
        """
        List the available charger profiles or registers of the current profile.
        A charger profile must have been started beforehand for listing registers
        Usage:
        list profiles or list p
        list registers or list r
        """
        args = line.split()
        if len(args) == 0:
            log.error("Missing argument")
        else:
            if args[0] == "profiles" or args[0] == "p":
                for p in Profile:
                    if p != Profile.INVALID:
                        print(p.name + " (" + to_string(p.get_names()) + ")")
            elif args[0] == "registers" or args[0] == "r":
                if self.has_running_server():
                    for p in [self.charger_profile, self.meter_profile, self.vehicle_profile]:
                        if p != Profile.INVALID:
                            print(p.name + ":")
                            for reg in p.get_registers():
                                print(self.get_server(p).read_register(reg.name, None, reg.read_separately))
                else:
                    log.error("No server running")

    def do_time(self, line):
        """
        Set or get the load time
        Usage:
        time set 1:30:45 -> set the load time to 1 hour, 30 minutes and 45 seconds
        time -> print the load time
        """
        args = line.split()
        if self.chargerIsRunning:
            if self.charger_profile.get_load_time_register() is not None:
                if len(args) == 0:
                    log.info("Load Time: " + get_load_time(self.charger_profile, self.charger).to_string())
                elif len(args) == 1:
                    log.error("Missing arguments")
                elif len(args) == 2:
                    if args[0] == "set":
                        time = args[1].split(":")
                        if len(time) == 3:
                            for i in range(len(time)):
                                if is_int(time[i]):
                                    time[i] = int(time[i])
                                else:
                                    log.error("Value \"" + time[i] + "\" can not be cast to int. "
                                                                     "Will be set to 0 instead.")
                                    time[i] = 0
                            set_load_time(self.charger_profile, self.charger,
                                          Time(hours=time[0], mins=time[1], secs=time[2]))
                        else:
                            log.error("Wrong syntax")
                    else:
                        log.error("Invalid argument: " + args[0])
                else:
                    log.error("Too much arguments")
            else:
                log.error("Load Time supported by charger profile " + self.charger_profile.name)
        else:
            log.error("No charger simulation server running")

    def do_charge(self, line):
        """
        Start or stop charging the vehicle
        Usage:
        charge or charge start -> start charging
        charge stop -> stop charging
        """
        args = line.split()
        if self.chargerIsRunning:
            self.state = update_state(self.charger_profile, self.charger)
            if len(args) == 0:
                if self.state == State.CONNECTED:
                    charge_now(self.charger_profile, self.charger)
                    set_state(self.charger_profile, self.charger, State.CHARGING)
                    self.state = update_state(self.charger_profile, self.charger)
                elif self.state == State.DISCONNECTED:
                    log.error("Can not charge vehicle: no vehicle connected")
                elif self.state == State.CHARGING:
                    log.error("Already charging")
            if len(args) == 1:
                if args[0] == "stop":
                    if self.state == State.CHARGING:
                        charge_stop(self.charger_profile, self.charger)
                        set_state(self.charger_profile, self.charger, State.CONNECTED)
                        self.state = update_state(self.charger_profile, self.charger)
                    elif self.state == State.CONNECTED:
                        log.error("Vehicle is currently not being charged")
                    elif self.state == State.DISCONNECTED:
                        log.error("Can not stop charging vehicle: no vehicle connected")
                elif args[0] == "start":
                    if self.state == State.CONNECTED:
                        charge_now(self.charger_profile, self.charger)
                        set_state(self.charger_profile, self.charger, State.CHARGING)
                        self.state = update_state(self.charger_profile, self.charger)
                    elif self.state == State.DISCONNECTED:
                        log.error("Can not charge vehicle: no vehicle connected")
                    elif self.state == State.CHARGING:
                        log.error("Already charging")
            elif len(args) > 1:
                log.error("Too much arguments")
        else:
            log.error("No charger simulation server running")

    def do_plug(self, arg=None):
        """
        Connect the vehicle to the charging device
        """
        if self.chargerIsRunning:
            self.state = update_state(self.charger_profile, self.charger)
            if self.state == State.DISCONNECTED:
                set_state(self.charger_profile, self.charger, State.CONNECTED)
                self.state = update_state(self.charger_profile, self.charger)
            elif self.state == State.CONNECTED:
                log.error("Vehicle is already plugged in to the charging device")
            elif self.state == State.CHARGING:
                log.error("Can not plug vehicle: vehicle is currently charging")
        else:
            log.error("No charger simulation server running")

    def do_unplug(self, arg=None):
        """
        Disconnect the vehicle from the charging device
        """
        if self.chargerIsRunning:
            self.state = update_state(self.charger_profile, self.charger)
            if self.state == State.CONNECTED:
                set_state(self.charger_profile, self.charger, State.DISCONNECTED)
                self.state = update_state(self.charger_profile, self.charger)
            elif self.state == State.DISCONNECTED:
                log.error("Can not unplug vehicle: no vehicle connected")
            elif self.state == State.CHARGING:
                log.error("Can not unplug vehicle: vehicle is currently charging")
        else:
            log.error("No charger simulation server running")

    def do_stop(self, line):
        """
        Stop a simulation server or stop all running servers
        Usage:
        stop [device] -> stops a server based on device type
        stop [profile] -> stops a server based on profile name
        stop -> stops all simulation servers
        [device]: "charger", "meter" or "vehicle"
        """
        args = line.split()
        stop_charger = False
        stop_meter = False
        stop_vehicle = False
        if len(args) == 0:
            stop_charger = True
            stop_meter = True
            stop_vehicle = True
        elif len(args) == 1:
            if args[0].lower() == "charger":
                stop_charger = True
            elif args[0].lower() == "meter":
                stop_meter = True
            elif args[0].lower() == "vehicle":
                stop_vehicle = True
            elif get_profile(args[0]).is_charger():
                stop_charger = True
            elif get_profile(args[0]).is_meter():
                stop_meter = True
            elif get_profile(args[0]).is_vehicle():
                stop_vehicle = True
        if self.chargerIsRunning and stop_charger:
            self.chargerIsRunning = False
            self.charger.stop()
            self.chargerThread.join()
            log.info("Charger simulation server with profile " + self.charger_profile.name + " stopped")
            self.charger_profile = Profile.INVALID
        if self.meterIsRunning and stop_meter:
            self.meterIsRunning = False
            self.meter.stop()
            self.meterThread.join()
            log.info("Meter simulation server with profile " + self.meter_profile.name + " stopped")
            self.meter_profile = Profile.INVALID
        if self.vehicleIsRunning and stop_vehicle:
            self.vehicleIsRunning = False
            self.vehicle.stop()
            self.vehicleThread.join()
            log.info("Vehicle simulation server with profile " + self.vehicle_profile.name + " stopped")
            self.vehicle_profile = Profile.INVALID

    def do_state(self, arg=None):
        """Print the state of the vehicle"""
        if self.chargerIsRunning:
            self.state = get_state(self.charger_profile, self.charger)
        log.info("Vehicle: " + self.state.name)

    def do_quit(self, arg):
        """Close the window, and exit"""
        self.exit.set()
        self.loopThread1.join()
        self.loopThread2.join()
        self.do_stop(arg)
        return True

    def do_exit(self, arg):
        """Close the window, and exit"""
        self.do_quit(arg)
        return True

    def state_loop(self):
        last_state = self.state
        while not self.exit.is_set():
            if self.chargerIsRunning and self.charger_profile != Profile.DEBUG:
                self.state = update_state(self.charger_profile, self.charger)
                if self.state == State.CONNECTED and last_state == State.DISCONNECTED:
                    log.info("Vehicle connected")
                elif self.state == State.DISCONNECTED and last_state == State.CONNECTED:
                    log.info("Vehicle disconnected")
                elif self.state == State.CHARGING and last_state == State.CONNECTED:
                    log.info("Started charging vehicle")
                elif self.state == State.CONNECTED and last_state == State.CHARGING:
                    log.info("Stopped charging vehicle")
                last_state = self.state
            self.exit.wait(self.loop_wait_time)

    def soc_loop(self):
        while not self.exit.is_set():
            if self.chargerIsRunning and self.vehicleIsRunning and self.state == State.CHARGING \
                    and self.charger_profile != Profile.DEBUG:
                increment_time = time_soc(self.charger_profile, self.vehicle_profile, self.charger, self.vehicle)
                if increment_time > 0:
                    log.debug("Time before incrementing SOC: " + str(increment_time))
                self.exit.wait(increment_time)
                if self.vehicleIsRunning and self.state == State.CHARGING \
                        and self.charger_profile != Profile.DEBUG:
                    increment_soc(self.vehicle_profile, self.vehicle)
            else:
                self.exit.wait(self.loop_wait_time)
