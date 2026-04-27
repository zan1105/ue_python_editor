from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Camera",
    "type": "CameraRig",
    "domain_slug": "sequence",
    "family_slug": "camera",
    "type_slug": "camera_rig",
    "asset_class": "CameraRig",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CameraRigAction = build_action_class('CameraRigAction', TYPE_SPEC)
