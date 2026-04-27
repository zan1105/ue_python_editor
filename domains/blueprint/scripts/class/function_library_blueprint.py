from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "FunctionLibraryBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "function_library_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "BlueprintFunctionLibrary",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

FunctionLibraryBlueprintAction = build_action_class('FunctionLibraryBlueprintAction', TYPE_SPEC)
