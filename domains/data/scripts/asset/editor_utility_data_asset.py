from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Asset",
    "type": "EditorUtilityDataAsset",
    "domain_slug": "data",
    "family_slug": "asset",
    "type_slug": "editor_utility_data_asset",
    "asset_class": "EditorUtilityDataAsset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

EditorUtilityDataAssetAction = build_action_class('EditorUtilityDataAssetAction', TYPE_SPEC)
