from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Control",
    "type": "AnimationBlueprint",
    "domain_slug": "animation",
    "family_slug": "control",
    "type_slug": "animation_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "AnimInstance",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

AnimationBlueprintAction = build_action_class('AnimationBlueprintAction', TYPE_SPEC)
