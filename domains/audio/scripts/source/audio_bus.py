from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Source",
    "type": "AudioBus",
    "domain_slug": "audio",
    "family_slug": "source",
    "type_slug": "audio_bus",
    "asset_class": "AudioBus",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

AudioBusAction = build_action_class('AudioBusAction', TYPE_SPEC)
