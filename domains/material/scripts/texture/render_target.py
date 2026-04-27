from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Texture",
    "type": "RenderTarget",
    "domain_slug": "material",
    "family_slug": "texture",
    "type_slug": "render_target",
    "asset_class": "TextureRenderTarget2D",
    "factory_hint": "TextureRenderTargetFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

RenderTargetAction = build_action_class('RenderTargetAction', TYPE_SPEC)
