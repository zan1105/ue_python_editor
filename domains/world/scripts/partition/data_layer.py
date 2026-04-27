from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Partition",
    "type": "DataLayer",
    "domain_slug": "world",
    "family_slug": "partition",
    "type_slug": "data_layer",
    "asset_class": "DataLayerAsset",
    "factory_hint": "DataLayerFactory",
    "parent_class": "",
    "create_strategy": "special_data_layer",
    "notes": [
        "Supports asset mode and instance mode."
    ]
}

DataLayerAction = build_action_class('DataLayerAction', TYPE_SPEC)
