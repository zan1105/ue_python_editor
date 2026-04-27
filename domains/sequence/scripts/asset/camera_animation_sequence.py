from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Asset",
    "type": "CameraAnimationSequence",
    "domain_slug": "sequence",
    "family_slug": "asset",
    "type_slug": "camera_animation_sequence",
    "asset_class": "CameraAnimationSequence",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CameraAnimationSequenceAction = build_action_class('CameraAnimationSequenceAction', TYPE_SPEC)
