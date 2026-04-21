"""
JCIconverter — Multi-vendor BMS to BACnet/IP Gateway
=====================================================

Usage:
  python main.py                    # uses config.yaml in current directory
  python main.py /path/to/config.yaml

Requires Python 3.11+ and the packages in requirements.txt.
"""

import asyncio
import logging
import sys
from pathlib import Path

import yaml


def load_config(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        print(f"ERROR: Config file not found: {p.resolve()}", file=sys.stderr)
        print("Copy config.example.yaml to config.yaml and edit it.", file=sys.stderr)
        sys.exit(1)
    with open(p) as f:
        return yaml.safe_load(f)


def configure_logging(config: dict) -> None:
    level_name = config.get("logging", {}).get("level", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s  %(name)-28s %(levelname)-8s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    # Quiet noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("bacpypes3").setLevel(logging.WARNING)


async def main() -> None:
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"
    config = load_config(config_path)
    configure_logging(config)

    from core.gateway import Gateway

    gateway = Gateway(config)
    await gateway.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
