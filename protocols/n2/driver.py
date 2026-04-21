"""
JCI Metasys N2 master driver.

This driver acts as the N2 bus master.  It polls each configured device in
sequence, decodes the response, and publishes updated Point values via the
callback provided by the Gateway.

IMPORTANT — bus topology
------------------------
N2 is single-master.  If a JCI NCM / NAE / NAE is still connected to the
same RS-485 trunk, power it down or physically disconnect it from the bus
before enabling this driver.  Running two masters simultaneously causes
collisions and undefined behaviour on every device on the trunk.

Debug tip
---------
Set log level to DEBUG in config.yaml to see every raw frame exchange.
This makes it easy to verify the protocol against real hardware and identify
any device-specific quirks.
"""

import asyncio
import logging
import struct
from datetime import datetime
from typing import Callable

import serial
import serial.rs485

from core.point import Point, PointType, PointQuality
from protocols.base import BaseDriver
from protocols.n2 import constants as C
from protocols.n2.frames import (
    build_read_request,
    build_write_request,
    parse_response,
    decode_analog,
    decode_binary,
    decode_integer,
    encode_analog_write,
    encode_binary_write,
    encode_integer_write,
)
from protocols.n2.devices.registry import get_definitions, get_profile

logger = logging.getLogger(__name__)


class N2Device:
    """Runtime state for a single N2 device on the bus."""

    def __init__(self, config: dict, bus_name: str, bus_index: int):
        self.address: int = int(config["address"])
        self.name: str = config["name"]
        self.device_type: str = config.get("type", "generic").lower()
        self.description: str = config.get("description", "")
        self.bus_name = bus_name

        analog_defs, binary_defs, integer_defs = get_definitions(self.device_type)
        self.analog_defs = analog_defs
        self.binary_defs = binary_defs
        self.integer_defs = integer_defs

        # Build Point objects (pre-allocated, values filled in during polling)
        # BACnet instance = bus_index*100000 + address*100 + point_index (unique per type)
        base = bus_index * 100_000 + self.address * 100

        self.analog_points: list[Point] = [
            Point(
                bus_name=bus_name,
                device_name=self.name,
                device_address=self.address,
                point_name=d.name,
                point_type=PointType.ANALOG,
                instance=base + i,
                description=d.description or self.description,
                units=d.units,
                scale=d.scale,
                offset=d.offset,
                writable=d.writable,
            )
            for i, d in enumerate(analog_defs)
        ]

        self.binary_points: list[Point] = [
            Point(
                bus_name=bus_name,
                device_name=self.name,
                device_address=self.address,
                point_name=d.name,
                point_type=PointType.BINARY,
                instance=base + i,
                description=d.description or self.description,
                writable=d.writable,
            )
            for i, d in enumerate(binary_defs)
        ]

        self.integer_points: list[Point] = [
            Point(
                bus_name=bus_name,
                device_name=self.name,
                device_address=self.address,
                point_name=d.name,
                point_type=PointType.MULTISTATE,
                instance=base + i,
                description=d.description or self.description,
                states=d.states,
                writable=d.writable,
            )
            for i, d in enumerate(integer_defs)
        ]

        self.last_seen: datetime | None = None
        self.consecutive_errors: int = 0
        self.online: bool = False

    def all_points(self) -> list[Point]:
        return self.analog_points + self.binary_points + self.integer_points


