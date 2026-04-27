from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Cloth",
    "type": "ClothAsset",
    "domain_slug": "physics",
    "family_slug": "cloth",
    "type_slug": "cloth_asset",
    "asset_class": "ClothAsset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

ClothAssetAction = build_action_class('ClothAssetAction', TYPE_SPEC)
