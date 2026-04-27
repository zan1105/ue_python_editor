from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "State",
    "type": "StateTree",
    "domain_slug": "ai",
    "family_slug": "state",
    "type_slug": "state_tree",
    "asset_class": "StateTree",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

StateTreeAction = build_action_class('StateTreeAction', TYPE_SPEC)