class N2Driver(BaseDriver):

    def __init__(self, config: dict, publish_cb: Callable[[Point], None]):
        super().__init__(config, publish_cb)
        self._serial: serial.Serial | None = None
        self._port = config["serial_port"]
        self._baud = int(config.get("baud_rate", C.DEFAULT_BAUD))
        self._poll_interval = float(config.get("poll_interval", 5))
        self._response_timeout = float(config.get("response_timeout", 0.5))
        self._rts_control = bool(config.get("rts_direction_control", False))

        self._devices: list[N2Device] = []
        bus_index = id(self) % 10  # cheap bus index for instance namespacing

        for i, dev_cfg in enumerate(config.get("devices", [])):
            self._devices.append(N2Device(dev_cfg, self.name, bus_index))

        if not self._devices:
            self._logger.warning("No devices configured on this bus.")

    # ── Public interface ──────────────────────────────────────────────────────

    async def run(self) -> None:
        self._running = True
        self._logger.info(
            f"N2 driver starting on {self._port} @ {self._baud} baud, "
            f"{len(self._devices)} device(s), poll every {self._poll_interval}s"
        )
        try:
            await self._open_serial()
            while True:
                poll_start = asyncio.get_event_loop().time()
                await self._poll_all_devices()
                self._last_poll = datetime.now()
                elapsed = asyncio.get_event_loop().time() - poll_start
                sleep = max(0.0, self._poll_interval - elapsed)
                await asyncio.sleep(sleep)
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            self._logger.error(f"Fatal driver error: {exc}", exc_info=True)
        finally:
            self._close_serial()
            self._running = False

    def get_status(self) -> dict:
        status = self._base_status()
        status["devices"] = [
            {
                "address": d.address,
                "name": d.name,
                "type": d.device_type,
                "online": d.online,
                "last_seen": d.last_seen.isoformat() if d.last_seen else None,
                "consecutive_errors": d.consecutive_errors,
                "point_count": len(d.all_points()),
            }
            for d in self._devices
        ]
        return status

    # ── Serial port management ────────────────────────────────────────────────

    async def _open_serial(self) -> None:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._open_serial_sync)

    def _open_serial_sync(self) -> None:
        self._serial = serial.Serial(
            port=self._port,
            baudrate=self._baud,
            bytesize=C.DEFAULT_BYTESIZE,
            parity=C.DEFAULT_PARITY,
            stopbits=C.DEFAULT_STOPBITS,
            timeout=self._response_timeout,
            write_timeout=1.0,
        )
        if self._rts_control:
            self._serial.rs485_mode = serial.rs485.RS485Settings(
                rts_level_for_tx=True,
                rts_level_for_rx=False,
                delay_before_tx=0.0,
                delay_before_rx=0.0,
            )
        self._logger.info(f"Serial port {self._port} opened")

    def _close_serial(self) -> None:
        if self._serial and self._serial.is_open:
            self._serial.close()
            self._logger.info(f"Serial port {self._port} closed")

    # ── Poll cycle ────────────────────────────────────────────────────────────

    async def _poll_all_devices(self) -> None:
        loop = asyncio.get_event_loop()
        for device in self._devices:
            try:
                await loop.run_in_executor(None, self._poll_device, device)
                device.consecutive_errors = 0
                device.online = True
                device.last_seen = datetime.now()
            except Exception as exc:
                device.consecutive_errors += 1
                device.online = False
                self._poll_errors += 1
                self._logger.warning(
                    f"Device {device.name} (addr {device.address}): {exc}"
                    + (" — marking offline" if device.consecutive_errors >= 3 else "")
                )
                if device.consecutive_errors >= 3:
                    self._mark_device_fault(device)
            # Minimum gap between requests to avoid bus flooding
            await asyncio.sleep(C.MIN_INTER_REQUEST_MS / 1000)

    def _poll_device(self, device: N2Device) -> None:
        """Synchronous poll of a single device — runs in thread executor."""
        if self._serial is None or not self._serial.is_open:
            raise RuntimeError("Serial port not open")

        if device.analog_defs:
            raw = self._transact(device.address, C.CMD_READ_ANALOG, b"")
            values = decode_analog(raw)
            for i, pt in enumerate(device.analog_points):
                raw_val = values[i] if i < len(values) else None
                pt.apply_raw(raw_val)
                self._publish(pt)

        if device.binary_defs:
            raw = self._transact(device.address, C.CMD_READ_BINARY, b"")
            values = decode_binary(raw, len(device.binary_defs))
            for i, pt in enumerate(device.binary_points):
                raw_val = values[i] if i < len(values) else None
                pt.apply_raw(raw_val)
                self._publish(pt)

        if device.integer_defs:
            raw = self._transact(device.address, C.CMD_READ_INTEGER, b"")
            values = decode_integer(raw)
            for i, pt in enumerate(device.integer_points):
                raw_val = values[i] if i < len(values) else None
                pt.apply_raw(raw_val)
                self._publish(pt)

    def _transact(self, address: int, command: int, data: bytes) -> bytes:
        """
        Send a request and return the response payload bytes.
        Flushes the input buffer before sending to discard any stale bytes.
        """
        if data:
            frame = build_write_request(address, command, data)
        else:
            frame = build_read_request(address, command)

        self._logger.debug(f"TX addr={address:#04x} cmd={command:#04x} → {frame.hex()}")

        self._serial.reset_input_buffer()
        self._serial.write(frame)

        # Read response: read until ETX or timeout
        response = self._read_response()

        self._logger.debug(f"RX ← {response.hex()}")

        return parse_response(response, address, command)

    def _read_response(self) -> bytes:
        """
        Read bytes from serial until ETX is received or timeout expires.
        The timeout is set on the serial port object itself.
        """
        buf = bytearray()
        while True:
            byte = self._serial.read(1)
            if not byte:
                # Timeout — return what we have (parse_response will raise)
                break
            buf.extend(byte)
            if byte[0] == C.ETX and len(buf) > 2:
                break
            if len(buf) > C.MAX_RESPONSE_DATA + 6:
                self._logger.warning("Response exceeded max size, discarding")
                break
        return bytes(buf)

    # ── Write support ─────────────────────────────────────────────────────────

    async def write_point(self, point: Point, value: object) -> bool:
        """
        Write a value to a writable N2 point.  Returns True on success.
        Called from the web UI or external BACnet write requests.
        """
        device = next(
            (d for d in self._devices if d.name == point.device_name), None
        )
        if device is None:
            return False

        loop = asyncio.get_event_loop()
        try:
            await loop.run_in_executor(
                None, self._write_point_sync, device, point, value
            )
            return True
        except Exception as exc:
            self._logger.error(f"Write failed for {point.key}: {exc}")
            return False

    def _write_point_sync(self, device: N2Device, point: Point, value: object) -> None:
        if point.point_type == PointType.ANALOG:
            idx = next(
                i for i, p in enumerate(device.analog_points) if p.key == point.key
            )
            raw = int(float(value) / point.scale)
            data = encode_analog_write(idx, raw)
            self._transact(device.address, C.CMD_WRITE_ANALOG, data)

        elif point.point_type == PointType.BINARY:
            idx = next(
                i for i, p in enumerate(device.binary_points) if p.key == point.key
            )
            data = encode_binary_write(idx, bool(value))
            self._transact(device.address, C.CMD_WRITE_BINARY, data)

        elif point.point_type == PointType.MULTISTATE:
            idx = next(
                i for i, p in enumerate(device.integer_points) if p.key == point.key
            )
            data = encode_integer_write(idx, int(value))
            self._transact(device.address, C.CMD_WRITE_INTEGER, data)

    # ── Fault handling ────────────────────────────────────────────────────────

    def _mark_device_fault(self, device: N2Device) -> None:
        for pt in device.all_points():
            pt.quality = PointQuality.FAULT
            pt.engineering_value = None
            self._publish(pt)
