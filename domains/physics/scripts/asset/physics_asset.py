from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Asset",
    "type": "PhysicsAsset",
    "domain_slug": "physics",
    "family_slug": "asset",
    "type_slug": "physics_asset",
    "asset_class": "PhysicsAsset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

PhysicsAssetAction = build_action_class('PhysicsAssetAction', TYPE_SPEC)
