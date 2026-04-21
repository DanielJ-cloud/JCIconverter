"""
Device type registry — maps type strings from config.yaml to point definitions.

To add a new device type:
  1. Create a module in protocols/n2/devices/ with a PROFILES dict
  2. Import it here and call register_profiles()
"""

from core.point import PointDefinition, PointType
from protocols.n2.devices import generic

_REGISTRY: dict[str, dict] = {}


def _load_builtin_profiles() -> None:
    from protocols.n2.devices import vma, tec, ahu

    for module in (vma, tec, ahu):
        for type_name, profile in module.PROFILES.items():
            _REGISTRY[type_name.lower()] = profile


def get_profile(device_type: str) -> dict | None:
    if not _REGISTRY:
        _load_builtin_profiles()
    return _REGISTRY.get(device_type.lower())


def list_known_types() -> list[str]:
    if not _REGISTRY:
        _load_builtin_profiles()
    return sorted(_REGISTRY.keys())


def get_definitions(
    device_type: str,
    num_analog: int = 0,
    num_binary: int = 0,
    num_integer: int = 0,
) -> tuple[list[PointDefinition], list[PointDefinition], list[PointDefinition]]:
    """
    Return (analog_defs, binary_defs, integer_defs) for a device type.

    For named profiles the definitions come from the profile.
    For 'generic' / 'auto' or unknown types, definitions are built from
    the actual point counts discovered during polling.
    """
    profile = get_profile(device_type)

    if profile:
        return (
            profile.get("analog", []),
            profile.get("binary", []),
            profile.get("integer", []),
        )

    # Fall back to generic numbered definitions
    num_ai = max(0, num_analog // 2)
    num_ao = num_analog - num_ai
    num_bi = max(0, num_binary // 2)
    num_bo = num_binary - num_bi

    return (
        generic.build_analog_definitions(num_ai, num_ao),
        generic.build_binary_definitions(num_bi, num_bo),
        generic.build_integer_definitions(num_integer),
    )
