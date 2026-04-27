from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "AudioControlBus",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "audio_control_bus",
    "asset_class": "AudioControlBus",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

AudioControlBusAction = build_action_class('AudioControlBusAction', TYPE_SPEC)
