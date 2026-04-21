import asyncio
import logging
from typing import TYPE_CHECKING

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from pydantic import BaseModel

if TYPE_CHECKING:
    from core.gateway import Gateway

logger = logging.getLogger(__name__)

_TEMPLATES = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


class WriteRequest(BaseModel):
    value: float | bool | int | str


def create_app(gateway: "Gateway") -> FastAPI:
    app = FastAPI(title="JCIconverter", docs_url=None, redoc_url=None)

    @app.get("/", response_class=HTMLResponse)
    async def dashboard(request: Request):
        return _TEMPLATES.TemplateResponse(
            "index.html",
            {
                "request": request,
                "bacnet_device_id": gateway._config["bacnet"]["device_id"],
                "bacnet_address": gateway.bacnet._address,
            },
        )

    @app.get("/api/status")
    async def api_status():
        return {
            "bacnet_device_id": gateway._config["bacnet"]["device_id"],
            "bacnet_address": gateway.bacnet._address,
            "bacnet_objects": gateway.bacnet.get_registered_count(),
            "buses": gateway.get_driver_status(),
        }

    @app.get("/api/points")
    async def api_points():
        points = gateway.get_all_points()
        return [
            {
                "key": p.key,
                "bus": p.bus_name,
                "device": p.device_name,
                "point": p.point_name,
                "type": p.point_type.value,
                "value": p.engineering_value,
                "units": p.units,
                "quality": p.quality.value,
                "writable": p.writable,
                "description": p.description,
                "last_updated": p.last_updated.isoformat() if p.last_updated else None,
                "bacnet_instance": p.instance,
            }
            for p in points
        ]

    @app.get("/api/points/{bus_name}/{device_name}")
    async def api_device_points(bus_name: str, device_name: str):
        points = [
            p for p in gateway.get_all_points()
            if p.bus_name == bus_name and p.device_name == device_name
        ]
        if not points:
            raise HTTPException(status_code=404, detail="Device not found")
        return [
            {
                "point": p.point_name,
                "type": p.point_type.value,
                "value": p.engineering_value,
                "units": p.units,
                "quality": p.quality.value,
                "writable": p.writable,
                "description": p.description,
                "last_updated": p.last_updated.isoformat() if p.last_updated else None,
            }
            for p in points
        ]

    @app.post("/api/write/{bus_name}/{device_name}/{point_name}")
    async def api_write_point(
        bus_name: str, device_name: str, point_name: str, body: WriteRequest
    ):
        target = next(
            (
                p for p in gateway.get_all_points()
                if p.bus_name == bus_name
                and p.device_name == device_name
                and p.point_name == point_name
            ),
            None,
        )
        if target is None:
            raise HTTPException(status_code=404, detail="Point not found")
        if not target.writable:
            raise HTTPException(status_code=403, detail="Point is not writable")

        driver = next(
            (d for d in gateway.drivers if d.name == bus_name), None
        )
        if driver is None:
            raise HTTPException(status_code=404, detail="Bus driver not found")

        success = await driver.write_point(target, body.value)
        if not success:
            raise HTTPException(status_code=500, detail="Write failed — check driver logs")

        return {"status": "ok", "point": target.key, "value": body.value}

    return app
