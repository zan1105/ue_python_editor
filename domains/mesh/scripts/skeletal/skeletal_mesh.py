from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Mesh",
    "family": "Skeletal",
    "type": "SkeletalMesh",
    "domain_slug": "mesh",
    "family_slug": "skeletal",
    "type_slug": "skeletal_mesh",
    "asset_class": "SkeletalMesh",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": [
        "Preferred flow is import or edit existing asset."
    ]
}

SkeletalMeshAction = build_action_class('SkeletalMeshAction', TYPE_SPEC)
