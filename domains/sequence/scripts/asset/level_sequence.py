from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Asset",
    "type": "LevelSequence",
    "domain_slug": "sequence",
    "family_slug": "asset",
    "type_slug": "level_sequence",
    "asset_class": "LevelSequence",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

LevelSequenceAction = build_action_class('LevelSequenceAction', TYPE_SPEC)
