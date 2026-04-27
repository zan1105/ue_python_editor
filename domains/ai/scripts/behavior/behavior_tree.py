from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Behavior",
    "type": "BehaviorTree",
    "domain_slug": "ai",
    "family_slug": "behavior",
    "type_slug": "behavior_tree",
    "asset_class": "BehaviorTree",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

BehaviorTreeAction = build_action_class('BehaviorTreeAction', TYPE_SPEC)
