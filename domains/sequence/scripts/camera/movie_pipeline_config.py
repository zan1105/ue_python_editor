from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Sequence",
    "family": "Camera",
    "type": "MoviePipelineConfig",
    "domain_slug": "sequence",
    "family_slug": "camera",
    "type_slug": "movie_pipeline_config",
    "asset_class": "MoviePipelineConfig",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

MoviePipelineConfigAction = build_action_class('MoviePipelineConfigAction', TYPE_SPEC)
