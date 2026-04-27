from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Landscape",
    "type": "LandscapeLayerInfo",
    "domain_slug": "world",
    "family_slug": "landscape",
    "type_slug": "landscape_layer_info",
    "asset_class": "LandscapeLayerInfo",
    "factory_hint": "LandscapeLayerInfoObjectFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

LandscapeLayerInfoAction = build_action_class('LandscapeLayerInfoAction', TYPE_SPEC)
