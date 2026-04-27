from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Widget",
    "type": "WidgetBlueprint",
    "domain_slug": "ui",
    "family_slug": "widget",
    "type_slug": "widget_blueprint",
    "asset_class": "WidgetBlueprint",
    "factory_hint": "WidgetBlueprintFactory",
    "parent_class": "UserWidget",
    "create_strategy": "special_widget_blueprint",
    "notes": []
}

WidgetBlueprintAction = build_action_class('WidgetBlueprintAction', TYPE_SPEC)
