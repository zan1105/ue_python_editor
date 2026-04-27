from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Partition",
    "type": "HLODLayer",
    "domain_slug": "world",
    "family_slug": "partition",
    "type_slug": "hlod_layer",
    "asset_class": "HLODLayer",
    "factory_hint": "HLODLayerFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

HlodLayerAction = build_action_class('HlodLayerAction', TYPE_SPEC)
