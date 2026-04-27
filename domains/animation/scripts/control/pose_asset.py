from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Control",
    "type": "PoseAsset",
    "domain_slug": "animation",
    "family_slug": "control",
    "type_slug": "pose_asset",
    "asset_class": "PoseAsset",
    "factory_hint": "PoseAssetFactory",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

PoseAssetAction = build_action_class('PoseAssetAction', TYPE_SPEC)
