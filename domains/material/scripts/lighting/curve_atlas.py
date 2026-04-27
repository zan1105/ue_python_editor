from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Lighting",
    "type": "CurveAtlas",
    "domain_slug": "material",
    "family_slug": "lighting",
    "type_slug": "curve_atlas",
    "asset_class": "CurveAtlas",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CurveAtlasAction = build_action_class('CurveAtlasAction', TYPE_SPEC)
