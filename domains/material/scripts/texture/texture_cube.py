from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Texture",
    "type": "TextureCube",
    "domain_slug": "material",
    "family_slug": "texture",
    "type_slug": "texture_cube",
    "asset_class": "TextureCube",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

TextureCubeAction = build_action_class('TextureCubeAction', TYPE_SPEC)
