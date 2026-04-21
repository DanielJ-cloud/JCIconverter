"""
Siemens Apogee FLN (Field Level Network) driver — STUB.

FLN is Siemens' proprietary RS-485 protocol used on the P1 and P2 bus levels
of the Apogee / Insight BAS.  It operates at 9600 baud (P1) or 4800 baud (P2)
on RS-485, using a master-slave token-passing variant.

Implementation status: STUB — bus / serial structure is wired up but the
FLN frame parser and device profiles are not yet implemented.

What needs to be built here
---------------------------
1. FLN frame encode/decode (proprietary — requires packet capture from a live
   Siemens system or access to the P1/P2 bus integration guide).
2. Device profiles for common Siemens field devices:
     MEC (modular equipment controller)
     RMU (room module unit)
     TEC (Siemens terminal equipment controller — different from JCI TEC)
     PTU (portable operator's unit emulation)
3. Point map definitions matching Siemens' object model.

Contribution welcome — if you have FLN protocol documentation or packet
captures, open a PR adding protocols/siemens/frames.py and device profiles.
"""

import asyncio
import logging
from typing import Callable

from core.point import Point
from protocols.base import BaseDriver

logger = logging.getLogger(__name__)


class SiemensDriver(BaseDriver):

    def __init__(self, config: dict, publish_cb: Callable[[Point], None]):
        super().__init__(config, publish_cb)
        self._port = config.get("serial_port", "")

    async def run(self) -> None:
        self._running = True
        logger.warning(
            f"[{self.name}] Siemens FLN driver is not yet implemented. "
            f"Bus '{self.name}' on {self._port} will not publish any points. "
            "See protocols/siemens/driver.py for the contribution roadmap."
        )
        # Park here so the task doesn't exit and crash the gather()
        try:
            while True:
                await asyncio.sleep(60)
        except asyncio.CancelledError:
            pass
        finally:
            self._running = False

    def get_status(self) -> dict:
        status = self._base_status()
        status["note"] = "Not yet implemented — see protocols/siemens/driver.py"
        return status
