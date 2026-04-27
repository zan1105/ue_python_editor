from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Navigation",
    "type": "NavigationQueryFilter",
    "domain_slug": "ai",
    "family_slug": "navigation",
    "type_slug": "navigation_query_filter",
    "asset_class": "NavigationQueryFilter",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

NavigationQueryFilterAction = build_action_class('NavigationQueryFilterAction', TYPE_SPEC)
