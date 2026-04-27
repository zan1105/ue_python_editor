from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Mesh",
    "family": "StaticMesh",
    "type": "StaticMesh",
    "domain_slug": "mesh",
    "family_slug": "static_mesh",
    "type_slug": "static_mesh",
    "asset_class": "StaticMesh",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": [
        "Preferred flow is import or edit existing asset."
    ]
}

StaticMeshAction = build_action_class('StaticMeshAction', TYPE_SPEC)
