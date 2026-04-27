from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "SoundClass",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "sound_class",
    "asset_class": "SoundClass",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SoundClassAction = build_action_class('SoundClassAction', TYPE_SPEC)
