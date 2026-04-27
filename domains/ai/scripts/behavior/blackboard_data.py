from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Behavior",
    "type": "BlackboardData",
    "domain_slug": "ai",
    "family_slug": "behavior",
    "type_slug": "blackboard_data",
    "asset_class": "BlackboardData",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

BlackboardDataAction = build_action_class('BlackboardDataAction', TYPE_SPEC)
