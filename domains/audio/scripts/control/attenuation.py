from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "Attenuation",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "attenuation",
    "asset_class": "Attenuation",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

AttenuationAction = build_action_class('AttenuationAction', TYPE_SPEC)
