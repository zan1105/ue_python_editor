from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Asset",
    "type": "ActorSequence",
    "domain_slug": "sequence",
    "family_slug": "asset",
    "type_slug": "actor_sequence",
    "asset_class": "ActorSequence",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

ActorSequenceAction = build_action_class('ActorSequenceAction', TYPE_SPEC)
