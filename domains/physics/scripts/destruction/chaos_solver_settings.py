from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Destruction",
    "type": "ChaosSolverSettings",
    "domain_slug": "physics",
    "family_slug": "destruction",
    "type_slug": "chaos_solver_settings",
    "asset_class": "ChaosSolverSettings",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

ChaosSolverSettingsAction = build_action_class('ChaosSolverSettingsAction', TYPE_SPEC)
