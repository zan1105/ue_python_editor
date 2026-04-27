from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Asset",
    "type": "ChaosCacheCollection",
    "domain_slug": "physics",
    "family_slug": "asset",
    "type_slug": "chaos_cache_collection",
    "asset_class": "ChaosCacheCollection",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

ChaosCacheCollectionAction = build_action_class('ChaosCacheCollectionAction', TYPE_SPEC)
