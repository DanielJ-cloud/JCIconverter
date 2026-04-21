"""
JCI Metasys N2 protocol constants.

Source basis: publicly available third-party N2 Open implementation guides
published by drive and equipment manufacturers (Parker/Eurotherm HA470901,
Trane BAS-SVX26B-EN, ILC CS1005, FieldServer FS-8700-19, ICC Designs N2 Master
driver manual) and independent protocol analyses.

Frame format
------------
Request (master → slave):
  STX  ADDR  CMD  CHK  ETX                   (read — no data payload)
  STX  ADDR  CMD  CNT  DATA[0..CNT-1]  CHK  ETX  (write — data payload)

Response (slave → master):
  STX  (ADDR|0x80)  CMD  CNT  DATA[0..CNT-1]  CHK  ETX

Where:
  STX  = 0x02
  ETX  = 0x03
  CHK  = XOR of every byte between STX and ETX (exclusive),
         i.e. XOR(ADDR, CMD, [CNT], DATA...)
  0x80 flag on address byte signals a slave response

Calibration note
----------------
If you see malformed responses on real hardware, capture the raw bytes with
N2Driver running at DEBUG level and compare against your device's installation
manual — command codes and data layout can vary slightly between device generations.
"""

# Frame delimiters
STX = 0x02
ETX = 0x03

# High-bit mask that slaves OR onto their address in responses
RESPONSE_FLAG = 0x80

# Maximum valid N2 device address
MAX_ADDRESS = 255

# Default serial parameters
DEFAULT_BAUD = 9600
DEFAULT_BYTESIZE = 8
DEFAULT_PARITY = "N"
DEFAULT_STOPBITS = 1

# ── Command codes ────────────────────────────────────────────────────────────
CMD_READ_ANALOG   = 0x61   # Read all analog points (AI + AO)
CMD_WRITE_ANALOG  = 0x62   # Write single analog output; data=[pt, val_hi, val_lo]
CMD_READ_BINARY   = 0x63   # Read all binary points (BI + BO), packed bits
CMD_WRITE_BINARY  = 0x64   # Write single binary output; data=[pt, value]
CMD_READ_INTEGER  = 0x67   # Read all integer/multistate points
CMD_WRITE_INTEGER = 0x68   # Write single integer output; data=[pt, value]
CMD_READ_DEV_INFO = 0x20   # Read device type / firmware info

# ── Data encoding ────────────────────────────────────────────────────────────
# Analog values: big-endian signed int16 per point.
#   engineering_value = raw_int16 * scale + offset  (scale defined per device profile)
ANALOG_BYTES_PER_POINT = 2

# Binary values: 8 points packed per byte, LSB = lowest-numbered point of that byte.
BINARY_POINTS_PER_BYTE = 8

# Integer/multistate values: 1 unsigned byte per point (0–255).
INTEGER_BYTES_PER_POINT = 1

# Maximum total response data bytes we will ever try to read (safety cap)
MAX_RESPONSE_DATA = 512

# Minimum inter-request gap on the RS-485 bus (ms) — prevents bus flooding
MIN_INTER_REQUEST_MS = 50
