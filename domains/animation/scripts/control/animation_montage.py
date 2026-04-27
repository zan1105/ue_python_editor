from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Control",
    "type": "AnimationMontage",
    "domain_slug": "animation",
    "family_slug": "control",
    "type_slug": "animation_montage",
    "asset_class": "AnimMontage",
    "factory_hint": "AnimMontageFactory",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AnimationMontageAction = build_action_class('AnimationMontageAction', TYPE_SPEC)
