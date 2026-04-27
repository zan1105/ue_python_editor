from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Mesh",
    "family": "Skeletal",
    "type": "Skeleton",
    "domain_slug": "mesh",
    "family_slug": "skeletal",
    "type_slug": "skeleton",
    "asset_class": "Skeleton",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

SkeletonAction = build_action_class('SkeletonAction', TYPE_SPEC)
