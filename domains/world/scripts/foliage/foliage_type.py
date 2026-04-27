from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Foliage",
    "type": "FoliageType",
    "domain_slug": "world",
    "family_slug": "foliage",
    "type_slug": "foliage_type",
    "asset_class": "FoliageType",
    "factory_hint": "FoliageTypeFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

FoliageTypeAction = build_action_class('FoliageTypeAction', TYPE_SPEC)
