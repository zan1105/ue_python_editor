from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Texture",
    "type": "Texture2D",
    "domain_slug": "material",
    "family_slug": "texture",
    "type_slug": "texture_2_d",
    "asset_class": "Texture2D",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

Texture2DAction = build_action_class('Texture2DAction', TYPE_SPEC)
