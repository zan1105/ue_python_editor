from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Environment",
    "type": "WaterWavesAsset",
    "domain_slug": "world",
    "family_slug": "environment",
    "type_slug": "water_waves_asset",
    "asset_class": "WaterWavesAsset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

WaterWavesAssetAction = build_action_class('WaterWavesAssetAction', TYPE_SPEC)
