from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Style",
    "type": "SlateBrush",
    "domain_slug": "ui",
    "family_slug": "style",
    "type_slug": "slate_brush",
    "asset_class": "SlateBrushAsset",
    "factory_hint": "SlateBrushAssetFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SlateBrushAction = build_action_class('SlateBrushAction', TYPE_SPEC)
