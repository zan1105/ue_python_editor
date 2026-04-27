from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Navigation",
    "type": "NavArea",
    "domain_slug": "ai",
    "family_slug": "navigation",
    "type_slug": "nav_area",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "NavArea",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

NavAreaAction = build_action_class('NavAreaAction', TYPE_SPEC)
