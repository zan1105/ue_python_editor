from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Camera",
    "type": "MovieRenderGraphConfig",
    "domain_slug": "sequence",
    "family_slug": "camera",
    "type_slug": "movie_render_graph_config",
    "asset_class": "MovieRenderGraphConfig",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

MovieRenderGraphConfigAction = build_action_class('MovieRenderGraphConfigAction', TYPE_SPEC)
