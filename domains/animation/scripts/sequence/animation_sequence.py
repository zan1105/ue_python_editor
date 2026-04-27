from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Sequence",
    "type": "AnimationSequence",
    "domain_slug": "animation",
    "family_slug": "sequence",
    "type_slug": "animation_sequence",
    "asset_class": "AnimSequence",
    "factory_hint": "AnimSequenceFactory",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

AnimationSequenceAction = build_action_class('AnimationSequenceAction', TYPE_SPEC)
