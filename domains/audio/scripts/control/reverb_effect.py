from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "ReverbEffect",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "reverb_effect",
    "asset_class": "ReverbEffect",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

ReverbEffectAction = build_action_class('ReverbEffectAction', TYPE_SPEC)
