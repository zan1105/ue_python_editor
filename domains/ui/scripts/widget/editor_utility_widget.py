from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Widget",
    "type": "EditorUtilityWidget",
    "domain_slug": "ui",
    "family_slug": "widget",
    "type_slug": "editor_utility_widget",
    "asset_class": "WidgetBlueprint",
    "factory_hint": "EditorUtilityWidgetBlueprintFactory",
    "parent_class": "EditorUtilityWidget",
    "create_strategy": "special_widget_blueprint",
    "notes": []
}

EditorUtilityWidgetAction = build_action_class('EditorUtilityWidgetAction', TYPE_SPEC)
