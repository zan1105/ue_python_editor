from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "State",
    "type": "StateTreeSchema",
    "domain_slug": "ai",
    "family_slug": "state",
    "type_slug": "state_tree_schema",
    "asset_class": "StateTreeSchema",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

StateTreeSchemaAction = build_action_class('StateTreeSchemaAction', TYPE_SPEC)
