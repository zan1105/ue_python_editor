from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Level",
    "type": "Map",
    "domain_slug": "world",
    "family_slug": "level",
    "type_slug": "map",
    "asset_class": "World",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "special_world_map",
    "notes": [
        "Uses LevelEditorSubsystem for map creation/loading."
    ]
}

MapAction = build_action_class('MapAction', TYPE_SPEC)
