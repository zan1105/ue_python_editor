from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Graph",
    "type": "MetaSoundPreset",
    "domain_slug": "audio",
    "family_slug": "graph",
    "type_slug": "meta_sound_preset",
    "asset_class": "MetaSoundPreset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

MetaSoundPresetAction = build_action_class('MetaSoundPresetAction', TYPE_SPEC)
