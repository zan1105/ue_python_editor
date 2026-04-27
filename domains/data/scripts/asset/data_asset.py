from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Asset",
    "type": "DataAsset",
    "domain_slug": "data",
    "family_slug": "asset",
    "type_slug": "data_asset",
    "asset_class": "DataAsset",
    "factory_hint": "DataAssetFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

DataAssetAction = build_action_class('DataAssetAction', TYPE_SPEC)
