from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class PointType(str, Enum):
    ANALOG = "analog"
    BINARY = "binary"
    MULTISTATE = "multistate"


class PointQuality(str, Enum):
    GOOD = "good"
    STALE = "stale"
    FAULT = "fault"
    UNKNOWN = "unknown"


@dataclass
class PointDefinition:
    """Static definition of a point from a device profile."""
    name: str
    point_type: PointType
    index: int           # zero-based position in the device's response array
    description: str = ""
    units: str = ""
    scale: float = 1.0   # multiply raw int16 by this to get engineering value
    offset: float = 0.0  # add after scaling
    writable: bool = False
    states: list[str] = field(default_factory=list)  # for multistate: state names


@dataclass
class Point:
    """Live data point — one BACnet object."""
    bus_name: str
    device_name: str
    device_address: int
    point_name: str
    point_type: PointType
    instance: int              # BACnet object instance number (unique per type)
    description: str = ""
    units: str = ""
    scale: float = 1.0
    offset: float = 0.0
    writable: bool = False
    states: list[str] = field(default_factory=list)
    raw_value: Any = None
    engineering_value: Any = None
    quality: PointQuality = PointQuality.UNKNOWN
    last_updated: Optional[datetime] = None

    @property
    def key(self) -> str:
        return f"{self.bus_name}.{self.device_name}.{self.point_name}"

    @property
    def bacnet_object_name(self) -> str:
        # BACnet object names must be unique across the whole device
        return f"{self.device_name}_{self.point_name}"

    def apply_raw(self, raw: Any) -> None:
        self.raw_value = raw
        self.last_updated = datetime.now()
        if raw is None:
            self.quality = PointQuality.FAULT
            self.engineering_value = None
            return
        if self.point_type == PointType.ANALOG:
            self.engineering_value = round(float(raw) * self.scale + self.offset, 4)
        elif self.point_type == PointType.BINARY:
            self.engineering_value = bool(raw)
        else:
            self.engineering_value = int(raw)
        self.quality = PointQuality.GOOD
