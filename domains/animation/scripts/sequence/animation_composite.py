from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Sequence",
    "type": "AnimationComposite",
    "domain_slug": "animation",
    "family_slug": "sequence",
    "type_slug": "animation_composite",
    "asset_class": "AnimComposite",
    "factory_hint": "AnimCompositeFactory",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AnimationCompositeAction = build_action_class('AnimationCompositeAction', TYPE_SPEC)
