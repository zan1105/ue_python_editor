from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Landscape",
    "type": "LandscapeGrassType",
    "domain_slug": "world",
    "family_slug": "landscape",
    "type_slug": "landscape_grass_type",
    "asset_class": "LandscapeGrassType",
    "factory_hint": "LandscapeGrassTypeFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

LandscapeGrassTypeAction = build_action_class('LandscapeGrassTypeAction', TYPE_SPEC)
