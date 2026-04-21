"""
Generic N2 device profile.

Used when no specific profile matches a device type, or when the device type
is listed as "generic" or "auto" in the config.  The driver reads whatever the
device sends back and creates a BACnet object for every point, named by type
and index (e.g. AI_1, AO_3, BI_2).

Scale defaults to 0.1 for analog points — i.e. a raw value of 725 becomes
72.5 engineering units.  Override per-device in the profile if your device
uses a different scale.
"""

from core.point import PointDefinition, PointType

# Default analog scale: most N2 devices transmit (value × 10) as int16
DEFAULT_ANALOG_SCALE = 0.1


def build_analog_definitions(num_ai: int, num_ao: int) -> list[PointDefinition]:
    defs: list[PointDefinition] = []
    for i in range(num_ai):
        defs.append(PointDefinition(
            name=f"AI_{i + 1}",
            point_type=PointType.ANALOG,
            index=i,
            description=f"Analog Input {i + 1}",
            units="",
            scale=DEFAULT_ANALOG_SCALE,
            writable=False,
        ))
    for i in range(num_ao):
        defs.append(PointDefinition(
            name=f"AO_{i + 1}",
            point_type=PointType.ANALOG,
            index=num_ai + i,
            description=f"Analog Output {i + 1}",
            units="",
            scale=DEFAULT_ANALOG_SCALE,
            writable=True,
        ))
    return defs


def build_binary_definitions(num_bi: int, num_bo: int) -> list[PointDefinition]:
    defs: list[PointDefinition] = []
    for i in range(num_bi):
        defs.append(PointDefinition(
            name=f"BI_{i + 1}",
            point_type=PointType.BINARY,
            index=i,
            description=f"Binary Input {i + 1}",
            writable=False,
        ))
    for i in range(num_bo):
        defs.append(PointDefinition(
            name=f"BO_{i + 1}",
            point_type=PointType.BINARY,
            index=num_bi + i,
            description=f"Binary Output {i + 1}",
            writable=True,
        ))
    return defs


def build_integer_definitions(num_int: int) -> list[PointDefinition]:
    return [
        PointDefinition(
            name=f"INT_{i + 1}",
            point_type=PointType.MULTISTATE,
            index=i,
            description=f"Integer/Multistate {i + 1}",
            writable=True,
        )
        for i in range(num_int)
    ]
