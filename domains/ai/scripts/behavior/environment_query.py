from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Behavior",
    "type": "EnvironmentQuery",
    "domain_slug": "ai",
    "family_slug": "behavior",
    "type_slug": "environment_query",
    "asset_class": "EnvironmentQuery",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

EnvironmentQueryAction = build_action_class('EnvironmentQueryAction', TYPE_SPEC)
