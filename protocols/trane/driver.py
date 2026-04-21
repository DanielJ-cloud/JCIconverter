"""
Trane Comm4 / Tracer protocol driver — STUB.

Trane's legacy field bus protocols include:
  Comm4    — RS-485, 9600 baud, used on older Tracer Summit / Tracer 100 systems
  Comm5    — RS-485, 9600 baud, extended version of Comm4
  LonWorks — used on some Tracer SC and Tracer ES systems (separate hardware)

Comm4/5 are proprietary.  Trane publishes BACnet and Modbus integration guides
for newer equipment; the Comm4 frame format is only partially documented through
third-party gateway datasheets.

Implementation status: STUB — see Siemens note above for what needs to be done.

What needs to be built here
---------------------------
1. Comm4 frame encode/decode.
2. Device profiles:
     Tracer UC400/UC600 (unitary controllers)
     Tracer ZN010/ZN510 (zone controllers)
     Tracer CH530 (chiller plant controller)
3. Mapping of Trane object IDs to engineering values.

Contribution welcome — packet captures from a live Comm4 system are the most
valuable starting point.
"""

import asyncio
import logging
from typing import Callable

from core.point import Point
from protocols.base import BaseDriver

logger = logging.getLogger(__name__)


class TraneDriver(BaseDriver):

    def __init__(self, config: dict, publish_cb: Callable[[Point], None]):
        super().__init__(config, publish_cb)
        self._port = config.get("serial_port", "")

    async def run(self) -> None:
        self._running = True
        logger.warning(
            f"[{self.name}] Trane Comm4 driver is not yet implemented. "
            f"Bus '{self.name}' on {self._port} will not publish any points. "
            "See protocols/trane/driver.py for the contribution roadmap."
        )
        try:
            while True:
                await asyncio.sleep(60)
        except asyncio.CancelledError:
            pass
        finally:
            self._running = False

    def get_status(self) -> dict:
        status = self._base_status()
        status["note"] = "Not yet implemented — see protocols/trane/driver.py"
        return status
