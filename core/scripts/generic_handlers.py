from __future__ import annotations

from typing import Any, Dict, Type

from .runtime import BaseAction, ActionOutcome
from . import ue_ops


class GenericAssetAction(BaseAction):
    TYPE_SPEC: Dict[str, Any] = {}

    def validate(self) -> None:
        if 'asset_path' not in self.target:
            raise RuntimeError('target.asset_path is required')

    def run(self) -> ActionOutcome:
        spec = dict(self.TYPE_SPEC)
        spec.update(self.strategy or {})
        target = dict(self.target)
        target.setdefault('class_hint', spec.get('asset_class', ''))
        params = self.params or {}
        create_strategy = spec.get('create_strategy', 'template_or_existing')
        asset = None
        changed = False

        pre_delete_assets = params.get('delete_assets_before_create', [])
        if pre_delete_assets:
            ue_ops.delete_assets(pre_delete_assets)
            changed = True

        ensure_updates = params.get('ensure_assets', [])
        if ensure_updates:
            ensured_assets = ue_ops.ensure_assets(ensure_updates)
            changed = True
        else:
            ensured_assets = []

        if create_strategy == 'special_world_map':
            asset, _ = ue_ops.create_world_map(target)
            changed = True
        elif create_strategy == 'special_asset_refactor':
            asset = None
        elif create_strategy == 'special_blueprint_class':
            asset, _ = ue_ops.create_blueprint_asset(target, spec)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.patch_blueprint_components(asset, params.get('components', []))
            ue_ops.compile_blueprint(asset)
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_blueprint_interface':
            asset, _ = ue_ops.load_or_prepare_asset(target, {**spec, 'factory_hint': spec.get('factory_hint', 'BlueprintInterfaceFactory')}, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_enum':
            asset, _ = ue_ops.load_or_prepare_asset(target, {**spec, 'factory_hint': spec.get('factory_hint', 'EnumFactory')}, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_struct':
            asset, _ = ue_ops.load_or_prepare_asset(target, {**spec, 'factory_hint': spec.get('factory_hint', 'StructureFactory')}, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_widget_blueprint':
            asset, _ = ue_ops.create_widget_blueprint(target, spec)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.patch_widget_renames(asset, params.get('widget_renames', []))
            ue_ops.patch_widget_tree(asset, params)
            ue_ops.compile_blueprint(asset)
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_data_layer':
            asset = ue_ops.create_or_update_data_layer(target, spec, params)
            changed = True
        elif create_strategy == 'special_data_table':
            asset = ue_ops.create_or_update_data_table(target, spec, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_string_table':
            asset = ue_ops.create_or_update_string_table(target, spec, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        elif create_strategy == 'special_input_mapping_context':
            asset, b_mapping_context_changed = ue_ops.create_or_update_input_mapping_context(
                target,
                spec,
                params,
            )
            input_mapping_property_updates = params.get('set_editor_properties', {})
            if b_mapping_context_changed or input_mapping_property_updates:
                ue_ops.set_editor_properties(asset, input_mapping_property_updates)
                ue_ops.save_asset(asset)
                changed = True
        elif create_strategy == 'special_external_file':
            output_file = params.get('output_file') or target.get('asset_path', '')
            body = params.get('body', '# generated python script\n')
            if not output_file:
                raise RuntimeError('special_external_file requires target.asset_path or params.output_file')
            from pathlib import Path
            p = Path(output_file)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding='utf-8')
            if bool(params.get('execute_inline', False)):
                exec_globals = {
                    '__name__': '__main__',
                    '__file__': str(p),
                }
                exec(compile(body, str(p), 'exec'), exec_globals, exec_globals)
            changed = True
        elif create_strategy == 'import_or_existing':
            src = (self.operation.get('source') or {}).get('import_file', '') or params.get('import_file', '')
            if src:
                asset = ue_ops.run_import(target['asset_path'], src)
            else:
                asset, _ = ue_ops.load_or_prepare_asset(target, spec, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True
        else:
            asset, _ = ue_ops.load_or_prepare_asset(target, spec, params)
            ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))
            ue_ops.save_asset(asset)
            changed = True

        animation_authoring = params.get('animation_authoring', [])
        if asset is not None and animation_authoring:
            animation_reports = ue_ops.apply_animation_authoring(
                asset,
                animation_authoring,
                str(target.get('asset_path', '')),
            )
            ue_ops.save_asset(asset)
            changed = True
        else:
            animation_reports = []

        batch_updates = params.get('batch_set_editor_properties', [])
        if batch_updates:
            batch_assets = ue_ops.batch_set_editor_properties(batch_updates)
            changed = True
        else:
            batch_assets = []

        pose_refresh_updates = params.get('batch_refresh_pose_assets', [])
        if pose_refresh_updates:
            refreshed_pose_assets = ue_ops.batch_refresh_pose_assets(pose_refresh_updates)
            changed = True
        else:
            refreshed_pose_assets = []

        tag_map_updates = params.get('patch_tag_asset_maps', [])
        if tag_map_updates:
            tag_map_assets = ue_ops.patch_tag_asset_maps(tag_map_updates)
            changed = True
        else:
            tag_map_assets = []

        world_settings_updates = params.get('patch_world_settings', [])
        if world_settings_updates:
            world_settings_maps = ue_ops.patch_world_settings(world_settings_updates)
            changed = True
        else:
            world_settings_maps = []

        referencer_scans = params.get('scan_asset_referencers', [])
        if referencer_scans:
            referencer_reports = ue_ops.scan_asset_referencers(referencer_scans)
        else:
            referencer_reports = []

        delete_assets = params.get('delete_assets', [])
        if delete_assets:
            deleted_assets = ue_ops.delete_assets(delete_assets)
            changed = True
        else:
            deleted_assets = []

        out = ActionOutcome.ok(self.action_id)
        out.changed = changed
        if asset is not None and isinstance(target.get('asset_path'), str):
            out.data['asset_path'] = target['asset_path']
        if batch_assets:
            out.data['batch_assets'] = batch_assets
        if refreshed_pose_assets:
            out.data['refreshed_pose_assets'] = refreshed_pose_assets
        if animation_reports:
            out.data['animation_reports'] = animation_reports
        if ensured_assets:
            out.data['ensured_assets'] = ensured_assets
        if tag_map_assets:
            out.data['tag_map_assets'] = tag_map_assets
        if world_settings_maps:
            out.data['world_settings_maps'] = world_settings_maps
        if referencer_reports:
            out.data['referencer_reports'] = referencer_reports
        if deleted_assets:
            out.data['deleted_assets'] = deleted_assets
        return out


def build_action_class(class_name: str, type_spec: Dict[str, Any]) -> Type[GenericAssetAction]:
    return type(class_name, (GenericAssetAction,), {'TYPE_SPEC': type_spec})
