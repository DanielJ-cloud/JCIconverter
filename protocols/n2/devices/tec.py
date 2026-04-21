"""
TEC (Terminal Equipment Controller) device profiles for JCI Metasys N2.

Covers the TEC-2100 / TEC-2600 series zone thermostats and fan-coil controllers.
Point maps sourced from JCI TEC product bulletins and N2 integration guides.
"""

from core.point import PointDefinition, PointType

TEC2100_ANALOG: list[PointDefinition] = [
    PointDefinition("SpaceTemp",      PointType.ANALOG, 0,  "Space temperature",                   "degF", 0.1),
    PointDefinition("DischargeTemp",  PointType.ANALOG, 1,  "Discharge air temperature",           "degF", 0.1),
    PointDefinition("OccCoolSetpt",   PointType.ANALOG, 2,  "Occupied cooling setpoint",           "degF", 0.1, writable=True),
    PointDefinition("OccHeatSetpt",   PointType.ANALOG, 3,  "Occupied heating setpoint",           "degF", 0.1, writable=True),
    PointDefinition("UnoccCoolSetpt", PointType.ANALOG, 4,  "Unoccupied cooling setpoint",         "degF", 0.1, writable=True),
    PointDefinition("UnoccHeatSetpt", PointType.ANALOG, 5,  "Unoccupied heating setpoint",         "degF", 0.1, writable=True),
    PointDefinition("CoolValvePos",   PointType.ANALOG, 6,  "Cooling valve position",              "%",    0.5, writable=True),
    PointDefinition("HeatValvePos",   PointType.ANALOG, 7,  "Heating valve position",              "%",    0.5, writable=True),
    PointDefinition("SetptOffset",    PointType.ANALOG, 8,  "Setpoint offset from local dial",     "degF", 0.1),
    PointDefinition("EffCoolSetpt",   PointType.ANALOG, 9,  "Effective cooling setpoint",          "degF", 0.1),
    PointDefinition("EffHeatSetpt",   PointType.ANALOG, 10, "Effective heating setpoint",          "degF", 0.1),
    PointDefinition("Humidity",       PointType.ANALOG, 11, "Space relative humidity",             "%RH",  0.5),
]

TEC2100_BINARY: list[PointDefinition] = [
    PointDefinition("OccMode",     PointType.BINARY, 0, "Occupancy mode"),
    PointDefinition("FanStatus",   PointType.BINARY, 1, "Fan status"),
    PointDefinition("CoolCall",    PointType.BINARY, 2, "Cooling call"),
    PointDefinition("HeatCall",    PointType.BINARY, 3, "Heating call"),
    PointDefinition("OccOverride", PointType.BINARY, 4, "Occupancy override button", writable=True),
    PointDefinition("AlarmStatus", PointType.BINARY, 5, "General alarm"),
    PointDefinition("WindowOpen",  PointType.BINARY, 6, "Window contact input"),
    PointDefinition("FanCmd",      PointType.BINARY, 7, "Fan command", writable=True),
]

TEC2100_INTEGER: list[PointDefinition] = [
    PointDefinition("FanMode",  PointType.MULTISTATE, 0, "Fan speed mode",
                    states=["Off", "Low", "Medium", "High", "Auto"], writable=True),
    PointDefinition("HVACMode", PointType.MULTISTATE, 1, "System mode",
                    states=["Off", "Heat", "Cool", "Auto"], writable=True),
    PointDefinition("OccState", PointType.MULTISTATE, 2, "Occupancy schedule state",
                    states=["Unoccupied", "Occupied", "Bypass", "Standby"]),
]


PROFILES: dict[str, dict] = {
    "tec": {
        "analog":  TEC2100_ANALOG,
        "binary":  TEC2100_BINARY,
        "integer": TEC2100_INTEGER,
        "description": "JCI TEC-2100/2600 Zone Thermostat / Fan Coil Controller",
    },
    "tec2100": {
        "analog":  TEC2100_ANALOG,
        "binary":  TEC2100_BINARY,
        "integer": TEC2100_INTEGER,
        "description": "JCI TEC-2100 Zone Thermostat",
    },
}
