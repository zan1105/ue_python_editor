from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "World",
    "family": "Environment",
    "type": "PCGGraph",
    "domain_slug": "world",
    "family_slug": "environment",
    "type_slug": "pcg_graph",
    "asset_class": "PCGGraph",
    "factory_hint": "PCGGraphFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

PcgGraphAction = build_action_class('PcgGraphAction', TYPE_SPEC)
