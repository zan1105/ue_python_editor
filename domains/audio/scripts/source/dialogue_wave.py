from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Source",
    "type": "DialogueWave",
    "domain_slug": "audio",
    "family_slug": "source",
    "type_slug": "dialogue_wave",
    "asset_class": "DialogueWave",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

DialogueWaveAction = build_action_class('DialogueWaveAction', TYPE_SPEC)
