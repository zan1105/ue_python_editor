from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Foliage",
    "type": "ProceduralFoliageSpawner",
    "domain_slug": "world",
    "family_slug": "foliage",
    "type_slug": "procedural_foliage_spawner",
    "asset_class": "ProceduralFoliageSpawner",
    "factory_hint": "ProceduralFoliageSpawnerFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

ProceduralFoliageSpawnerAction = build_action_class('ProceduralFoliageSpawnerAction', TYPE_SPEC)
