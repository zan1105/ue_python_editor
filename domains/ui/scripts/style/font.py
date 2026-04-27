from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "UI",
    "family": "Style",
    "type": "Font",
    "domain_slug": "ui",
    "family_slug": "style",
    "type_slug": "font",
    "asset_class": "Font",
    "factory_hint": "FontFileImportFactory",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

FontAction = build_action_class('FontAction', TYPE_SPEC)
