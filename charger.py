from profile import State
from utils import Time, log

VOLTAGE = 230
CURRENT = 16
PHASES = 1


# get the load time
# returns Time
def get_load_time(profile, server):
    reg = profile.get_load_time_register()
    if reg is not None:
        reg.get_values(context=server.store)
        return Time(secs=reg.value)
    else:
        return None


# set the load time
def set_load_time(profile, server, time):
    reg = profile.get_load_time_register()
    if reg is not None:
        reg.set_values(value=time.get_seconds(), context=server.store)


# get the current charging state of the charger
def get_state(profile, server):
    register = profile.get_state_register()
    if register is not None:
        register.get_values(context=server.store)
        log.debug("Vehicle State value: " + str(register.value))
        for state in State:
            if register.value in profile.get_state_values(state):
                return state
    return State.DISCONNECTED


# sets the charging state for the charger
# sets the power based on the current command
# sets the enable signal
def set_state(profile, server, state):
    state_register = profile.get_state_register()
    if state_register is not None:
        state_register.set_values(value=profile.get_state_values(state)[0], context=server.store)
        command_register = profile.get_current_command_register()
        enable_register = profile.get_enable_register()
        power_register = profile.get_charge_power_register()
        if state == State.CHARGING:
            enable_register.set_values(value=profile.enable_value(), context=server.store)
            command_register.get_values(context=server.store)
            power = (command_register.value * profile.current_command_scale()) * VOLTAGE
            power_register.set_values(value=int(power / profile.charge_power_scale()), context=server.store)
        elif state == State.CONNECTED:
            enable_register.set_values(value=profile.enable_value(), context=server.store)
            power_register.set_values(value=0, context=server.store)
        elif state == State.DISCONNECTED:
            enable_register.set_values(value=profile.disable_value(), context=server.store)
            power_register.set_values(value=0, context=server.store)


# actualize the charging state
# returns the current State
def update_state(profile, server):
    state = get_state(profile, server)
    command_register = profile.get_current_command_register()
    enable_register = profile.get_enable_register()
    command_register.get_values(context=server.store)
    enable_register.get_values(context=server.store)
    if command_register.value > 0 and enable_register.value == profile.enable_value() \
            and state == State.CONNECTED:
        set_state(profile, server, State.CHARGING)
    elif (command_register.value == 0 or enable_register.value != profile.enable_value()) \
            and state == State.CHARGING:
        set_state(profile, server, State.CONNECTED)
    state = get_state(profile, server)
    return state


# calculates and returns the number of seconds necessary to increment the soc at the current power of charge and for the
# capacity of the vehicle
def time_soc(charger_profile, vehicle_profile, charger_server, vehicle_server):
    power_reg = charger_profile.get_charge_power_register()
    power_reg.get_values(context=charger_server.store)
    power = float(power_reg.value) * charger_profile.charge_power_scale()
    capacity_reg = vehicle_profile.get_vehicle_capacity_register()
    capacity_reg.get_values(context=vehicle_server.store)
    capacity = float(capacity_reg.value)
    if power != 0:
        return ((capacity / 100) / power) * 3600
    else:
        return 99999


# increment the value of the Modbus Register corresponding to the state of charge of the vehicle
def increment_soc(profile, server):
    soc = profile.get_vehicle_soc_register()
    soc.get_values(context=server.store)
    soc.set_values(value=(soc.value + 1 if soc.value < 100 else 100), context=server.store)


# set the current command for charge
def charge_now(profile, server):
    command_register = profile.get_current_command_register()
    command_register.set_values(value=int(CURRENT / profile.current_command_scale()), context=server.store)


# set the current command for standby
def charge_stop(profile, server):
    command_register = profile.get_current_command_register()
    command_register.set_values(value=0, context=server.store)
