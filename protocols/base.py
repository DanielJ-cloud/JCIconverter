import asyncio
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Callable

from core.point import Point


class BaseDriver(ABC):
    """
    Abstract base all protocol drivers must implement.

    The gateway calls run() as an asyncio task. When a point value changes,
    the driver calls self._publish(point) which routes to the BACnet server.
    """

    def __init__(self, config: dict, publish_cb: Callable[[Point], None]):
        self.name: str = config.get("name", self.__class__.__name__)
        self._config = config
        self._publish = publish_cb
        self._running = False
        self._last_poll: datetime | None = None
        self._poll_errors: int = 0
        self._logger = logging.getLogger(f"{__name__}.{self.name}")

    @abstractmethod
    async def run(self) -> None:
        """Main loop — should run forever until cancelled."""

    @abstractmethod
    def get_status(self) -> dict:
        """Return a JSON-serialisable status dict for the web UI."""

    def _base_status(self) -> dict:
        return {
            "name": self.name,
            "protocol": self._config.get("protocol", "unknown"),
            "serial_port": self._config.get("serial_port", ""),
            "running": self._running,
            "last_poll": self._last_poll.isoformat() if self._last_poll else None,
            "poll_errors": self._poll_errors,
        }
