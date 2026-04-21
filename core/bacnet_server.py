import asyncio
import logging
import socket
import struct
from typing import Optional

from bacpypes3.app import Application
from bacpypes3.local.device import DeviceObject
from bacpypes3.object import (
    AnalogValueObject,
    BinaryValueObject,
    MultiStateValueObject,
)
from bacpypes3.basetypes import EngineeringUnits
from bacpypes3.pdu import Address

from core.point import Point, PointType, PointQuality

logger = logging.getLogger(__name__)


def _detect_local_address() -> str:
    """Return 'ip/prefixlen' for the primary outbound interface."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        # Default to /24 — user can override in config if subnet differs
        return f"{ip}/24"
    except Exception:
        return "127.0.0.1/8"


def _prefix_from_netmask(netmask: str) -> int:
    return bin(struct.unpack(">I", socket.inet_aton(netmask))[0]).count("1")


class BACnetServer:
    def __init__(self, config: dict):
        self._config = config
        self._app: Optional[Application] = None
        self._objects: dict[str, object] = {}  # key → bacpypes3 object
        self._instance_counters: dict[str, int] = {
            "analog-value": 0,
            "binary-value": 0,
            "multi-state-value": 0,
        }

        raw_addr = config.get("address", "auto")
        if raw_addr == "auto":
            self._address = _detect_local_address()
        else:
            self._address = raw_addr
        logger.info(f"BACnet/IP address: {self._address}")

    async def start(self) -> None:
        device_id = self._config["device_id"]
        device_name = self._config.get("device_name", "N2-BACnet-Gateway")
        vendor_id = self._config.get("vendor_id", 999)

        device_object = DeviceObject(
            objectName=device_name,
            objectIdentifier=("device", device_id),
            maxApduLengthAccepted=1024,
            segmentationSupported="noSegmentation",
            vendorIdentifier=vendor_id,
            vendorName=self._config.get("vendor_name", "OpenBMS"),
            modelName=self._config.get("model_name", "JCIconverter"),
            applicationSoftwareVersion="1.0",
            description="JCI N2 / Multi-vendor BMS to BACnet/IP Gateway",
        )

        self._app = Application.from_object_list([device_object], self._address)
        logger.info(
            f"BACnet server started: device {device_id} '{device_name}' on {self._address}"
        )

    async def stop(self) -> None:
        if self._app:
            self._app.close()
            self._app = None

    def _next_instance(self, obj_type: str) -> int:
        self._instance_counters[obj_type] += 1
        return self._instance_counters[obj_type]

    def update_point(self, point: Point) -> None:
        if self._app is None:
            return

        obj = self._objects.get(point.key)

        if obj is None:
            obj = self._create_object(point)
            if obj is None:
                return
            self._objects[point.key] = obj
            self._app.add_object(obj)
            logger.debug(f"Registered BACnet object: {point.bacnet_object_name}")

        if point.quality == PointQuality.FAULT:
            obj.outOfService = True
            return

        obj.outOfService = False
        if point.point_type == PointType.ANALOG:
            obj.presentValue = float(point.engineering_value or 0.0)
        elif point.point_type == PointType.BINARY:
            obj.presentValue = "active" if point.engineering_value else "inactive"
        else:
            obj.presentValue = int(point.engineering_value or 1)

    def _create_object(self, point: Point) -> Optional[object]:
        name = point.bacnet_object_name

        if point.point_type == PointType.ANALOG:
            instance = point.instance or self._next_instance("analog-value")
            units = _map_units(point.units)
            return AnalogValueObject(
                objectIdentifier=("analog-value", instance),
                objectName=name,
                presentValue=0.0,
                units=units,
                description=point.description,
                covIncrement=0.1,
                outOfService=False,
            )

        if point.point_type == PointType.BINARY:
            instance = point.instance or self._next_instance("binary-value")
            return BinaryValueObject(
                objectIdentifier=("binary-value", instance),
                objectName=name,
                presentValue="inactive",
                description=point.description,
                outOfService=False,
            )

        if point.point_type == PointType.MULTISTATE:
            instance = point.instance or self._next_instance("multi-state-value")
            num_states = max(len(point.states), 2)
            return MultiStateValueObject(
                objectIdentifier=("multi-state-value", instance),
                objectName=name,
                numberOfStates=num_states,
                presentValue=1,
                stateText=point.states or [str(i) for i in range(1, num_states + 1)],
                description=point.description,
                outOfService=False,
            )

        logger.warning(f"Unknown point type for {name}: {point.point_type}")
        return None

    def get_registered_count(self) -> int:
        return len(self._objects)


def _map_units(units_str: str) -> EngineeringUnits:
    """Map common unit strings to BACnet EngineeringUnits."""
    mapping = {
        "degF": "degrees-fahrenheit",
        "degC": "degrees-celsius",
        "°F": "degrees-fahrenheit",
        "°C": "degrees-celsius",
        "%RH": "percent-relative-humidity",
        "%": "percent",
        "CFM": "cubic-feet-per-minute",
        "GPM": "us-gallons-per-minute",
        "PSI": "pounds-force-per-square-inch",
        "inWC": "inches-of-water",
        "inHg": "inches-of-mercury",
        "V": "volts",
        "mA": "milliamperes",
        "kW": "kilowatts",
        "kWh": "kilowatt-hours",
        "RPM": "revolutions-per-minute",
        "Hz": "hertz",
        "": "no-units",
    }
    return EngineeringUnits(mapping.get(units_str, "no-units"))
