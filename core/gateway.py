import asyncio
import logging
from typing import Callable

from core.bacnet_server import BACnetServer
from core.point import Point

logger = logging.getLogger(__name__)

_DRIVER_MAP: dict[str, type] = {}


def _load_drivers() -> None:
    from protocols.n2.driver import N2Driver
    from protocols.siemens.driver import SiemensDriver
    from protocols.trane.driver import TraneDriver

    _DRIVER_MAP.update({
        "n2": N2Driver,
        "siemens": SiemensDriver,
        "trane": TraneDriver,
    })


class Gateway:
    def __init__(self, config: dict):
        _load_drivers()
        self._config = config
        self.bacnet = BACnetServer(config["bacnet"])
        self._point_cache: dict[str, Point] = {}
        self.drivers: list = []

        for bus_cfg in config.get("buses", []):
            protocol = bus_cfg.get("protocol", "").lower()
            driver_cls = _DRIVER_MAP.get(protocol)
            if driver_cls is None:
                raise ValueError(
                    f"Bus '{bus_cfg.get('name')}': unknown protocol '{protocol}'. "
                    f"Supported: {list(_DRIVER_MAP)}"
                )
            self.drivers.append(driver_cls(bus_cfg, self._on_point_update))

        if not self.drivers:
            logger.warning("No buses configured — gateway will run but publish nothing.")

    def _on_point_update(self, point: Point) -> None:
        self._point_cache[point.key] = point
        self.bacnet.update_point(point)

    async def run(self) -> None:
        logger.info("Starting gateway")
        await self.bacnet.start()

        tasks: list[asyncio.Task] = [
            asyncio.create_task(d.run(), name=f"driver-{d.name}") for d in self.drivers
        ]

        web_cfg = self._config.get("web", {"host": "0.0.0.0", "port": 8080})
        tasks.append(asyncio.create_task(self._run_web(web_cfg), name="web"))

        logger.info(
            f"Gateway up — BACnet device {self._config['bacnet']['device_id']}, "
            f"web UI http://{web_cfg['host']}:{web_cfg['port']}"
        )

        try:
            await asyncio.gather(*tasks)
        except (asyncio.CancelledError, KeyboardInterrupt):
            logger.info("Shutdown signal received")
        finally:
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            await self.bacnet.stop()
            logger.info("Gateway stopped")

    async def _run_web(self, web_cfg: dict) -> None:
        import uvicorn
        from web.app import create_app

        app = create_app(self)
        config = uvicorn.Config(
            app,
            host=web_cfg["host"],
            port=web_cfg["port"],
            log_level="warning",
            loop="none",   # reuse the running asyncio loop
        )
        server = uvicorn.Server(config)
        await server.serve()

    def get_all_points(self) -> list[Point]:
        return sorted(self._point_cache.values(), key=lambda p: p.key)

    def get_driver_status(self) -> list[dict]:
        return [d.get_status() for d in self.drivers]
