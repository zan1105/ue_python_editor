from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Texture",
    "type": "VirtualTexture",
    "domain_slug": "material",
    "family_slug": "texture",
    "type_slug": "virtual_texture",
    "asset_class": "VirtualTexture",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

VirtualTextureAction = build_action_class('VirtualTextureAction', TYPE_SPEC)
