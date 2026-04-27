from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Camera",
    "type": "CameraShakeBase",
    "domain_slug": "sequence",
    "family_slug": "camera",
    "type_slug": "camera_shake_base",
    "asset_class": "CameraShakeBase",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CameraShakeBaseAction = build_action_class('CameraShakeBaseAction', TYPE_SPEC)
