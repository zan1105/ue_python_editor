from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Asset",
    "type": "PrimaryDataAsset",
    "domain_slug": "data",
    "family_slug": "asset",
    "type_slug": "primary_data_asset",
    "asset_class": "PrimaryDataAsset",
    "factory_hint": "DataAssetFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

PrimaryDataAssetAction = build_action_class('PrimaryDataAssetAction', TYPE_SPEC)
