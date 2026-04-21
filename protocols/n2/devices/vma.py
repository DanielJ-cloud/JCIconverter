"""
VMA (Variable Air Volume) device profiles for JCI Metasys N2.

Covers the VMA-1400 / VMA-1600 / VMA-1810 series.  Point maps are derived
from the JCI VMA product bulletins and third-party N2 integration guides.

Analog scale: raw int16 × 0.1 → engineering value (e.g. 725 → 72.5 °F).
Points marked writable=True support CMD_WRITE_ANALOG or CMD_WRITE_INTEGER.
"""

from core.point import PointDefinition, PointType

# ── VMA-1810 (26 AI, 2 AO, 12 BI, 4 BO, 4 INT) ───────────────────────────────
VMA1810_ANALOG: list[PointDefinition] = [
    PointDefinition("ZoneTemp",          PointType.ANALOG, 0,  "Zone air temperature",              "degF", 0.1),
    PointDefinition("DischargeAirTemp",  PointType.ANALOG, 1,  "Discharge air temperature",         "degF", 0.1),
    PointDefinition("SpaceTemp",         PointType.ANALOG, 2,  "Space temperature sensor",          "degF", 0.1),
    PointDefinition("OccCoolSetpt",      PointType.ANALOG, 3,  "Occupied cooling setpoint",         "degF", 0.1, writable=True),
    PointDefinition("OccHeatSetpt",      PointType.ANALOG, 4,  "Occupied heating setpoint",         "degF", 0.1, writable=True),
    PointDefinition("UnoccCoolSetpt",    PointType.ANALOG, 5,  "Unoccupied cooling setpoint",       "degF", 0.1, writable=True),
    PointDefinition("UnoccHeatSetpt",    PointType.ANALOG, 6,  "Unoccupied heating setpoint",       "degF", 0.1, writable=True),
    PointDefinition("AirflowFeedback",   PointType.ANALOG, 7,  "Airflow feedback",                  "CFM",  1.0),
    PointDefinition("AirflowSetpt",      PointType.ANALOG, 8,  "Airflow setpoint",                  "CFM",  1.0, writable=True),
    PointDefinition("DuctStaticPress",   PointType.ANALOG, 9,  "Duct static pressure",              "inWC", 0.01),
    PointDefinition("DamperPosition",    PointType.ANALOG, 10, "Damper position feedback",          "%",    0.5),
    PointDefinition("HeatValvePos",      PointType.ANALOG, 11, "Heating valve position",            "%",    0.5, writable=True),
    PointDefinition("CoolValvePos",      PointType.ANALOG, 12, "Cooling valve position",            "%",    0.5, writable=True),
    PointDefinition("EffCoolSetpt",      PointType.ANALOG, 13, "Effective cooling setpoint",        "degF", 0.1),
    PointDefinition("EffHeatSetpt",      PointType.ANALOG, 14, "Effective heating setpoint",        "degF", 0.1),
    PointDefinition("ZoneTempOffset",    PointType.ANALOG, 15, "Zone temp sensor offset",           "degF", 0.1, writable=True),
    PointDefinition("MinCoolAirflow",    PointType.ANALOG, 16, "Minimum cooling airflow",           "CFM",  1.0, writable=True),
    PointDefinition("MaxCoolAirflow",    PointType.ANALOG, 17, "Maximum cooling airflow",           "CFM",  1.0, writable=True),
    PointDefinition("MinHeatAirflow",    PointType.ANALOG, 18, "Minimum heating airflow",           "CFM",  1.0, writable=True),
    PointDefinition("MaxHeatAirflow",    PointType.ANALOG, 19, "Maximum heating airflow",           "CFM",  1.0, writable=True),
    PointDefinition("CO2Level",          PointType.ANALOG, 20, "CO2 concentration",                 "PPM",  1.0),
    PointDefinition("RoomHumidity",      PointType.ANALOG, 21, "Room relative humidity",            "%RH",  0.5),
    PointDefinition("LightLevel",        PointType.ANALOG, 22, "Illumination level",                "%",    0.5),
    PointDefinition("OutdoorAirTemp",    PointType.ANALOG, 23, "Outdoor air temperature",           "degF", 0.1),
    PointDefinition("SupplyAirTemp",     PointType.ANALOG, 24, "Supply air temperature",            "degF", 0.1),
    PointDefinition("ReturnAirTemp",     PointType.ANALOG, 25, "Return air temperature",            "degF", 0.1),
]

VMA1810_BINARY: list[PointDefinition] = [
    PointDefinition("OccMode",        PointType.BINARY, 0,  "Occupancy mode (1=occ)"),
    PointDefinition("FanStatus",      PointType.BINARY, 1,  "Fan running status"),
    PointDefinition("HeatStage1",     PointType.BINARY, 2,  "Heating stage 1 output"),
    PointDefinition("HeatStage2",     PointType.BINARY, 3,  "Heating stage 2 output"),
    PointDefinition("CoolStage1",     PointType.BINARY, 4,  "Cooling stage 1 output"),
    PointDefinition("CoolStage2",     PointType.BINARY, 5,  "Cooling stage 2 output"),
    PointDefinition("FilterAlarm",    PointType.BINARY, 6,  "Dirty filter alarm"),
    PointDefinition("FreezeAlarm",    PointType.BINARY, 7,  "Freezestat alarm"),
    PointDefinition("OccOverride",    PointType.BINARY, 8,  "Occupancy override input", writable=True),
    PointDefinition("FanCmd",         PointType.BINARY, 9,  "Fan command output", writable=True),
    PointDefinition("EmergStop",      PointType.BINARY, 10, "Emergency stop"),
    PointDefinition("AlarmOutput",    PointType.BINARY, 11, "General alarm output"),
]

VMA1810_INTEGER: list[PointDefinition] = [
    PointDefinition("FanMode",     PointType.MULTISTATE, 0, "Fan mode",
                    states=["Off", "Auto", "On"], writable=True),
    PointDefinition("HVACMode",    PointType.MULTISTATE, 1, "HVAC system mode",
                    states=["Off", "Heat", "Cool", "Auto", "Fan Only"], writable=True),
    PointDefinition("OccSchedule", PointType.MULTISTATE, 2, "Occupancy schedule state",
                    states=["Unoccupied", "Occupied", "Bypass", "Standby"]),
    PointDefinition("CtrlAlarm",   PointType.MULTISTATE, 3, "Controller alarm code"),
]


# ── VMA-1400 / VMA-1600 (lighter variant — fewer points) ─────────────────────
VMA1400_ANALOG: list[PointDefinition] = VMA1810_ANALOG[:14]
VMA1400_BINARY: list[PointDefinition] = VMA1810_BINARY[:8]
VMA1400_INTEGER: list[PointDefinition] = VMA1810_INTEGER[:2]


# ── Public accessors ──────────────────────────────────────────────────────────

PROFILES: dict[str, dict] = {
    "vma": {
        "analog":  VMA1810_ANALOG,
        "binary":  VMA1810_BINARY,
        "integer": VMA1810_INTEGER,
        "description": "JCI VMA-1810 Variable Air Volume controller",
    },
    "vma1810": {
        "analog":  VMA1810_ANALOG,
        "binary":  VMA1810_BINARY,
        "integer": VMA1810_INTEGER,
        "description": "JCI VMA-1810 Variable Air Volume controller",
    },
    "vma1400": {
        "analog":  VMA1400_ANALOG,
        "binary":  VMA1400_BINARY,
        "integer": VMA1400_INTEGER,
        "description": "JCI VMA-1400/1600 Variable Air Volume controller",
    },
}
