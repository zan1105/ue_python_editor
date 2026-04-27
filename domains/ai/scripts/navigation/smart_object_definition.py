from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "AI",
    "family": "Navigation",
    "type": "SmartObjectDefinition",
    "domain_slug": "ai",
    "family_slug": "navigation",
    "type_slug": "smart_object_definition",
    "asset_class": "SmartObjectDefinition",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SmartObjectDefinitionAction = build_action_class('SmartObjectDefinitionAction', TYPE_SPEC)
