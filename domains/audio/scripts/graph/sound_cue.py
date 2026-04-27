from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Graph",
    "type": "SoundCue",
    "domain_slug": "audio",
    "family_slug": "graph",
    "type_slug": "sound_cue",
    "asset_class": "SoundCue",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SoundCueAction = build_action_class('SoundCueAction', TYPE_SPEC)
