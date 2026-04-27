from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Control",
    "type": "Submix",
    "domain_slug": "audio",
    "family_slug": "control",
    "type_slug": "submix",
    "asset_class": "Submix",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SubmixAction = build_action_class('SubmixAction', TYPE_SPEC)
