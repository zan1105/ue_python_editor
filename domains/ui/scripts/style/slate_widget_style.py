from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Style",
    "type": "SlateWidgetStyle",
    "domain_slug": "ui",
    "family_slug": "style",
    "type_slug": "slate_widget_style",
    "asset_class": "SlateWidgetStyleAsset",
    "factory_hint": "SlateWidgetStyleAssetFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SlateWidgetStyleAction = build_action_class('SlateWidgetStyleAction', TYPE_SPEC)
