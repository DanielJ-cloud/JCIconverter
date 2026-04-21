"""
N2 frame encode / decode utilities.

All functions operate on plain bytes objects and raise ValueError on
malformed input so the driver can log and continue without crashing.
"""

import struct
from protocols.n2.constants import (
    STX, ETX, RESPONSE_FLAG,
    ANALOG_BYTES_PER_POINT, BINARY_POINTS_PER_BYTE, INTEGER_BYTES_PER_POINT,
    MAX_RESPONSE_DATA,
)


# ── Frame construction ────────────────────────────────────────────────────────

def build_read_request(address: int, command: int) -> bytes:
    """Build a no-payload read request frame."""
    chk = _checksum(bytes([address, command]))
    return bytes([STX, address, command, chk, ETX])


def build_write_request(address: int, command: int, data: bytes) -> bytes:
    """Build a write request frame with a data payload."""
    payload = bytes([address, command, len(data)]) + data
    chk = _checksum(payload)
    return bytes([STX]) + payload + bytes([chk, ETX])


# ── Frame parsing ─────────────────────────────────────────────────────────────

def parse_response(raw: bytes, expected_address: int, expected_command: int) -> bytes:
    """
    Validate and unpack a slave response frame.

    Returns the data payload bytes on success.
    Raises ValueError with a descriptive message on any framing error.
    """
    if len(raw) < 5:
        raise ValueError(f"Frame too short ({len(raw)} bytes): {raw.hex()}")

    if raw[0] != STX:
        raise ValueError(f"Missing STX, got 0x{raw[0]:02X}")

    if raw[-1] != ETX:
        raise ValueError(f"Missing ETX, got 0x{raw[-1]:02X}")

    addr_byte = raw[1]
    if addr_byte != (expected_address | RESPONSE_FLAG):
        raise ValueError(
            f"Address mismatch: expected 0x{expected_address | RESPONSE_FLAG:02X}, "
            f"got 0x{addr_byte:02X}"
        )

    cmd_byte = raw[2]
    if cmd_byte != expected_command:
        raise ValueError(
            f"Command mismatch: expected 0x{expected_command:02X}, got 0x{cmd_byte:02X}"
        )

    # Responses without a data count byte (e.g. write ACKs) have length 5
    if len(raw) == 5:
        chk_byte = raw[3]
        body = bytes([addr_byte, cmd_byte])
        if _checksum(body) != chk_byte:
            raise ValueError("Checksum error (no-data response)")
        return b""

    data_count = raw[3]
    expected_len = 5 + data_count   # STX ADDR CMD CNT DATA... CHK ETX
    if len(raw) < expected_len:
        raise ValueError(
            f"Truncated frame: expected {expected_len} bytes, got {len(raw)}"
        )

    data = raw[4 : 4 + data_count]
    chk_byte = raw[4 + data_count]
    body = bytes([addr_byte, cmd_byte, data_count]) + data
    if _checksum(body) != chk_byte:
        raise ValueError(f"Checksum error — body={body.hex()} expected={_checksum(body):02X} got={chk_byte:02X}")

    return data


# ── Data decoders ─────────────────────────────────────────────────────────────

def decode_analog(data: bytes) -> list[int]:
    """
    Decode analog response data into a list of raw signed int16 values.
    Caller applies per-point scaling from the device profile.
    """
    num_points = len(data) // ANALOG_BYTES_PER_POINT
    values = []
    for i in range(num_points):
        raw = struct.unpack_from(">h", data, i * 2)[0]   # big-endian signed int16
        values.append(raw)
    return values


def decode_binary(data: bytes, num_points: int) -> list[bool]:
    """
    Decode binary response data into a list of bool values.
    LSB of first byte = binary point 0.
    """
    values: list[bool] = []
    for byte in data:
        for bit in range(BINARY_POINTS_PER_BYTE):
            if len(values) >= num_points:
                break
            values.append(bool((byte >> bit) & 0x01))
    return values[:num_points]


def decode_integer(data: bytes) -> list[int]:
    """Decode integer/multistate response data into a list of uint8 values."""
    return list(data)


# ── Encoder for write data ────────────────────────────────────────────────────

def encode_analog_write(point_number: int, value: int) -> bytes:
    """
    Build the data payload for a write-analog command.
    value is a raw signed int16 (caller applies inverse scaling).
    """
    return bytes([point_number]) + struct.pack(">h", value)


def encode_binary_write(point_number: int, value: bool) -> bytes:
    return bytes([point_number, 0x01 if value else 0x00])


def encode_integer_write(point_number: int, value: int) -> bytes:
    return bytes([point_number, value & 0xFF])


# ── Internal helpers ──────────────────────────────────────────────────────────

def _checksum(data: bytes) -> int:
    """XOR checksum of all bytes in data."""
    result = 0
    for b in data:
        result ^= b
    return result
