from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "AudioModulationParameter",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "audio_modulation_parameter",
    "asset_class": "AudioModulationParameter",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

AudioModulationParameterAction = build_action_class('AudioModulationParameterAction', TYPE_SPEC)
