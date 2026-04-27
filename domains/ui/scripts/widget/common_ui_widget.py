from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Widget",
    "type": "CommonUIWidget",
    "domain_slug": "ui",
    "family_slug": "widget",
    "type_slug": "common_ui_widget",
    "asset_class": "WidgetBlueprint",
    "factory_hint": "WidgetBlueprintFactory",
    "parent_class": "CommonActivatableWidget",
    "create_strategy": "special_widget_blueprint",
    "notes": []
}

CommonUiWidgetAction = build_action_class('CommonUiWidgetAction', TYPE_SPEC)
