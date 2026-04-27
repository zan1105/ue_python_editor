from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Asset",
    "type": "TemplateSequence",
    "domain_slug": "sequence",
    "family_slug": "asset",
    "type_slug": "template_sequence",
    "asset_class": "TemplateSequence",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

TemplateSequenceAction = build_action_class('TemplateSequenceAction', TYPE_SPEC)
