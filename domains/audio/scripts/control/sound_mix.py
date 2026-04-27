from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "SoundMix",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "sound_mix",
    "asset_class": "SoundMix",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SoundMixAction = build_action_class('SoundMixAction', TYPE_SPEC)
