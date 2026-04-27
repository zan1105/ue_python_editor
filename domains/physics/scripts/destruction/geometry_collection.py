from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Destruction",
    "type": "GeometryCollection",
    "domain_slug": "physics",
    "family_slug": "destruction",
    "type_slug": "geometry_collection",
    "asset_class": "GeometryCollection",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

GeometryCollectionAction = build_action_class('GeometryCollectionAction', TYPE_SPEC)
