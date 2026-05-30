from pathlib import Path
from utils import log, to_bool
from profile import Profile, get_profile
import os

CONFIG_FILE = 'ModbusSimulator.cfg'


class Config:

    charger_profile = None
    meter_profile = None
    vehicle_profile = None
    is_vehicle_plugged = False

    def __init__(self):

        if not os.path.exists(CONFIG_FILE):
            log.debug("[CONFIG] Creating new config file")
            file = open(CONFIG_FILE, 'w')
            file.write("charger: " + Profile.HEIDELBERG_TCP.name + "\n")
            file.write("meter: " + Profile.GENERIC_METER.name + "\n")
            file.write("vehicle: " + Profile.GENERIC_CAR.name + "\n")
            file.write("plug: " + str(True) + "\n")
            file.close()

        file = open(CONFIG_FILE, 'r')
        lines = file.readlines()
        i = 0
        for line in lines:
            word = line.split()
            i += 1
            if "#" in word[0]:
                continue
            elif word[0] == "charger:":
                if get_profile(word[1]).is_charger():
                    self.charger_profile = get_profile(word[1])
            elif word[0] == "meter:":
                if get_profile(word[1]).is_meter():
                    self.meter_profile = get_profile(word[1])
            elif word[0] == "vehicle:":
                if get_profile(word[1]).is_vehicle():
                    self.vehicle_profile = get_profile(word[1])
            elif word[0] == "plug:":
                self.is_vehicle_plugged = to_bool(word[1])
            else:
                log.error("[CONFIG] Error reading line " + str(i) + ": " + line)
        file.close()
