"""
AHU (Air Handling Unit) device profile for JCI Metasys N2.

Covers general-purpose AHU field controllers (FEC series and custom AHU panels).
Point maps derived from JCI N2 field controller documentation and integration guides.
"""

from core.point import PointDefinition, PointType

AHU_ANALOG: list[PointDefinition] = [
    PointDefinition("MixedAirTemp",    PointType.ANALOG, 0,  "Mixed air temperature",            "degF", 0.1),
    PointDefinition("SupplyAirTemp",   PointType.ANALOG, 1,  "Supply air temperature",           "degF", 0.1),
    PointDefinition("ReturnAirTemp",   PointType.ANALOG, 2,  "Return air temperature",           "degF", 0.1),
    PointDefinition("OutdoorAirTemp",  PointType.ANALOG, 3,  "Outdoor air temperature",          "degF", 0.1),
    PointDefinition("SupplyAirSetpt",  PointType.ANALOG, 4,  "Supply air temperature setpoint",  "degF", 0.1, writable=True),
    PointDefinition("StaticPressure",  PointType.ANALOG, 5,  "Duct static pressure",             "inWC", 0.01),
    PointDefinition("StaticSetpt",     PointType.ANALOG, 6,  "Static pressure setpoint",         "inWC", 0.01, writable=True),
    PointDefinition("HWValvePos",      PointType.ANALOG, 7,  "Hot water valve position",         "%",    0.5,  writable=True),
    PointDefinition("CHWValvePos",     PointType.ANALOG, 8,  "Chilled water valve position",     "%",    0.5,  writable=True),
    PointDefinition("OADamperPos",     PointType.ANALOG, 9,  "Outdoor air damper position",      "%",    0.5,  writable=True),
    PointDefinition("ReturnHumidity",  PointType.ANALOG, 10, "Return air humidity",              "%RH",  0.5),
    PointDefinition("SupplyFanHz",     PointType.ANALOG, 11, "Supply fan VFD speed",             "Hz",   0.1),
    PointDefinition("ReturnFanHz",     PointType.ANALOG, 12, "Return fan VFD speed",             "Hz",   0.1),
    PointDefinition("FilterDP",        PointType.ANALOG, 13, "Filter differential pressure",     "inWC", 0.01),
    PointDefinition("CO2Level",        PointType.ANALOG, 14, "CO2 for DCV control",              "PPM",  1.0),
]

AHU_BINARY: list[PointDefinition] = [
    PointDefinition("SupplyFanStatus", PointType.BINARY, 0,  "Supply fan run status"),
    PointDefinition("ReturnFanStatus", PointType.BINARY, 1,  "Return fan run status"),
    PointDefinition("SupplyFanCmd",    PointType.BINARY, 2,  "Supply fan start command", writable=True),
    PointDefinition("ReturnFanCmd",    PointType.BINARY, 3,  "Return fan start command", writable=True),
    PointDefinition("FilterAlarm",     PointType.BINARY, 4,  "Dirty filter alarm"),
    PointDefinition("FreezeAlarm",     PointType.BINARY, 5,  "Freezestat alarm"),
    PointDefinition("SmokeDet",        PointType.BINARY, 6,  "Smoke detector alarm"),
    PointDefinition("OccMode",         PointType.BINARY, 7,  "Occupied mode status"),
    PointDefinition("EconomizerMode",  PointType.BINARY, 8,  "Economizer mode active"),
    PointDefinition("AlarmAck",        PointType.BINARY, 9,  "Alarm acknowledge", writable=True),
]

AHU_INTEGER: list[PointDefinition] = [
    PointDefinition("OperatingMode", PointType.MULTISTATE, 0, "AHU operating mode",
                    states=["Off", "Unoccupied", "Morning Warmup", "Occupied",
                            "Pre-Occupancy Purge", "Night Purge", "Free Cooling"],
                    writable=True),
    PointDefinition("AlarmCode",     PointType.MULTISTATE, 1, "Active alarm code"),
]

PROFILES: dict[str, dict] = {
    "ahu": {
        "analog":  AHU_ANALOG,
        "binary":  AHU_BINARY,
        "integer": AHU_INTEGER,
        "description": "JCI N2 Air Handling Unit controller",
    },
    "fec": {
        "analog":  AHU_ANALOG,
        "binary":  AHU_BINARY,
        "integer": AHU_INTEGER,
        "description": "JCI FEC / Generic N2 field equipment controller",
    },
}
