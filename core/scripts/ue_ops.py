from __future__ import annotations

from typing import Any, Dict, Tuple
from pathlib import Path
import json
import os
import re

try:
    import unreal  # type: ignore
except Exception:
    unreal = None


PROJECT_ROOT = Path(os.environ.get('UE_PYTHON_EDITOR_PROJECT_ROOT', Path(__file__).resolve().parents[4])).resolve()
UNREAL_SYMBOL_ALIASES = {
    'AnimationSequence': ['AnimSequence'],
    'AnimationComposite': ['AnimComposite'],
    'AnimationMontage': ['AnimMontage'],
    'AnimationStreamable': ['AnimStreamable'],
    'AimOffset': ['AimOffsetBlendSpace'],
    'AimOffset1D': ['AimOffsetBlendSpace1D'],
    'IKRig': ['IKRigDefinition'],
    'IKRigFactory': ['IKRigDefinitionFactory'],
    'IKRetargeterFactory': ['IKRetargetFactory'],
    'InputActionFactory': ['InputAction_Factory'],
    'InputMappingContextFactory': ['InputMappingContext_Factory'],
}


def require_unreal():
    if unreal is None:
        raise RuntimeError("This module must run inside Unreal's Python environment.")
    return unreal


def split_asset_path(asset_path: str) -> Tuple[str, str]:
    asset_path = asset_path.rstrip('/')
    if '/' not in asset_path:
        raise ValueError(f'Invalid asset path: {asset_path}')
    return asset_path.rsplit('/', 1)


def _normalize_name(name: str) -> str:
    return ''.join(ch for ch in name.lower() if ch.isalnum())


def merge_nested_dicts(base: Dict[str, Any] | None, overrides: Dict[str, Any] | None) -> Dict[str, Any]:
    merged = dict(base or {})
    for key, value in (overrides or {}).items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = merge_nested_dicts(merged[key], value)
        else:
            merged[key] = value
    return merged


def _symbol_candidates(symbol_name: str) -> list[str]:
    normalized = _normalize_name(symbol_name)
    candidates = [symbol_name]
    for key, aliases in UNREAL_SYMBOL_ALIASES.items():
        if _normalize_name(key) == normalized:
            candidates.extend(str(alias) for alias in aliases)
            break
    deduped = []
    seen = set()
    for candidate in candidates:
        clean_candidate = str(candidate).strip()
        if not clean_candidate or clean_candidate in seen:
            continue
        seen.add(clean_candidate)
        deduped.append(clean_candidate)
    return deduped


def _resolve_unreal_symbol(symbol_name: str, kind: str = 'symbol'):
    ue = require_unreal()
    candidates = _symbol_candidates(symbol_name)
    for candidate in candidates:
        value = getattr(ue, candidate, None)
        if value is not None:
            return value
    raise RuntimeError(f'Unreal {kind} not found: {symbol_name}; tried {candidates}')


def _resolve_enum_member(enum_ref: Any, member_name: str) -> Any:
    if isinstance(member_name, int):
        return int(member_name)
    if isinstance(member_name, str):
        member_name = member_name.strip()
        if not member_name:
            raise RuntimeError('enum value requires a non-empty name')
        if member_name.isdigit():
            return int(member_name)

    normalized = _normalize_name(str(member_name))
    for attr in dir(enum_ref):
        if attr.startswith('_'):
            continue
        value = getattr(enum_ref, attr)
        if _normalize_name(attr) == normalized:
            if isinstance(value, int):
                return int(value)
            return value

    available = ', '.join(str(attr) for attr in dir(enum_ref) if not attr.startswith('_'))
    raise RuntimeError(f"Enum value '{member_name}' not found on {enum_ref}; available: {available}")


def resolve_class(class_name: str):
    if not isinstance(class_name, str):
        return class_name
    return _resolve_unreal_symbol(class_name, 'class')


def get_asset_tools():
    ue = require_unreal()
    return ue.AssetToolsHelpers.get_asset_tools()


def get_asset_subsystem():
    ue = require_unreal()
    return ue.get_editor_subsystem(ue.EditorAssetSubsystem)


def asset_exists(asset_path: str) -> bool:
    ue = require_unreal()
    return bool(ue.EditorAssetLibrary.does_asset_exist(asset_path))


def load_asset(asset_path: str):
    ue = require_unreal()
    for loader_name in ('load_asset',):
        loader = getattr(ue, loader_name, None)
        if callable(loader):
            try:
                obj = loader(asset_path)
                if obj is not None:
                    return obj
            except Exception:
                pass

    try:
        obj = ue.EditorAssetLibrary.load_asset(asset_path)
        if obj is not None:
            return obj
    except Exception:
        pass

    try:
        obj = ue.load_object(None, asset_path)
        if obj is not None:
            return obj
    except Exception:
        pass

    try:
        asset = get_asset_subsystem().load_asset(asset_path)
        if asset is not None:
            return asset
    except Exception:
        pass

    return None


def save_asset(asset):
    return get_asset_subsystem().save_loaded_asset(asset, False)


def make_dir(package_path: str):
    ue = require_unreal()
    if not ue.EditorAssetLibrary.does_directory_exist(package_path):
        ue.EditorAssetLibrary.make_directory(package_path)


def duplicate_asset(src_path: str, dst_path: str):
    ue = require_unreal()
    return ue.EditorAssetLibrary.duplicate_asset(src_path, dst_path)


def create_asset(
    asset_path: str,
    asset_class_name: str,
    factory_hint: str = '',
    parent_class: str = '',
    factory_properties: Dict[str, Any] | None = None,
):
    package_path, asset_name = split_asset_path(asset_path)
    make_dir(package_path)
    asset_class = _resolve_unreal_symbol(asset_class_name, 'asset class')
    factory = None
    if factory_hint:
        factory_cls = _resolve_unreal_symbol(factory_hint, 'factory class')
        factory = factory_cls()
        if parent_class:
            try:
                factory.set_editor_property('parent_class', resolve_class(parent_class))
            except Exception:
                pass
        if factory_properties:
            set_editor_properties(factory, factory_properties)
    if factory is None:
        try:
            created = get_asset_tools().create_asset(
                asset_name=asset_name,
                package_path=package_path,
                asset_class=asset_class,
                factory=None,
            )
            if created:
                return created
        except Exception:
            pass
        raise RuntimeError(f'Factory not available for asset_class={asset_class_name}, factory_hint={factory_hint}')
    created = get_asset_tools().create_asset(
        asset_name=asset_name,
        package_path=package_path,
        asset_class=asset_class,
        factory=factory,
    )
    if created:
        return created
    loaded = load_asset(asset_path)
    if loaded is not None:
        return loaded
    raise RuntimeError(
        f'AssetTools.create_asset returned no asset for {asset_path} '
        f'(asset_class={asset_class_name}, factory_hint={factory_hint})'
    )


def load_or_prepare_asset(target: Dict[str, Any], strategy: Dict[str, Any], params: Dict[str, Any] | None = None):
    asset_path = target['asset_path']
    if asset_exists(asset_path):
        return load_asset(asset_path), 'loaded'
    if not target.get('create_if_missing', True):
        raise RuntimeError(f'Asset missing and create_if_missing=false: {asset_path}')
    create_strategy = strategy.get('create_strategy', 'template_or_existing')
    template_asset_path = (strategy.get('template_asset_path') or '').strip()
    factory_properties = dict(strategy.get('factory_properties') or {})
    if params:
        extra_factory_properties = params.get('factory_properties', {})
        if extra_factory_properties:
            if not isinstance(extra_factory_properties, dict):
                raise RuntimeError('params.factory_properties must be an object')
            factory_properties.update(extra_factory_properties)
    if create_strategy in ('factory_or_template', 'special_input_mapping_context'):
        try:
            return create_asset(
                asset_path,
                target.get('class_hint') or strategy.get('asset_class', ''),
                strategy.get('factory_hint', ''),
                strategy.get('parent_class', ''),
                factory_properties=factory_properties,
            ), 'created'
        except Exception:
            if template_asset_path:
                if duplicate_asset(template_asset_path, asset_path):
                    return load_asset(asset_path), 'duplicated'
            raise
    if create_strategy in ('template_or_existing', 'import_or_existing'):
        if template_asset_path and duplicate_asset(template_asset_path, asset_path):
            return load_asset(asset_path), 'duplicated'
        if str(strategy.get('factory_hint', '')).strip():
            return create_asset(
                asset_path,
                target.get('class_hint') or strategy.get('asset_class', ''),
                strategy.get('factory_hint', ''),
                strategy.get('parent_class', ''),
                factory_properties=factory_properties,
            ), 'created'
        raise RuntimeError(f'{create_strategy} requires an existing asset or template_asset_path: {asset_path}')
    raise RuntimeError(f'Unhandled generic create strategy: {create_strategy}')


def set_editor_properties(obj: Any, properties: Dict[str, Any]):
    if not properties:
        return
    for key, value in properties.items():
        resolved_value = resolve_property_value(value)
        if key == 'text' and hasattr(obj, 'set_text'):
            obj.set_text(str(resolved_value))
        else:
            obj.set_editor_property(key, resolved_value)


def resolve_property_value(value: Any):
    ue = require_unreal()
    if isinstance(value, list):
        return [resolve_property_value(item) for item in value]
    if isinstance(value, dict):
        type_name = str(value.get('__type', '')).strip().lower()
        if type_name in ('asset', 'soft_object'):
            asset_path = str(value.get('asset_path', '')).strip()
            if not asset_path:
                raise RuntimeError('asset value requires non-empty asset_path')
            asset = load_asset(asset_path)
            if asset is None:
                raise RuntimeError(f'Failed to load asset for property value: {asset_path}')
            return asset
        if type_name in ('asset_property', 'asset_editor_property', 'object_property'):
            asset_path = str(value.get('asset_path', '')).strip()
            property_name = str(value.get('property') or value.get('property_name') or '').strip()
            if not asset_path:
                raise RuntimeError('asset_property value requires non-empty asset_path')
            if not property_name:
                raise RuntimeError('asset_property value requires non-empty property')
            asset = load_asset(asset_path)
            if asset is None:
                raise RuntimeError(f'Failed to load asset for asset_property value: {asset_path}')

            if hasattr(asset, 'get_editor_property'):
                try:
                    return asset.get_editor_property(property_name)
                except Exception:
                    pass

            if hasattr(asset, property_name):
                return getattr(asset, property_name)

            raise RuntimeError(
                f"Asset property '{property_name}' not found on asset: {asset_path}"
            )
        if type_name in ('class', 'soft_class', 'subclass'):
            class_path = str(
                value.get('class_path')
                or value.get('asset_path')
                or value.get('path')
                or ''
            ).strip()
            if not class_path:
                raise RuntimeError('class value requires non-empty class_path')

            cls = None
            try:
                cls = ue.load_class(None, class_path)
            except Exception:
                cls = None

            if cls is None and not class_path.startswith('/Script/'):
                class_candidates = []
                if class_path.endswith('_C'):
                    class_candidates.append(class_path)
                else:
                    class_candidates.append(f'{class_path}_C')

                expanded_candidates = []
                for candidate in class_candidates:
                    expanded_candidates.append(candidate)
                    if '/' in candidate:
                        tail = candidate.rsplit('/', 1)[1]
                        if '.' not in tail:
                            asset_name = tail[:-2] if tail.endswith('_C') else tail
                            asset_path = candidate.rsplit('/', 1)[0] + '/' + asset_name
                            expanded_candidates.append(f'{asset_path}.{asset_name}_C')

                seen = set()
                for candidate in expanded_candidates:
                    if candidate in seen:
                        continue
                    seen.add(candidate)
                    try:
                        cls = ue.load_class(None, candidate)
                    except Exception:
                        cls = None
                    if cls is not None:
                        break

            if cls is None:
                if type_name == 'soft_class':
                    try:
                        return ue.SoftClassPath(class_path)
                    except Exception:
                        try:
                            return ue.SoftObjectPath(class_path)
                        except Exception:
                            pass
                raise RuntimeError(f'Failed to load class for property value: {class_path}')
            return cls
        if type_name in ('struct', 'script_struct'):
            struct_name = str(value.get('struct') or value.get('struct_name') or '').strip()
            if not struct_name:
                raise RuntimeError('struct value requires non-empty struct')

            struct_cls = getattr(ue, struct_name, None)
            if struct_cls is None:
                raise RuntimeError(f'Unreal struct not found: {struct_name}')

            struct_value = struct_cls()
            import_text = value.get('import_text') or value.get('text') or ''
            if import_text:
                struct_value.import_text(str(import_text))
            else:
                props = value.get('properties', {})
                if props:
                    set_editor_properties(struct_value, props)
            return struct_value
        if type_name in ('tag', 'gameplay_tag'):
            tag_name = str(value.get('tag', '')).strip()
            if not tag_name:
                raise RuntimeError('tag value requires non-empty tag')
            tag = ue.GameplayTag()
            tag.import_text(tag_name)
            if not ue.GameplayTagLibrary.is_gameplay_tag_valid(tag):
                raise RuntimeError(f'Gameplay tag is not valid: {tag_name}')
            return tag
        if type_name in ('tag_container', 'gameplay_tag_container'):
            tags = value.get('tags', [])
            if not isinstance(tags, list):
                raise RuntimeError('gameplay_tag_container requires tags as a list')
            tag_names = []
            for item in tags:
                if isinstance(item, dict):
                    resolved = resolve_property_value(item)
                    tag_obj = resolved if isinstance(resolved, ue.GameplayTag) else None
                elif isinstance(item, str):
                    tag_obj = ue.GameplayTag()
                    tag_obj.import_text(item.strip())
                else:
                    tag_obj = None
                if tag_obj is None or not ue.GameplayTagLibrary.is_gameplay_tag_valid(tag_obj):
                    raise RuntimeError(f'Gameplay tag container contains invalid tag value: {item}')
                tag_names.append(tag_obj.export_text())

            container = ue.GameplayTagContainer()
            import_text = f"(GameplayTags=({','.join(tag_names)}))" if tag_names else "(GameplayTags=)"
            container.import_text(import_text)
            return container
        if type_name in ('enum', 'enum_member', 'enum_value', 'enum_property'):
            enum_name = str(value.get('enum') or value.get('enum_name') or value.get('type') or '').strip()
            if not enum_name:
                raise RuntimeError('enum value requires enum type under key enum')
            enum_ref = getattr(ue, enum_name, None)
            if enum_ref is None and enum_name.startswith('E'):
                enum_ref = getattr(ue, enum_name[1:], None)
            if enum_ref is None:
                raise RuntimeError(f'Enum type not found: {enum_name}')
            enum_member = value.get('member') if 'member' in value else value.get('value') if 'value' in value else value.get('name')
            if enum_member is None:
                raise RuntimeError('enum value requires one of: member, value, name')
            return _resolve_enum_member(enum_ref, enum_member)
        return {k: resolve_property_value(v) for k, v in value.items() if k != '__type'}
    return value


def _resolve_animation_value(value: Any, state: Dict[str, Any]):
    if isinstance(value, list):
        return [_resolve_animation_value(item, state) for item in value]
    if isinstance(value, dict):
        if '__var' in value:
            var_name = str(value.get('__var', '')).strip()
            if not var_name:
                raise RuntimeError('animation __var requires a non-empty name')
            if var_name == 'asset':
                return state['asset']
            if var_name == 'last_result':
                return state.get('last_result')
            if var_name not in state['vars']:
                raise RuntimeError(f'animation variable not found: {var_name}')
            return state['vars'][var_name]
        if bool(value.get('__self', False)) or str(value.get('__ref', '')).strip().lower() == 'asset':
            return state['asset']
        if '__class' in value:
            class_name = str(value.get('__class', '')).strip()
            if not class_name:
                raise RuntimeError('animation __class requires a non-empty class name')
            return _resolve_unreal_symbol(class_name, 'class')
        resolved = {key: _resolve_animation_value(item, state) for key, item in value.items()}
        if any(str(key).startswith('__') for key in value.keys()):
            return resolve_property_value(resolved)
        return resolved
    return value


def _resolve_animation_target(target: Any, state: Dict[str, Any]):
    if target in (None, '', 'asset', 'self', 'current'):
        return state['asset']
    if isinstance(target, str):
        clean_target = target.strip()
        if clean_target in ('asset', 'self', 'current'):
            return state['asset']
        if clean_target == 'last_result':
            return state.get('last_result')
        if clean_target.startswith('var:'):
            var_name = clean_target.split(':', 1)[1].strip()
            if not var_name:
                raise RuntimeError('animation target var: requires a variable name')
            if var_name == 'asset':
                return state['asset']
            if var_name not in state['vars']:
                raise RuntimeError(f'animation variable not found: {var_name}')
            return state['vars'][var_name]
    return _resolve_animation_value(target, state)


def _describe_unreal_object(value: Any):
    if value is None:
        return ''
    try:
        if hasattr(value, 'get_path_name'):
            return str(value.get_path_name())
    except Exception:
        pass
    try:
        if hasattr(value, 'get_name'):
            return str(value.get_name())
    except Exception:
        pass
    return str(value)


def _animation_coerce_frame_number(value: Any) -> int:
    if isinstance(value, bool):
        raise RuntimeError('frame number must be an integer, not bool')
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return int(round(value))
    if isinstance(value, str) and value.strip():
        return int(float(value.strip()))
    raise RuntimeError(f'Invalid frame number: {value}')


def _animation_coerce_frame_rate(value: Any, fallback_numerator: int = 30, fallback_denominator: int = 1):
    ue = require_unreal()
    if value is None or value == '':
        return ue.FrameRate(int(fallback_numerator), int(fallback_denominator))
    if isinstance(value, ue.FrameRate):
        return value
    if isinstance(value, int):
        return ue.FrameRate(int(value), 1)
    if isinstance(value, float):
        return ue.FrameRate(int(round(value)), 1)
    if isinstance(value, dict):
        numerator = int(value.get('numerator', fallback_numerator))
        denominator = int(value.get('denominator', fallback_denominator))
        return ue.FrameRate(numerator, denominator)
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return ue.FrameRate(int(value[0]), int(value[1]))
    if isinstance(value, str) and value.strip():
        text = value.strip()
        if '/' in text:
            numerator_text, denominator_text = text.split('/', 1)
            return ue.FrameRate(int(float(numerator_text)), int(float(denominator_text)))
        return ue.FrameRate(int(round(float(text))), 1)
    raise RuntimeError(f'Invalid frame rate value: {value}')


def _animation_coerce_vector(value: Any):
    ue = require_unreal()
    if isinstance(value, ue.Vector):
        return value
    if isinstance(value, dict):
        return ue.Vector(
            float(value.get('x', 0.0)),
            float(value.get('y', 0.0)),
            float(value.get('z', 0.0)),
        )
    if isinstance(value, (list, tuple)) and len(value) == 3:
        return ue.Vector(float(value[0]), float(value[1]), float(value[2]))
    raise RuntimeError(f'Invalid vector value: {value}')


def _animation_coerce_rotator(value: Any):
    ue = require_unreal()
    if isinstance(value, ue.Rotator):
        return value
    if isinstance(value, dict):
        return ue.Rotator(
            float(value.get('pitch', 0.0)),
            float(value.get('yaw', 0.0)),
            float(value.get('roll', 0.0)),
        )
    if isinstance(value, (list, tuple)) and len(value) == 3:
        return ue.Rotator(float(value[0]), float(value[1]), float(value[2]))
    raise RuntimeError(f'Invalid rotator value: {value}')


def _animation_add_rotator(base, delta):
    ue = require_unreal()
    base_rotator = _animation_coerce_rotator(base)
    delta_rotator = _animation_coerce_rotator(delta)
    return ue.Rotator(
        float(base_rotator.pitch) + float(delta_rotator.pitch),
        float(base_rotator.yaw) + float(delta_rotator.yaw),
        float(base_rotator.roll) + float(delta_rotator.roll),
    )


def _animation_add_vector(base, delta):
    ue = require_unreal()
    base_vector = _animation_coerce_vector(base)
    delta_vector = _animation_coerce_vector(delta)
    return ue.Vector(
        float(base_vector.x) + float(delta_vector.x),
        float(base_vector.y) + float(delta_vector.y),
        float(base_vector.z) + float(delta_vector.z),
    )


def _animation_load_class_from_path(class_path: str):
    ue = require_unreal()
    candidates = [class_path]
    stripped = class_path.strip()
    if stripped and not stripped.endswith('_C'):
        candidates.append(f'{stripped}_C')
        if '.' in stripped:
            package_path, object_name = stripped.rsplit('.', 1)
            candidates.append(f'{package_path}.{object_name}_C')
    for candidate in candidates:
        try:
            loaded_class = ue.load_class(None, candidate)
        except Exception:
            loaded_class = None
        if loaded_class is not None:
            return loaded_class
    raise RuntimeError(f'Failed to load Unreal class path: {class_path}')


def _animation_create_level_sequence(sequence_asset_path: str, replace_existing: bool):
    if asset_exists(sequence_asset_path):
        if replace_existing:
            require_unreal().EditorAssetLibrary.delete_asset(sequence_asset_path)
        else:
            existing_asset = load_asset(sequence_asset_path)
            if existing_asset is not None:
                return existing_asset, 'loaded'
    created_asset = create_asset(
        sequence_asset_path,
        asset_class_name='LevelSequence',
        factory_hint='LevelSequenceFactoryNew',
    )
    return created_asset, 'created'


def _animation_spawn_skeletal_mesh_actor(mesh, actor_cfg: Dict[str, Any]):
    ue = require_unreal()
    actor_subsystem = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    spawn_location = _animation_coerce_vector(actor_cfg.get('location', [1320.0, 1120.0, 480.0]))
    spawn_rotation = _animation_coerce_rotator(actor_cfg.get('rotation', [0.0, 0.0, 0.0]))
    actor = actor_subsystem.spawn_actor_from_class(ue.SkeletalMeshActor, spawn_location, spawn_rotation)
    if actor is None:
        raise RuntimeError('Failed to spawn SkeletalMeshActor for control rig animation')
    component = actor.get_editor_property('skeletal_mesh_component')
    try:
        component.set_editor_property('skeletal_mesh_asset', mesh)
    except Exception:
        component.set_editor_property('skeletal_mesh', mesh)
    actor_label = str(actor_cfg.get('label', 'Codex_ControlRigBakeActor')).strip()
    if actor_label:
        try:
            actor.set_actor_label(actor_label)
        except Exception:
            pass
    return actor


def _animation_destroy_actor(actor):
    if actor is None:
        return False
    ue = require_unreal()
    try:
        return bool(ue.get_editor_subsystem(ue.EditorActorSubsystem).destroy_actor(actor))
    except Exception:
        return False


def _animation_resolve_control_rig(sequence, track=None, preferred_class_name: str = ''):
    ue = require_unreal()
    preferred_track_path = ''
    if track is not None and hasattr(track, 'get_path_name'):
        preferred_track_path = str(track.get_path_name())

    fallback_match = None
    for proxy in ue.ControlRigSequencerLibrary.get_control_rigs(sequence):
        try:
            proxy_track = proxy.get_editor_property('track')
        except Exception:
            proxy_track = None
        try:
            proxy_control_rig = proxy.get_editor_property('control_rig')
        except Exception:
            proxy_control_rig = None
        if proxy_control_rig is None:
            continue
        if preferred_track_path and proxy_track is not None:
            try:
                if str(proxy_track.get_path_name()) == preferred_track_path:
                    return proxy_control_rig
            except Exception:
                pass
        if preferred_class_name:
            try:
                if str(proxy_control_rig.get_class().get_name()) == preferred_class_name:
                    fallback_match = proxy_control_rig
            except Exception:
                pass
        elif fallback_match is None:
            fallback_match = proxy_control_rig

    if fallback_match is not None:
        return fallback_match
    raise RuntimeError('Failed to resolve control rig object from level sequence')


def _animation_get_channel_value(sequence, control_rig, control_name: str, channel_name: str):
    ue = require_unreal()
    frame_zero = ue.FrameNumber(0)
    time_unit = ue.MovieSceneTimeUnit.DISPLAY_RATE
    if channel_name == 'position':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_position(sequence, control_rig, control_name, frame_zero, time_unit)
    if channel_name == 'rotator':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_rotator(sequence, control_rig, control_name, frame_zero, time_unit)
    if channel_name == 'scale':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_scale(sequence, control_rig, control_name, frame_zero, time_unit)
    if channel_name == 'float':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_float(sequence, control_rig, control_name, frame_zero, time_unit)
    if channel_name == 'int':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_int(sequence, control_rig, control_name, frame_zero, time_unit)
    if channel_name == 'bool':
        return ue.ControlRigSequencerLibrary.get_local_control_rig_bool(sequence, control_rig, control_name, frame_zero, time_unit)
    raise RuntimeError(f'Unsupported control rig channel: {channel_name}')


def _animation_build_channel_value(sequence, control_rig, control_name: str, channel_name: str, key_row: Dict[str, Any], base_cache: Dict[str, Any]):
    absolute_key = channel_name
    offset_key = f'{channel_name}_offset'
    has_absolute = absolute_key in key_row
    has_offset = offset_key in key_row
    if not has_absolute and not has_offset:
        return None
    if has_absolute and has_offset:
        raise RuntimeError(f'Control "{control_name}" key cannot provide both {absolute_key} and {offset_key}')

    if has_absolute:
        raw_value = key_row.get(absolute_key)
        if channel_name in ('position', 'scale'):
            return _animation_coerce_vector(raw_value)
        if channel_name == 'rotator':
            return _animation_coerce_rotator(raw_value)
        if channel_name == 'float':
            return float(raw_value)
        if channel_name == 'int':
            return int(raw_value)
        if channel_name == 'bool':
            return bool(raw_value)

    if channel_name not in base_cache:
        base_cache[channel_name] = _animation_get_channel_value(sequence, control_rig, control_name, channel_name)
    base_value = base_cache[channel_name]
    offset_value = key_row.get(offset_key)
    if channel_name in ('position', 'scale'):
        return _animation_add_vector(base_value, offset_value)
    if channel_name == 'rotator':
        return _animation_add_rotator(base_value, offset_value)
    if channel_name == 'float':
        return float(base_value) + float(offset_value)
    if channel_name == 'int':
        return int(base_value) + int(offset_value)
    if channel_name == 'bool':
        raise RuntimeError(f'Control "{control_name}" does not support bool_offset')
    raise RuntimeError(f'Unsupported control rig channel: {channel_name}')


def _animation_set_channel_value(sequence, control_rig, control_name: str, frame_number: int, channel_name: str, value: Any):
    ue = require_unreal()
    frame = ue.FrameNumber(int(frame_number))
    time_unit = ue.MovieSceneTimeUnit.DISPLAY_RATE
    if channel_name == 'position':
        ue.ControlRigSequencerLibrary.set_local_control_rig_position(sequence, control_rig, control_name, frame, value, time_unit, True)
        return
    if channel_name == 'rotator':
        ue.ControlRigSequencerLibrary.set_local_control_rig_rotator(sequence, control_rig, control_name, frame, value, time_unit, True)
        return
    if channel_name == 'scale':
        ue.ControlRigSequencerLibrary.set_local_control_rig_scale(sequence, control_rig, control_name, frame, value, time_unit, True)
        return
    if channel_name == 'float':
        ue.ControlRigSequencerLibrary.set_local_control_rig_float(sequence, control_rig, control_name, frame, float(value), time_unit, True)
        return
    if channel_name == 'int':
        ue.ControlRigSequencerLibrary.set_local_control_rig_int(sequence, control_rig, control_name, frame, int(value), time_unit, True)
        return
    if channel_name == 'bool':
        ue.ControlRigSequencerLibrary.set_local_control_rig_bool(sequence, control_rig, control_name, frame, bool(value), time_unit, True)
        return
    raise RuntimeError(f'Unsupported control rig channel: {channel_name}')


def _animation_clone_vector(value):
    ue = require_unreal()
    if value is None:
        return ue.Vector(0.0, 0.0, 0.0)
    return ue.Vector(float(value.x), float(value.y), float(value.z))


def _animation_clone_rotator(value):
    ue = require_unreal()
    if value is None:
        return ue.Rotator(0.0, 0.0, 0.0)
    return ue.Rotator(float(value.pitch), float(value.yaw), float(value.roll))


def _animation_clone_transform(value):
    ue = require_unreal()
    cloned = ue.Transform()
    if value is None:
        cloned.translation = ue.Vector(0.0, 0.0, 0.0)
        cloned.rotation = ue.MathLibrary.conv_rotator_to_quaternion(ue.Rotator(0.0, 0.0, 0.0))
        cloned.scale3d = ue.Vector(1.0, 1.0, 1.0)
        return cloned
    cloned.translation = _animation_clone_vector(value.translation)
    cloned.rotation = value.rotation
    cloned.scale3d = _animation_clone_vector(value.scale3d)
    return cloned


def _animation_lerp_number(a: float, b: float, alpha: float) -> float:
    return float(a) + (float(b) - float(a)) * float(alpha)


def _animation_lerp_vector(a, b, alpha: float):
    ue = require_unreal()
    return ue.Vector(
        _animation_lerp_number(a.x, b.x, alpha),
        _animation_lerp_number(a.y, b.y, alpha),
        _animation_lerp_number(a.z, b.z, alpha),
    )


def _animation_lerp_rotator(a, b, alpha: float):
    ue = require_unreal()
    return ue.Rotator(
        _animation_lerp_number(a.pitch, b.pitch, alpha),
        _animation_lerp_number(a.yaw, b.yaw, alpha),
        _animation_lerp_number(a.roll, b.roll, alpha),
    )


def _animation_find_hierarchy_key(hierarchy, target_name: str, kind_fragment: str):
    for key in hierarchy.get_all_keys():
        key_name = str(getattr(key, 'name', ''))
        key_type = str(getattr(key, 'type', ''))
        if key_name == target_name and kind_fragment.upper() in key_type.upper():
            return key
    raise RuntimeError(f'Failed to find {kind_fragment} key in rig hierarchy: {target_name}')


def _animation_build_transform_channel_tracks(hierarchy, control_key, control_name: str, key_rows: list[dict[str, Any]]):
    default_control_value = hierarchy.get_control_value(control_key)
    base_position = hierarchy.get_vector_from_control_value(default_control_value)
    base_rotator = hierarchy.get_rotator_from_control_value(default_control_value)
    base_transform = hierarchy.get_transform_from_control_value(default_control_value)
    base_scale = _animation_clone_vector(base_transform.scale3d)

    position_keys = []
    rotator_keys = []
    scale_keys = []

    for key_row in key_rows:
        frame_number = _animation_coerce_frame_number(key_row.get('frame', 0))
        if 'position' in key_row or 'position_offset' in key_row:
            if 'position' in key_row and 'position_offset' in key_row:
                raise RuntimeError(f'Control "{control_name}" key cannot provide both position and position_offset')
            if 'position' in key_row:
                value = _animation_coerce_vector(key_row.get('position'))
            else:
                value = _animation_add_vector(base_position, key_row.get('position_offset'))
            position_keys.append((frame_number, value))
        if 'rotator' in key_row or 'rotator_offset' in key_row:
            if 'rotator' in key_row and 'rotator_offset' in key_row:
                raise RuntimeError(f'Control "{control_name}" key cannot provide both rotator and rotator_offset')
            if 'rotator' in key_row:
                value = _animation_coerce_rotator(key_row.get('rotator'))
            else:
                value = _animation_add_rotator(base_rotator, key_row.get('rotator_offset'))
            rotator_keys.append((frame_number, value))
        if 'scale' in key_row or 'scale_offset' in key_row:
            if 'scale' in key_row and 'scale_offset' in key_row:
                raise RuntimeError(f'Control "{control_name}" key cannot provide both scale and scale_offset')
            if 'scale' in key_row:
                value = _animation_coerce_vector(key_row.get('scale'))
            else:
                value = _animation_add_vector(base_scale, key_row.get('scale_offset'))
            scale_keys.append((frame_number, value))

    position_keys.sort(key=lambda item: item[0])
    rotator_keys.sort(key=lambda item: item[0])
    scale_keys.sort(key=lambda item: item[0])

    return {
        'mode': 'transform',
        'control_key': control_key,
        'name': control_name,
        'base_position': _animation_clone_vector(base_position),
        'base_rotator': _animation_clone_rotator(base_rotator),
        'base_scale': _animation_clone_vector(base_scale),
        'position_keys': position_keys,
        'rotator_keys': rotator_keys,
        'scale_keys': scale_keys,
    }


def _animation_build_scalar_channel_track(hierarchy, control_key, control_name: str, channel_name: str, key_rows: list[dict[str, Any]]):
    if channel_name == 'float':
        default_value = float(hierarchy.get_float_from_control_value(hierarchy.get_control_value(control_key)))
    elif channel_name == 'int':
        default_value = int(hierarchy.get_int_from_control_value(hierarchy.get_control_value(control_key)))
    elif channel_name == 'bool':
        default_value = bool(hierarchy.get_bool_from_control_value(hierarchy.get_control_value(control_key)))
    else:
        raise RuntimeError(f'Unsupported scalar control channel: {channel_name}')

    absolute_key = channel_name
    offset_key = f'{channel_name}_offset'
    keyed_values = []
    for key_row in key_rows:
        if absolute_key not in key_row and offset_key not in key_row:
            continue
        if absolute_key in key_row and offset_key in key_row:
            raise RuntimeError(f'Control "{control_name}" key cannot provide both {absolute_key} and {offset_key}')
        frame_number = _animation_coerce_frame_number(key_row.get('frame', 0))
        if absolute_key in key_row:
            raw_value = key_row.get(absolute_key)
            if channel_name == 'float':
                value = float(raw_value)
            elif channel_name == 'int':
                value = int(raw_value)
            else:
                value = bool(raw_value)
        else:
            raw_offset = key_row.get(offset_key)
            if channel_name == 'float':
                value = float(default_value) + float(raw_offset)
            elif channel_name == 'int':
                value = int(default_value) + int(raw_offset)
            else:
                raise RuntimeError(f'Control "{control_name}" does not support bool_offset')
        keyed_values.append((frame_number, value))
    keyed_values.sort(key=lambda item: item[0])
    return {
        'mode': channel_name,
        'control_key': control_key,
        'name': control_name,
        'base_value': default_value,
        'keys': keyed_values,
    }


def _animation_build_hierarchy_control_specs(hierarchy, controls: list[dict[str, Any]]):
    specs = []
    for control_row in controls:
        if not isinstance(control_row, dict):
            raise RuntimeError('control rig controls entries must be objects')
        control_name = str(control_row.get('name') or '').strip()
        if not control_name:
            raise RuntimeError('control rig control row requires name')
        key_rows = control_row.get('keys', [])
        if not isinstance(key_rows, list) or not key_rows:
            raise RuntimeError(f'control rig control "{control_name}" requires a non-empty keys list')
        control_key = _animation_find_hierarchy_key(hierarchy, control_name, 'CONTROL')

        uses_transform_channels = any(
            any(field in key_row for field in ('position', 'position_offset', 'rotator', 'rotator_offset', 'scale', 'scale_offset'))
            for key_row in key_rows
        )
        uses_scalar_channels = any(
            any(field in key_row for field in ('float', 'float_offset', 'int', 'int_offset', 'bool'))
            for key_row in key_rows
        )
        if uses_transform_channels and uses_scalar_channels:
            raise RuntimeError(f'Control "{control_name}" mixes transform and scalar channels, which is unsupported')

        if uses_transform_channels:
            spec = _animation_build_transform_channel_tracks(hierarchy, control_key, control_name, key_rows)
        elif any(any(field in key_row for field in ('float', 'float_offset')) for key_row in key_rows):
            spec = _animation_build_scalar_channel_track(hierarchy, control_key, control_name, 'float', key_rows)
        elif any(any(field in key_row for field in ('int', 'int_offset')) for key_row in key_rows):
            spec = _animation_build_scalar_channel_track(hierarchy, control_key, control_name, 'int', key_rows)
        elif any('bool' in key_row for key_row in key_rows):
            spec = _animation_build_scalar_channel_track(hierarchy, control_key, control_name, 'bool', key_rows)
        else:
            raise RuntimeError(f'Control "{control_name}" contains no supported channels')
        specs.append(spec)
    return specs


def _animation_sample_keyed_track(keys: list[tuple[int, Any]], frame_number: int, base_value: Any, kind: str):
    if not keys:
        return base_value
    if frame_number <= keys[0][0]:
        return keys[0][1]
    if frame_number >= keys[-1][0]:
        return keys[-1][1]

    left_frame, left_value = keys[0]
    for right_frame, right_value in keys[1:]:
        if frame_number <= right_frame:
            span = max(right_frame - left_frame, 1)
            alpha = float(frame_number - left_frame) / float(span)
            if kind == 'vector':
                return _animation_lerp_vector(left_value, right_value, alpha)
            if kind == 'rotator':
                return _animation_lerp_rotator(left_value, right_value, alpha)
            if kind == 'float':
                return _animation_lerp_number(left_value, right_value, alpha)
            if kind == 'int':
                return int(round(_animation_lerp_number(left_value, right_value, alpha)))
            if kind == 'bool':
                return left_value
            raise RuntimeError(f'Unsupported keyed track kind: {kind}')
        left_frame, left_value = right_frame, right_value
    return keys[-1][1]


def _animation_apply_hierarchy_control_specs(hierarchy, specs: list[dict[str, Any]], frame_number: int):
    ue = require_unreal()
    for spec in specs:
        mode = spec['mode']
        control_key = spec['control_key']
        if mode == 'transform':
            transform = ue.Transform()
            transform.translation = _animation_sample_keyed_track(spec['position_keys'], frame_number, spec['base_position'], 'vector')
            transform.rotation = ue.MathLibrary.conv_rotator_to_quaternion(
                _animation_sample_keyed_track(spec['rotator_keys'], frame_number, spec['base_rotator'], 'rotator')
            )
            transform.scale3d = _animation_sample_keyed_track(spec['scale_keys'], frame_number, spec['base_scale'], 'vector')
            control_value = hierarchy.make_control_value_from_transform(transform)
        elif mode == 'float':
            control_value = hierarchy.make_control_value_from_float(
                _animation_sample_keyed_track(spec['keys'], frame_number, spec['base_value'], 'float')
            )
        elif mode == 'int':
            control_value = hierarchy.make_control_value_from_int(
                _animation_sample_keyed_track(spec['keys'], frame_number, spec['base_value'], 'int')
            )
        elif mode == 'bool':
            control_value = hierarchy.make_control_value_from_bool(
                _animation_sample_keyed_track(spec['keys'], frame_number, spec['base_value'], 'bool')
            )
        else:
            raise RuntimeError(f'Unsupported hierarchy control mode: {mode}')
        hierarchy.set_control_value(control_key, control_value, ue.RigControlValueType.CURRENT, False, False)


def _animation_capture_bone_buffers(hierarchy):
    buffers = []
    for key in hierarchy.get_all_keys():
        key_type = str(getattr(key, 'type', ''))
        if 'BONE' not in key_type.upper():
            continue
        buffers.append({
            'name': str(getattr(key, 'name', '')),
            'key': key,
            'positions': [],
            'rotations': [],
            'scales': [],
        })
    if not buffers:
        raise RuntimeError('Rig hierarchy exposed no bone keys to bake')
    return buffers


def _animation_bake_hierarchy_to_anim_sequence(target_asset, display_rate, start_frame: int, end_frame: int, control_rig, hierarchy, control_specs):
    ue = require_unreal()
    total_frames = int(end_frame - start_frame)
    if total_frames <= 0:
        raise RuntimeError('Hierarchy bake requires end_frame to be greater than start_frame')

    controller = target_asset.get_editor_property('controller')
    if controller is None:
        raise RuntimeError('AnimSequence does not expose a controller for hierarchy bake')

    bone_buffers = _animation_capture_bone_buffers(hierarchy)
    skipped_bones = []
    fps = float(display_rate.numerator) / float(display_rate.denominator or 1)
    previous_time_seconds = 0.0

    try:
        control_rig.set_frames_per_second(fps)
    except Exception:
        pass
    try:
        control_rig.request_init()
    except Exception:
        pass
    try:
        control_rig.execute_event('Construction')
    except Exception:
        pass

    for sample_index, frame_number in enumerate(range(int(start_frame), int(end_frame) + 1)):
        try:
            hierarchy.reset_pose_to_initial()
        except Exception:
            pass
        current_time_seconds = float(sample_index) / fps
        try:
            control_rig.set_absolute_and_delta_time(current_time_seconds, current_time_seconds - previous_time_seconds)
        except Exception:
            try:
                control_rig.set_absolute_time(current_time_seconds)
            except Exception:
                pass
        previous_time_seconds = current_time_seconds

        _animation_apply_hierarchy_control_specs(hierarchy, control_specs, frame_number)
        if not bool(control_rig.execute_event('Forwards Solve')):
            raise RuntimeError(f'Control rig Forwards Solve failed at frame {frame_number}')

        for buffer in bone_buffers:
            local_transform = hierarchy.get_local_transform(buffer['key'])
            buffer['positions'].append(_animation_clone_vector(local_transform.translation))
            buffer['rotations'].append(local_transform.rotation)
            buffer['scales'].append(_animation_clone_vector(local_transform.scale3d))

    controller.open_bracket(ue.Text('Codex ControlRig Hierarchy Bake'), False)
    try:
        controller.set_frame_rate(display_rate, False)
        controller.set_number_of_frames(ue.FrameNumber(total_frames), False)
        for buffer in bone_buffers:
            try:
                controller.add_bone_track(buffer['name'], False)
                controller.set_bone_track_keys(
                    buffer['name'],
                    buffer['positions'],
                    buffer['rotations'],
                    buffer['scales'],
                    False,
                )
            except Exception as exc:
                skipped_bones.append({
                    'name': buffer['name'],
                    'reason': str(exc),
                })
    finally:
        controller.close_bracket(False)

    save_asset(target_asset)
    return {
        'frame_count': len(range(int(start_frame), int(end_frame) + 1)),
        'bone_count': len(bone_buffers),
        'written_bone_count': max(len(bone_buffers) - len(skipped_bones), 0),
        'skipped_bone_count': len(skipped_bones),
        'skipped_bones_preview': skipped_bones[:12],
    }


def _derive_control_rig_sequence_path(target_asset_path: str, asset):
    base_name = ''
    if target_asset_path:
        clean_path = target_asset_path.split(':', 1)[0].strip()
        if '.' in clean_path:
            clean_path = clean_path.split('.', 1)[0]
        try:
            _, base_name = split_asset_path(clean_path)
        except Exception:
            base_name = ''
    if not base_name and asset is not None and hasattr(asset, 'get_name'):
        try:
            base_name = str(asset.get_name())
        except Exception:
            base_name = ''
    if not base_name:
        base_name = 'GeneratedAnim'
    return f'/Game/Developers/Codex/ControlRigBake/LS_{base_name}'


def _author_animation_with_control_rig_sequencer_export(target_asset, asset_path: str, config: Dict[str, Any]):
    ue = require_unreal()
    if target_asset is None:
        raise RuntimeError('control rig animation authoring requires a valid target asset')

    preview_mesh_path = str(
        config.get('preview_mesh_path') or config.get('mesh_path') or config.get('skeletal_mesh_path') or ''
    ).strip()
    if not preview_mesh_path:
        raise RuntimeError('control rig animation authoring requires preview_mesh_path')

    preview_mesh = load_asset(preview_mesh_path)
    if preview_mesh is None:
        raise RuntimeError(f'Failed to load preview mesh for control rig animation: {preview_mesh_path}')
    skeleton = preview_mesh.get_editor_property('skeleton')
    if skeleton is None:
        raise RuntimeError('Preview mesh does not expose a skeleton')

    try:
        target_skeleton = target_asset.get_editor_property('skeleton')
    except Exception:
        target_skeleton = None
    if target_skeleton is not None and target_skeleton != skeleton:
        raise RuntimeError(
            f'Control rig animation target skeleton mismatch: target={_describe_unreal_object(target_skeleton)} preview={_describe_unreal_object(skeleton)}'
        )

    sequence_cfg = dict(config.get('sequence') or {})
    sequence_asset_path = str(sequence_cfg.get('asset_path') or '').strip()
    auto_generated_sequence = False
    if not sequence_asset_path:
        sequence_asset_path = _derive_control_rig_sequence_path(asset_path, target_asset)
        auto_generated_sequence = True
    replace_existing_sequence = bool(sequence_cfg.get('replace_existing', True))
    sequence_delete_after_export = bool(sequence_cfg.get('delete_after_export', auto_generated_sequence))
    sequence_save_after_export = bool(sequence_cfg.get('save_after_export', not sequence_delete_after_export))
    display_rate = _animation_coerce_frame_rate(sequence_cfg.get('display_rate', config.get('display_rate', 30)))
    start_frame = _animation_coerce_frame_number(sequence_cfg.get('start_frame', 0))
    end_frame = _animation_coerce_frame_number(sequence_cfg.get('end_frame', 20))
    if end_frame <= start_frame:
        raise RuntimeError('control rig animation sequence end_frame must be greater than start_frame')

    control_rig_cfg = dict(config.get('control_rig') or {})
    control_rig_class_path = str(control_rig_cfg.get('class_path') or '').strip()
    control_rig_class_name = str(control_rig_cfg.get('class_name') or control_rig_cfg.get('name') or '').strip()
    preferred_class_name = ''
    if control_rig_class_path:
        control_rig_class = _animation_load_class_from_path(control_rig_class_path)
        preferred_class_name = str(getattr(control_rig_class, 'get_name', lambda: '')())
    elif control_rig_class_name:
        control_rig_class = resolve_class(control_rig_class_name)
        preferred_class_name = str(getattr(control_rig_class, 'get_name', lambda: '')())
        if not preferred_class_name:
            preferred_class_name = control_rig_class_name
    else:
        raise RuntimeError('control rig animation authoring requires control_rig.class_name or control_rig.class_path')
    layered_control_rig = bool(control_rig_cfg.get('layered', False))

    controls = config.get('controls', [])
    if not isinstance(controls, list) or not controls:
        raise RuntimeError('control rig animation authoring requires a non-empty controls list')

    actor_cfg = dict(config.get('actor') or {})
    destroy_actor_after_export = bool(actor_cfg.get('destroy_after_export', True))

    export_cfg = dict(config.get('export') or {})
    export_create_link = bool(export_cfg.get('create_link', False))

    current_sequence = None
    try:
        current_sequence = ue.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
    except Exception:
        current_sequence = None

    level_sequence = None
    spawned_actor = None
    export_succeeded = False
    created_sequence_state = ''
    try:
        ue.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    except Exception:
        pass

    try:
        level_sequence, created_sequence_state = _animation_create_level_sequence(sequence_asset_path, replace_existing_sequence)
        if level_sequence is None:
            raise RuntimeError(f'Failed to create or load intermediate level sequence: {sequence_asset_path}')
        if hasattr(level_sequence, 'set_display_rate'):
            level_sequence.set_display_rate(display_rate)
        if hasattr(level_sequence, 'set_playback_start'):
            level_sequence.set_playback_start(start_frame)
        if hasattr(level_sequence, 'set_playback_end'):
            level_sequence.set_playback_end(end_frame)

        opened = bool(ue.LevelSequenceEditorBlueprintLibrary.open_level_sequence(level_sequence))
        if not opened:
            raise RuntimeError(f'Failed to open intermediate level sequence: {sequence_asset_path}')

        spawned_actor = _animation_spawn_skeletal_mesh_actor(preview_mesh, actor_cfg)
        binding_proxies = ue.get_editor_subsystem(ue.LevelSequenceEditorSubsystem).add_actors([spawned_actor])
        if not binding_proxies:
            raise RuntimeError('LevelSequenceEditorSubsystem.add_actors returned no bindings')
        actor_binding = binding_proxies[0]

        editor_world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
        control_rig_track = ue.ControlRigSequencerLibrary.find_or_create_control_rig_track(
            editor_world,
            level_sequence,
            control_rig_class,
            actor_binding,
            layered_control_rig,
        )
        if control_rig_track is None:
            raise RuntimeError('find_or_create_control_rig_track returned None')

        control_rig_object = _animation_resolve_control_rig(
            level_sequence,
            track=control_rig_track,
            preferred_class_name=preferred_class_name,
        )

        control_reports = []
        for control_row in controls:
            if not isinstance(control_row, dict):
                raise RuntimeError('control rig controls entries must be objects')
            control_name = str(control_row.get('name') or '').strip()
            if not control_name:
                raise RuntimeError('control rig control row requires name')
            key_rows = control_row.get('keys', [])
            if not isinstance(key_rows, list) or not key_rows:
                raise RuntimeError(f'control rig control "{control_name}" requires a non-empty keys list')
            control_report = {
                'name': control_name,
                'key_count': len(key_rows),
                'channels': [],
            }
            base_cache: Dict[str, Any] = {}
            touched_channels = []
            for key_row in key_rows:
                if not isinstance(key_row, dict):
                    raise RuntimeError(f'control rig key row for "{control_name}" must be an object')
                frame_number = _animation_coerce_frame_number(key_row.get('frame', 0))
                for channel_name in ('position', 'rotator', 'scale', 'float', 'int', 'bool'):
                    channel_value = _animation_build_channel_value(
                        level_sequence,
                        control_rig_object,
                        control_name,
                        channel_name,
                        key_row,
                        base_cache,
                    )
                    if channel_value is None:
                        continue
                    _animation_set_channel_value(level_sequence, control_rig_object, control_name, frame_number, channel_name, channel_value)
                    if channel_name not in touched_channels:
                        touched_channels.append(channel_name)
            control_report['channels'] = touched_channels
            control_reports.append(control_report)

        try:
            ue.LevelSequenceEditorBlueprintLibrary.force_update()
        except Exception:
            pass

        export_options = ue.AnimSeqExportOption()
        export_options.set_editor_property('use_custom_time_range', bool(export_cfg.get('use_custom_time_range', True)))
        export_options.set_editor_property('use_custom_frame_rate', bool(export_cfg.get('use_custom_frame_rate', True)))
        export_options.set_editor_property(
            'custom_display_rate',
            _animation_coerce_frame_rate(export_cfg.get('custom_display_rate', display_rate), display_rate.numerator, display_rate.denominator),
        )
        export_options.set_editor_property(
            'custom_frame_rate',
            _animation_coerce_frame_rate(export_cfg.get('custom_frame_rate', display_rate), display_rate.numerator, display_rate.denominator),
        )
        export_options.set_editor_property(
            'custom_start_frame',
            ue.FrameNumber(_animation_coerce_frame_number(export_cfg.get('custom_start_frame', start_frame))),
        )
        export_options.set_editor_property(
            'custom_end_frame',
            ue.FrameNumber(_animation_coerce_frame_number(export_cfg.get('custom_end_frame', end_frame))),
        )
        export_options.set_editor_property('export_transforms', bool(export_cfg.get('export_transforms', True)))
        if hasattr(export_options, 'record_in_world_space'):
            export_options.set_editor_property('record_in_world_space', bool(export_cfg.get('record_in_world_space', False)))
        if hasattr(export_options, 'export_attribute_curves') and 'export_attribute_curves' in export_cfg:
            export_options.set_editor_property('export_attribute_curves', bool(export_cfg.get('export_attribute_curves')))
        if hasattr(export_options, 'export_material_curves') and 'export_material_curves' in export_cfg:
            export_options.set_editor_property('export_material_curves', bool(export_cfg.get('export_material_curves')))
        if hasattr(export_options, 'export_morph_targets') and 'export_morph_targets' in export_cfg:
            export_options.set_editor_property('export_morph_targets', bool(export_cfg.get('export_morph_targets')))
        if hasattr(export_options, 'warm_up_frames') and 'warm_up_frames' in export_cfg:
            export_options.set_editor_property(
                'warm_up_frames',
                ue.FrameNumber(_animation_coerce_frame_number(export_cfg.get('warm_up_frames', 0))),
            )
        if hasattr(export_options, 'delay_before_start') and 'delay_before_start' in export_cfg:
            export_options.set_editor_property(
                'delay_before_start',
                ue.FrameNumber(_animation_coerce_frame_number(export_cfg.get('delay_before_start', 0))),
            )

        if hasattr(ue.ControlRigSequencerLibrary, 'export_anim_sequence_from_sequencer'):
            export_succeeded = bool(
                ue.ControlRigSequencerLibrary.export_anim_sequence_from_sequencer(
                    target_asset,
                    export_options,
                    actor_binding,
                    export_create_link,
                )
            )
        else:
            export_succeeded = bool(
                ue.SequencerTools.export_anim_sequence(
                    editor_world,
                    level_sequence,
                    target_asset,
                    export_options,
                    actor_binding,
                    export_create_link,
                )
            )
        if not export_succeeded:
            raise RuntimeError('Control rig animation export returned false')

        save_asset(target_asset)
        if sequence_save_after_export:
            save_asset(level_sequence)

        report = {
            'op': 'author_control_rig_animation',
            'preview_mesh_path': preview_mesh_path,
            'skeleton': _describe_unreal_object(skeleton),
            'sequence_asset_path': sequence_asset_path,
            'sequence_state': created_sequence_state,
            'display_rate': {'numerator': int(display_rate.numerator), 'denominator': int(display_rate.denominator)},
            'start_frame': start_frame,
            'end_frame': end_frame,
            'control_rig_class': preferred_class_name,
            'control_rig_object': _describe_unreal_object(control_rig_object),
            'target_asset': _describe_unreal_object(target_asset),
            'controls': control_reports,
            'export_create_link': export_create_link,
            'sequence_deleted': False,
            'actor_destroyed': False,
        }
        return report
    finally:
        actor_destroyed = False
        if destroy_actor_after_export:
            actor_destroyed = _animation_destroy_actor(spawned_actor)
        try:
            ue.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
        except Exception:
            pass
        if export_succeeded and sequence_delete_after_export and asset_exists(sequence_asset_path):
            ue.EditorAssetLibrary.delete_asset(sequence_asset_path)
            sequence_deleted = True
        else:
            sequence_deleted = False
        if current_sequence is not None:
            try:
                ue.LevelSequenceEditorBlueprintLibrary.open_level_sequence(current_sequence)
            except Exception:
                pass
        if 'report' in locals():
            report['actor_destroyed'] = actor_destroyed
            report['sequence_deleted'] = sequence_deleted


def _author_animation_with_control_rig_hierarchy(target_asset, asset_path: str, config: Dict[str, Any]):
    ue = require_unreal()
    if target_asset is None:
        raise RuntimeError('control rig animation authoring requires a valid target asset')

    preview_mesh_path = str(
        config.get('preview_mesh_path') or config.get('mesh_path') or config.get('skeletal_mesh_path') or ''
    ).strip()
    if not preview_mesh_path:
        raise RuntimeError('control rig animation authoring requires preview_mesh_path')

    preview_mesh = load_asset(preview_mesh_path)
    if preview_mesh is None:
        raise RuntimeError(f'Failed to load preview mesh for control rig animation: {preview_mesh_path}')
    skeleton = preview_mesh.get_editor_property('skeleton')
    if skeleton is None:
        raise RuntimeError('Preview mesh does not expose a skeleton')

    try:
        target_skeleton = target_asset.get_editor_property('skeleton')
    except Exception:
        target_skeleton = None
    if target_skeleton is not None and target_skeleton != skeleton:
        raise RuntimeError(
            f'Control rig animation target skeleton mismatch: target={_describe_unreal_object(target_skeleton)} preview={_describe_unreal_object(skeleton)}'
        )

    sequence_cfg = dict(config.get('sequence') or {})
    sequence_asset_path = str(sequence_cfg.get('asset_path') or '').strip()
    auto_generated_sequence = False
    if not sequence_asset_path:
        sequence_asset_path = _derive_control_rig_sequence_path(asset_path, target_asset)
        auto_generated_sequence = True
    replace_existing_sequence = bool(sequence_cfg.get('replace_existing', True))
    sequence_delete_after_export = bool(sequence_cfg.get('delete_after_export', auto_generated_sequence))
    sequence_save_after_export = bool(sequence_cfg.get('save_after_export', not sequence_delete_after_export))
    display_rate = _animation_coerce_frame_rate(sequence_cfg.get('display_rate', config.get('display_rate', 30)))
    start_frame = _animation_coerce_frame_number(sequence_cfg.get('start_frame', 0))
    end_frame = _animation_coerce_frame_number(sequence_cfg.get('end_frame', 20))
    if end_frame <= start_frame:
        raise RuntimeError('control rig animation sequence end_frame must be greater than start_frame')

    control_rig_cfg = dict(config.get('control_rig') or {})
    control_rig_class_path = str(control_rig_cfg.get('class_path') or '').strip()
    control_rig_class_name = str(control_rig_cfg.get('class_name') or control_rig_cfg.get('name') or '').strip()
    preferred_class_name = ''
    if control_rig_class_path:
        control_rig_class = _animation_load_class_from_path(control_rig_class_path)
        preferred_class_name = str(getattr(control_rig_class, 'get_name', lambda: '')())
    elif control_rig_class_name:
        control_rig_class = resolve_class(control_rig_class_name)
        preferred_class_name = str(getattr(control_rig_class, 'get_name', lambda: '')())
        if not preferred_class_name:
            preferred_class_name = control_rig_class_name
    else:
        raise RuntimeError('control rig animation authoring requires control_rig.class_name or control_rig.class_path')
    layered_control_rig = bool(control_rig_cfg.get('layered', False))

    controls = config.get('controls', [])
    if not isinstance(controls, list) or not controls:
        raise RuntimeError('control rig animation authoring requires a non-empty controls list')

    actor_cfg = dict(config.get('actor') or {})
    destroy_actor_after_export = bool(actor_cfg.get('destroy_after_export', True))
    export_cfg = dict(config.get('export') or {})
    target_sequence_properties = dict(
        config.get('target_sequence_properties')
        or export_cfg.get('target_sequence_properties')
        or {}
    )

    current_sequence = None
    try:
        current_sequence = ue.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
    except Exception:
        current_sequence = None

    level_sequence = None
    spawned_actor = None
    bake_succeeded = False
    created_sequence_state = ''
    try:
        ue.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    except Exception:
        pass

    try:
        level_sequence, created_sequence_state = _animation_create_level_sequence(sequence_asset_path, replace_existing_sequence)
        if level_sequence is None:
            raise RuntimeError(f'Failed to create or load intermediate level sequence: {sequence_asset_path}')
        if hasattr(level_sequence, 'set_display_rate'):
            level_sequence.set_display_rate(display_rate)
        if hasattr(level_sequence, 'set_playback_start'):
            level_sequence.set_playback_start(start_frame)
        if hasattr(level_sequence, 'set_playback_end'):
            level_sequence.set_playback_end(end_frame)

        opened = bool(ue.LevelSequenceEditorBlueprintLibrary.open_level_sequence(level_sequence))
        if not opened:
            raise RuntimeError(f'Failed to open intermediate level sequence: {sequence_asset_path}')

        spawned_actor = _animation_spawn_skeletal_mesh_actor(preview_mesh, actor_cfg)
        binding_proxies = ue.get_editor_subsystem(ue.LevelSequenceEditorSubsystem).add_actors([spawned_actor])
        if not binding_proxies:
            raise RuntimeError('LevelSequenceEditorSubsystem.add_actors returned no bindings')
        actor_binding = binding_proxies[0]

        editor_world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
        control_rig_track = ue.ControlRigSequencerLibrary.find_or_create_control_rig_track(
            editor_world,
            level_sequence,
            control_rig_class,
            actor_binding,
            layered_control_rig,
        )
        if control_rig_track is None:
            raise RuntimeError('find_or_create_control_rig_track returned None')

        control_rig_object = _animation_resolve_control_rig(
            level_sequence,
            track=control_rig_track,
            preferred_class_name=preferred_class_name,
        )
        hierarchy = control_rig_object.get_hierarchy()
        control_specs = _animation_build_hierarchy_control_specs(hierarchy, controls)
        bake_report = _animation_bake_hierarchy_to_anim_sequence(
            target_asset,
            display_rate,
            start_frame,
            end_frame,
            control_rig_object,
            hierarchy,
            control_specs,
        )
        if target_sequence_properties:
            set_editor_properties(target_asset, target_sequence_properties)
        save_asset(target_asset)
        if sequence_save_after_export:
            save_asset(level_sequence)
        bake_succeeded = True

        report = {
            'op': 'author_control_rig_animation',
            'backend': 'rig_hierarchy',
            'preview_mesh_path': preview_mesh_path,
            'skeleton': _describe_unreal_object(skeleton),
            'sequence_asset_path': sequence_asset_path,
            'sequence_state': created_sequence_state,
            'display_rate': {'numerator': int(display_rate.numerator), 'denominator': int(display_rate.denominator)},
            'start_frame': start_frame,
            'end_frame': end_frame,
            'control_rig_class': preferred_class_name,
            'control_rig_object': _describe_unreal_object(control_rig_object),
            'target_asset': _describe_unreal_object(target_asset),
            'controls': [{'name': spec['name'], 'mode': spec['mode']} for spec in control_specs],
            'bake': bake_report,
            'sequence_deleted': False,
            'actor_destroyed': False,
        }
        return report
    finally:
        actor_destroyed = False
        if destroy_actor_after_export:
            actor_destroyed = _animation_destroy_actor(spawned_actor)
        try:
            ue.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
        except Exception:
            pass
        if bake_succeeded and sequence_delete_after_export and asset_exists(sequence_asset_path):
            ue.EditorAssetLibrary.delete_asset(sequence_asset_path)
            sequence_deleted = True
        else:
            sequence_deleted = False
        if current_sequence is not None:
            try:
                ue.LevelSequenceEditorBlueprintLibrary.open_level_sequence(current_sequence)
            except Exception:
                pass
        if 'report' in locals():
            report['actor_destroyed'] = actor_destroyed
            report['sequence_deleted'] = sequence_deleted


def _author_animation_with_control_rig(target_asset, asset_path: str, config: Dict[str, Any]):
    backend = str(config.get('backend') or config.get('bake_backend') or 'sequencer_export').strip().lower()
    if backend in ('sequencer_export', 'sequencer', 'legacy', 'auto'):
        return _author_animation_with_control_rig_sequencer_export(target_asset, asset_path, config)
    if backend in ('rig_hierarchy', 'hierarchy', 'direct_bake'):
        if not bool(config.get('allow_experimental_rig_hierarchy', False)):
            raise RuntimeError(
                'Control rig backend "rig_hierarchy" is temporarily disabled because it can bake twisted poses '
                'when writing hierarchy-local transforms back into AnimSequence tracks. '
                'Use "sequencer_export" for normal jobs, or set allow_experimental_rig_hierarchy=true only for isolated probes.'
            )
        return _author_animation_with_control_rig_hierarchy(target_asset, asset_path, config)
    raise RuntimeError(f'Unsupported control rig animation backend: {backend}')


def _run_animation_authoring_step(row: Dict[str, Any], state: Dict[str, Any]):
    op_name = str(row.get('op') or row.get('type') or '').strip().lower()
    if not op_name:
        raise RuntimeError('animation_authoring step requires op')

    if op_name == 'set_properties':
        target_obj = _resolve_animation_target(row.get('target'), state)
        properties = row.get('properties', {})
        if not isinstance(properties, dict):
            raise RuntimeError('animation set_properties requires properties object')
        set_editor_properties(target_obj, _resolve_animation_value(properties, state))
        return {
            'op': op_name,
            'target': _describe_unreal_object(target_obj),
            'properties': sorted(properties.keys()),
        }, target_obj

    if op_name == 'set_array_property':
        target_obj = _resolve_animation_target(row.get('target'), state)
        property_name = str(row.get('property', '')).strip()
        if not property_name:
            raise RuntimeError('animation set_array_property requires property')
        mode = str(row.get('mode', 'replace')).strip().lower()
        values = _resolve_animation_value(row.get('values', []), state)
        if not isinstance(values, list):
            raise RuntimeError('animation set_array_property values must resolve to a list')
        if mode == 'append':
            final_values = list(target_obj.get_editor_property(property_name) or [])
            final_values.extend(values)
        elif mode == 'replace':
            final_values = values
        else:
            raise RuntimeError(f'Unsupported animation set_array_property mode: {mode}')
        target_obj.set_editor_property(property_name, final_values)
        return {
            'op': op_name,
            'target': _describe_unreal_object(target_obj),
            'property': property_name,
            'mode': mode,
            'value_count': len(final_values),
        }, target_obj

    if op_name == 'set_map_property':
        target_obj = _resolve_animation_target(row.get('target'), state)
        property_name = str(row.get('property', '')).strip()
        if not property_name:
            raise RuntimeError('animation set_map_property requires property')
        entries = row.get('entries', {})
        if not isinstance(entries, dict):
            raise RuntimeError('animation set_map_property entries must be an object')
        mode = str(row.get('mode', 'replace')).strip().lower()
        if mode == 'append':
            final_entries = dict(target_obj.get_editor_property(property_name) or {})
        elif mode == 'replace':
            final_entries = {}
        else:
            raise RuntimeError(f'Unsupported animation set_map_property mode: {mode}')
        resolved_entries = _resolve_animation_value(entries, state)
        if not isinstance(resolved_entries, dict):
            raise RuntimeError('animation set_map_property entries must resolve to an object')
        final_entries.update(resolved_entries)
        target_obj.set_editor_property(property_name, final_entries)
        return {
            'op': op_name,
            'target': _describe_unreal_object(target_obj),
            'property': property_name,
            'entry_count': len(final_entries),
        }, target_obj

    if op_name == 'load_asset':
        asset_path = str(row.get('asset_path', '')).strip()
        if not asset_path:
            raise RuntimeError('animation load_asset requires asset_path')
        loaded_asset = load_asset(asset_path)
        if loaded_asset is None:
            raise RuntimeError(f'Failed to load animation asset: {asset_path}')
        store_as = str(row.get('store_as', '')).strip()
        if store_as:
            state['vars'][store_as] = loaded_asset
        return {
            'op': op_name,
            'asset_path': asset_path,
            'store_as': store_as,
        }, loaded_asset

    if op_name == 'resolve_controller':
        kind = _normalize_name(str(row.get('kind', '')).strip())
        target_obj = _resolve_animation_target(row.get('target'), state)
        if kind in ('ikrig', 'ik_rig'):
            controller_cls = _resolve_unreal_symbol('IKRigController', 'class')
            controller = controller_cls.get_controller(target_obj)
            default_store = 'ik_rig_controller'
        elif kind in ('ikretargeter', 'ik_retargeter', 'retargeter'):
            controller_cls = _resolve_unreal_symbol('IKRetargeterController', 'class')
            controller = controller_cls.get_controller(target_obj)
            default_store = 'ik_retargeter_controller'
        else:
            raise RuntimeError(f'Unsupported animation controller kind: {row.get("kind")}')
        store_as = str(row.get('store_as', default_store)).strip() or default_store
        state['vars'][store_as] = controller
        return {
            'op': op_name,
            'kind': kind,
            'target': _describe_unreal_object(target_obj),
            'store_as': store_as,
        }, controller

    if op_name == 'call_method':
        target_obj = _resolve_animation_target(row.get('target'), state)
        method_name = str(row.get('method', '')).strip()
        if not method_name:
            raise RuntimeError('animation call_method requires method')
        method = getattr(target_obj, method_name, None)
        if not callable(method):
            if bool(row.get('allow_missing', False)):
                return {
                    'op': op_name,
                    'target': _describe_unreal_object(target_obj),
                    'method': method_name,
                    'skipped': True,
                }, None
            raise RuntimeError(f'Animation target does not expose method "{method_name}"')
        args = _resolve_animation_value(row.get('args', []), state)
        kwargs = _resolve_animation_value(row.get('kwargs', {}), state)
        if not isinstance(args, list):
            raise RuntimeError('animation call_method args must resolve to a list')
        if not isinstance(kwargs, dict):
            raise RuntimeError('animation call_method kwargs must resolve to an object')
        result = method(*args, **kwargs)
        store_as = str(row.get('store_as', '')).strip()
        if store_as:
            state['vars'][store_as] = result
        return {
            'op': op_name,
            'target': _describe_unreal_object(target_obj),
            'method': method_name,
            'store_as': store_as,
            'result': _serialize_unreal_value(result),
        }, result

    if op_name == 'call_static':
        class_name = str(row.get('class_name') or row.get('class') or '').strip()
        method_name = str(row.get('method', '')).strip()
        if not class_name or not method_name:
            raise RuntimeError('animation call_static requires class_name and method')
        static_target = _resolve_unreal_symbol(class_name, 'class')
        method = getattr(static_target, method_name, None)
        if not callable(method):
            if bool(row.get('allow_missing', False)):
                return {
                    'op': op_name,
                    'class_name': class_name,
                    'method': method_name,
                    'skipped': True,
                }, None
            raise RuntimeError(f'Animation class "{class_name}" does not expose method "{method_name}"')
        args = _resolve_animation_value(row.get('args', []), state)
        kwargs = _resolve_animation_value(row.get('kwargs', {}), state)
        if not isinstance(args, list):
            raise RuntimeError('animation call_static args must resolve to a list')
        if not isinstance(kwargs, dict):
            raise RuntimeError('animation call_static kwargs must resolve to an object')
        result = method(*args, **kwargs)
        store_as = str(row.get('store_as', '')).strip()
        if store_as:
            state['vars'][store_as] = result
        return {
            'op': op_name,
            'class_name': class_name,
            'method': method_name,
            'store_as': store_as,
            'result': _serialize_unreal_value(result),
        }, result

    if op_name in ('author_control_rig_animation', 'control_rig_animation', 'bake_control_rig_animation'):
        target_obj = _resolve_animation_target(row.get('target'), state)
        resolved_config = _resolve_animation_value(row, state)
        report = _author_animation_with_control_rig(target_obj, state.get('asset_path', ''), resolved_config)
        return report, target_obj

    if op_name == 'save_asset':
        target_obj = _resolve_animation_target(row.get('target'), state)
        save_asset(target_obj)
        return {
            'op': op_name,
            'target': _describe_unreal_object(target_obj),
        }, target_obj

    raise RuntimeError(f'Unsupported animation_authoring op: {op_name}')


def apply_animation_authoring(asset, rows: Any, asset_path: str = ''):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('animation_authoring requires a list')

    state = {
        'asset': asset,
        'asset_path': asset_path,
        'vars': {'asset': asset},
        'last_result': None,
    }
    reports = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise RuntimeError('animation_authoring step must be an object')
        details, result = _run_animation_authoring_step(row, state)
        state['last_result'] = result
        report = {'index': index}
        report.update(details)
        reports.append(report)
    return reports


def batch_set_editor_properties(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('batch_set_editor_properties requires a list')

    changed_assets = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('batch_set_editor_properties row must be an object')
        asset_path = str(row.get('asset_path', '')).strip()
        if not asset_path:
            raise RuntimeError('batch_set_editor_properties row requires asset_path')
        asset = load_asset(asset_path)
        if asset is None:
            raise RuntimeError(f'Failed to load batch target asset: {asset_path}')
        set_editor_properties(asset, row.get('set_editor_properties', {}))
        owner_asset = None
        owner_path = ''
        if ':' in asset_path:
            object_path = asset_path.split(':', 1)[0]
            if '.Default__' in object_path:
                owner_path = object_path.split('.Default__', 1)[0]
            elif '.' in object_path:
                owner_path = object_path.split('.', 1)[0]
            if owner_path:
                owner_asset = load_asset(owner_path)
        if owner_asset is not None:
            save_asset(owner_asset)
        else:
            save_asset(asset)
        changed_assets.append(asset_path)
    return changed_assets


def _normalize_object_path(asset_path: str) -> str:
    clean_path = asset_path.split(':', 1)[0].strip()
    if '.' in clean_path:
        return clean_path
    package_path, asset_name = split_asset_path(clean_path)
    return f'{package_path}/{asset_name}.{asset_name}'


def _infer_pose_source_animation_path(pose_asset_path: str) -> str:
    object_path = _normalize_object_path(pose_asset_path)
    package_object = object_path.split('.', 1)[0]
    package_path, asset_name = split_asset_path(package_object)
    if asset_name.endswith('_pose'):
        anim_asset_name = f'{asset_name[:-5]}_anim'
    else:
        anim_asset_name = asset_name.replace('_pose_', '_anim_')
    if anim_asset_name == asset_name:
        raise RuntimeError(
            f'batch_refresh_pose_assets requires source_animation_asset_path when no "_pose" pattern is present: {pose_asset_path}'
        )
    return f'{package_path}/{anim_asset_name}.{anim_asset_name}'


def batch_refresh_pose_assets(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('batch_refresh_pose_assets requires a list')

    refreshed_assets = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('batch_refresh_pose_assets row must be an object')

        pose_asset_path = str(row.get('asset_path', '')).strip()
        if not pose_asset_path:
            raise RuntimeError('batch_refresh_pose_assets row requires asset_path')

        source_animation_asset_path = str(row.get('source_animation_asset_path', '')).strip()
        if not source_animation_asset_path:
            source_animation_asset_path = _infer_pose_source_animation_path(pose_asset_path)

        pose_asset = load_asset(pose_asset_path)
        if pose_asset is None:
            raise RuntimeError(f'Failed to load pose asset: {pose_asset_path}')

        source_animation = load_asset(source_animation_asset_path)
        if source_animation is None:
            raise RuntimeError(
                f'Failed to load source animation for pose refresh: {source_animation_asset_path}'
            )

        if not hasattr(pose_asset, 'update_pose_from_animation'):
            raise RuntimeError(
                f'Asset does not support update_pose_from_animation: {pose_asset_path}'
            )

        pose_asset.update_pose_from_animation(source_animation)

        if bool(row.get('save', True)):
            save_asset(pose_asset)

        refreshed_assets.append(
            {
                'asset_path': pose_asset_path,
                'source_animation_asset_path': source_animation_asset_path,
            }
        )

    return refreshed_assets


def patch_tag_asset_maps(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('patch_tag_asset_maps requires a list')

    changed_assets = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('patch_tag_asset_maps row must be an object')

        asset_path = str(row.get('asset_path', '')).strip()
        property_name = str(row.get('property', '')).strip()
        entries = row.get('entries', [])
        preserve_existing = bool(row.get('preserve_existing', True))

        if not asset_path:
            raise RuntimeError('patch_tag_asset_maps row requires asset_path')
        if not property_name:
            raise RuntimeError('patch_tag_asset_maps row requires property')
        if not isinstance(entries, list) or not entries:
            raise RuntimeError('patch_tag_asset_maps row requires non-empty entries list')

        asset = load_asset(asset_path)
        if asset is None:
            raise RuntimeError(f'Failed to load map-patch target asset: {asset_path}')

        current_map = asset.get_editor_property(property_name)
        if not preserve_existing:
            current_map = {}

        for entry in entries:
            if not isinstance(entry, dict):
                raise RuntimeError('patch_tag_asset_maps entry must be an object')

            tag_name = str(entry.get('tag', '')).strip()
            if not tag_name:
                raise RuntimeError('patch_tag_asset_maps entry requires non-empty tag')

            tag_value = resolve_property_value({'__type': 'tag', 'tag': tag_name})

            if 'value' in entry:
                value = resolve_property_value(entry.get('value'))
            elif 'asset_path' in entry:
                value = resolve_property_value({'__type': 'asset', 'asset_path': entry.get('asset_path')})
            elif 'class_path' in entry:
                value = resolve_property_value({'__type': 'class', 'class_path': entry.get('class_path')})
            else:
                raise RuntimeError(
                    'patch_tag_asset_maps entry requires one of: value, asset_path, class_path'
                )

            current_map[tag_value] = value

        asset.set_editor_property(property_name, current_map)
        save_asset(asset)
        changed_assets.append(asset_path)

    return changed_assets


def patch_world_settings(rows: Any):
    ue = require_unreal()
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('patch_world_settings requires a list')

    changed_maps = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('patch_world_settings row must be an object')

        map_path = str(row.get('map_path') or row.get('asset_path') or '').strip()
        if not map_path:
            raise RuntimeError('patch_world_settings row requires map_path')

        set_props = row.get('set_editor_properties', {})
        if not isinstance(set_props, dict):
            raise RuntimeError('patch_world_settings set_editor_properties must be an object')

        world = ue.EditorLoadingAndSavingUtils.load_map(map_path)
        if not world:
            raise RuntimeError(f'Failed to load map for world-settings patch: {map_path}')

        world_settings = world.get_world_settings()
        if world_settings is None:
            raise RuntimeError(f'Map world settings unavailable: {map_path}')

        set_editor_properties(world_settings, set_props)

        if not ue.EditorLoadingAndSavingUtils.save_dirty_packages(True, True):
            raise RuntimeError(f'Failed to save dirty packages after world-settings patch: {map_path}')

        changed_maps.append(map_path)

    return changed_maps


def ensure_assets(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('ensure_assets requires a list')

    ensured_assets = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('ensure_assets row must be an object')

        asset_path = str(row.get('asset_path', '')).strip()
        class_hint = str(row.get('class_hint', '')).strip()
        create_if_missing = bool(row.get('create_if_missing', True))
        if not asset_path:
            raise RuntimeError('ensure_assets row requires asset_path')
        if not class_hint:
            raise RuntimeError('ensure_assets row requires class_hint')

        target = {
            'asset_path': asset_path,
            'class_hint': class_hint,
            'create_if_missing': create_if_missing,
        }
        strategy = {
            'create_strategy': row.get('create_strategy', 'factory_or_template'),
            'factory_hint': row.get('factory_hint', ''),
            'parent_class': row.get('parent_class', ''),
            'asset_class': row.get('asset_class', class_hint),
            'template_asset_path': row.get('template_asset_path', ''),
        }

        asset, _ = load_or_prepare_asset(target, strategy, row)
        set_editor_properties(asset, row.get('set_editor_properties', {}))
        try:
            class_name = str(asset.get_class().get_name()).lower()
        except Exception:
            class_name = ''
        if 'blueprint' in class_name:
            try:
                compile_blueprint(asset)
            except Exception:
                pass
        save_asset(asset)
        ensured_assets.append(asset_path)

    return ensured_assets


def find_asset_referencers(asset_path: str):
    ue = require_unreal()
    referencers = []
    try:
        raw_refs = ue.EditorAssetLibrary.find_package_referencers_for_asset(asset_path, False)
    except TypeError:
        raw_refs = ue.EditorAssetLibrary.find_package_referencers_for_asset(asset_path)
    except Exception:
        raw_refs = []

    for ref in raw_refs or []:
        ref_path = str(ref).strip()
        if not ref_path:
            continue
        if ref_path == asset_path:
            continue
        referencers.append(ref_path)
    return referencers


def scan_asset_referencers(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('scan_asset_referencers requires a list')

    reports = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('scan_asset_referencers row must be an object')

        asset_path = str(row.get('asset_path', '')).strip()
        if not asset_path:
            raise RuntimeError('scan_asset_referencers row requires asset_path')

        exists = bool(asset_exists(asset_path))
        referencers = find_asset_referencers(asset_path) if exists else []
        reports.append(
            {
                'asset_path': asset_path,
                'exists': exists,
                'referencers': referencers,
                'referencer_count': len(referencers),
            }
        )
    return reports


def _asset_registry():
    ue = require_unreal()
    return ue.AssetRegistryHelpers.get_asset_registry()


def _resolve_repo_file_path(path_text: str) -> Path:
    raw_path = Path(str(path_text or '').strip())
    if raw_path.is_absolute():
        return raw_path
    return (PROJECT_ROOT / raw_path).resolve()


def _coerce_package_path(path_text: str) -> str:
    path = str(path_text or '').strip()
    if not path:
        return ''
    clean_path = path.split('.', 1)[0]
    if clean_path.startswith('/Game') or clean_path.startswith('/Script') or clean_path.startswith('/Engine'):
        if '.' in clean_path:
            clean_path = clean_path.split('.', 1)[0]
        if '/' in clean_path:
            return clean_path.rsplit('/', 1)[0] if clean_path.count('/') > 1 else clean_path
    return clean_path


def _resolve_asset_class_name(asset_data: Any) -> str:
    class_path = getattr(asset_data, 'asset_class_path', None)
    if class_path is not None:
        asset_name = getattr(class_path, 'asset_name', None)
        if asset_name:
            return str(asset_name)
        try:
            return str(class_path)
        except Exception:
            pass

    asset_class = getattr(asset_data, 'asset_class', None)
    if asset_class is not None:
        try:
            return str(asset_class)
        except Exception:
            pass

    return ''


def _resolve_asset_object_path(asset_data: Any) -> str:
    for attr_name in ('object_path_string', 'object_path'):
        raw_value = getattr(asset_data, attr_name, None)
        if raw_value:
            return str(raw_value)

    try:
        soft_path = asset_data.get_soft_object_path()
        if soft_path:
            return str(soft_path)
    except Exception:
        pass

    package_name = str(getattr(asset_data, 'package_name', '') or '')
    asset_name = str(getattr(asset_data, 'asset_name', '') or '')
    if package_name and asset_name:
        return f'{package_name}.{asset_name}'
    return package_name


def _is_valid_asset_data(asset_data: Any) -> bool:
    if asset_data is None:
        return False
    try:
        return bool(require_unreal().AssetRegistryHelpers.is_valid(asset_data))
    except Exception:
        return bool(_resolve_asset_object_path(asset_data) and _resolve_asset_class_name(asset_data))


def _serialize_unreal_value(value: Any, depth: int = 0):
    if depth > 4:
        return str(value)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple, set)):
        return [_serialize_unreal_value(item, depth + 1) for item in value]
    mapping_items = None
    if isinstance(value, dict):
        mapping_items = list(value.items())
    else:
        items_method = getattr(value, 'items', None)
        if callable(items_method):
            try:
                mapping_items = list(items_method())
            except Exception:
                mapping_items = None
        if mapping_items is None:
            keys_method = getattr(value, 'keys', None)
            if callable(keys_method):
                try:
                    mapping_items = [(key, value[key]) for key in keys_method()]
                except Exception:
                    mapping_items = None
    if mapping_items is not None:
        serialized_map = {}
        for key, item in mapping_items:
            serialized_key = _serialize_unreal_value(key, depth + 1)
            if isinstance(serialized_key, str):
                key_text = serialized_key
            elif isinstance(serialized_key, (bool, int, float)) or serialized_key is None:
                key_text = str(serialized_key)
            else:
                key_text = json.dumps(serialized_key, ensure_ascii=False, sort_keys=True)
            serialized_map[key_text] = _serialize_unreal_value(item, depth + 1)
        return serialized_map

    try:
        if hasattr(value, 'get_path_name'):
            class_name = ''
            try:
                class_name = value.get_class().get_name()
            except Exception:
                class_name = ''
            return {
                'object_path': value.get_path_name(),
                'class': class_name,
            }
    except Exception:
        pass

    for method_name in ('to_string', 'export_text', 'get_editor_property'):
        try:
            if method_name == 'get_editor_property':
                continue
            method = getattr(value, method_name, None)
            if callable(method):
                text_value = method()
                if isinstance(text_value, str):
                    return text_value
        except Exception:
            pass

    try:
        return str(value)
    except Exception:
        return '<unserializable>'


def _try_get_editor_property(obj: Any, property_name: str):
    if obj is None:
        return None
    try:
        return obj.get_editor_property(property_name)
    except Exception:
        try:
            return getattr(obj, property_name)
        except Exception:
            return None


def _describe_widget_slot(slot: Any):
    if slot is None:
        return {}

    slot_row = {
        'class': '',
        'properties': {},
    }
    try:
        slot_row['class'] = slot.get_class().get_name()
    except Exception:
        slot_row['class'] = type(slot).__name__

    for property_name in (
        'padding',
        'horizontal_alignment',
        'vertical_alignment',
        'position',
        'size',
        'auto_size',
        'z_order',
        'fill_width',
        'fill_height',
    ):
        property_value = _try_get_editor_property(slot, property_name)
        if property_value is not None:
            slot_row['properties'][property_name] = _serialize_unreal_value(property_value)

    layout_data = _try_get_editor_property(slot, 'layout_data')
    if layout_data is not None:
        layout_row = {}
        for property_name in ('offsets', 'anchors', 'alignment'):
            property_value = _try_get_editor_property(layout_data, property_name)
            if property_value is not None:
                layout_row[property_name] = _serialize_unreal_value(property_value)
        if layout_row:
            slot_row['properties']['layout_data'] = layout_row

    return slot_row


def _describe_widget_tree(widget_blueprint: Any):
    widget_tree = _resolve_widget_tree(widget_blueprint)
    if widget_tree is None:
        helper_class_name = str(os.environ.get('UE_PYTHON_EDITOR_WIDGET_HELPER_CLASS', '')).strip()
        helper_class = getattr(require_unreal(), helper_class_name, None) if helper_class_name else None
        if helper_class is not None:
            try:
                helper_report_json = helper_class.get_widget_blueprint_source_tree_json(widget_blueprint)
                helper_report = json.loads(str(helper_report_json)) if helper_report_json else None
                if isinstance(helper_report, dict):
                    return helper_report
            except Exception as exc:
                return {
                    'root_resolution': 'unavailable',
                    'surface_status': 'lookup_only_no_root',
                    'widget_count': 0,
                    'widgets': [],
                    'error': f'Widget helper report failed: {exc}',
                }
        return {
            'root_resolution': 'unavailable',
            'surface_status': 'lookup_only_no_root',
            'widget_count': 0,
            'widgets': [],
        }

    root_widget = None
    for property_name in ('root_widget', 'RootWidget'):
        root_widget = _try_get_editor_property(widget_tree, property_name)
        if root_widget is not None:
            break
    if root_widget is None:
        return {
            'root_resolution': 'resolved',
            'surface_status': 'missing_root_widget',
            'widget_count': 0,
            'widgets': [],
        }

    widget_rows = []
    visited_paths = set()

    def visit_widget(widget: Any, parent_name: str, depth: int) -> None:
        if widget is None:
            return

        try:
            widget_path = str(widget.get_path_name())
        except Exception:
            widget_path = f'{id(widget)}'
        if widget_path in visited_paths:
            return
        visited_paths.add(widget_path)

        try:
            widget_name = str(widget.get_name())
        except Exception:
            widget_name = ''
        try:
            widget_class = str(widget.get_class().get_name())
        except Exception:
            widget_class = type(widget).__name__

        widget_row = {
            'name': widget_name,
            'class': widget_class,
            'parent': parent_name,
            'depth': depth,
        }

        slot_row = _describe_widget_slot(_try_get_editor_property(widget, 'slot'))
        if slot_row:
            widget_row['slot'] = slot_row

        widget_properties = {}
        for property_name in (
            'visibility',
            'is_enabled',
            'render_opacity',
            'text',
            'auto_wrap_text',
            'wrap_text_at',
        ):
            property_value = _try_get_editor_property(widget, property_name)
            if property_value is not None:
                widget_properties[property_name] = _serialize_unreal_value(property_value)
        if widget_properties:
            widget_row['properties'] = widget_properties

        widget_rows.append(widget_row)

        try:
            child_count = int(widget.get_children_count())
        except Exception:
            child_count = 0
        for child_index in range(child_count):
            try:
                child_widget = widget.get_child_at(child_index)
            except Exception:
                child_widget = None
            visit_widget(child_widget, widget_name, depth + 1)

    visit_widget(root_widget, '', 0)
    return {
        'root_resolution': 'resolved',
        'surface_status': 'ready',
        'root_widget': widget_rows[0] if widget_rows else {},
        'widget_count': len(widget_rows),
        'widgets': widget_rows,
    }


def _extract_asset_registry_tags(asset_data: Any, requested_tags: Any):
    if not requested_tags:
        return {}
    requested = requested_tags
    if isinstance(requested, str):
        requested = [requested]
    if not isinstance(requested, list):
        raise RuntimeError('asset report include_asset_registry_tags must be a string or list')

    include_all = any(str(tag).strip() == '*' for tag in requested)
    requested_names = {str(tag).strip() for tag in requested if str(tag).strip() and str(tag).strip() != '*'}
    extracted = {}

    raw_tags = None
    try:
        raw_tags = asset_data.tags_and_values
    except Exception:
        raw_tags = None

    tag_items = []
    if raw_tags is not None:
        try:
            tag_items = list(raw_tags.items())
        except Exception:
            try:
                for key in raw_tags.keys():
                    tag_items.append((key, raw_tags[key]))
            except Exception:
                tag_items = []

    for key, value in tag_items:
        key_name = str(key)
        if include_all or key_name in requested_names:
            extracted[key_name] = _serialize_unreal_value(value)

    return extracted


def _collect_dependencies_for_asset(asset_path: str):
    ue = require_unreal()
    registry = _asset_registry()
    package_name = asset_path.split('.', 1)[0]
    options = ue.AssetRegistryDependencyOptions(
        include_hard_package_references=True,
        include_soft_package_references=True,
        include_searchable_names=False,
        include_soft_management_references=True,
        include_hard_management_references=True,
    )
    try:
        deps = registry.get_dependencies(package_name, options)
    except TypeError:
        deps = registry.get_dependencies(package_name)
    except Exception:
        deps = []
    return [str(dep) for dep in deps or [] if str(dep)]


def _collect_report_assets(report: Dict[str, Any]):
    ue = require_unreal()
    registry = _asset_registry()
    asset_paths_mode = str(report.get('asset_paths_mode', 'union')).strip().lower() or 'union'
    if asset_paths_mode not in {'union', 'exact'}:
        raise RuntimeError("asset report asset_paths_mode must be 'union' or 'exact'")

    explicit_asset_paths = report.get('asset_paths', [])
    if isinstance(explicit_asset_paths, str):
        explicit_asset_paths = [explicit_asset_paths]
    if explicit_asset_paths and not isinstance(explicit_asset_paths, list):
        raise RuntimeError('asset report asset_paths must be a list or string')
    explicit_asset_paths = [str(path).strip() for path in explicit_asset_paths if str(path).strip()]
    if asset_paths_mode == 'exact' and not explicit_asset_paths:
        raise RuntimeError("asset report asset_paths_mode 'exact' requires a non-empty asset_paths list")

    package_paths = report.get('package_paths', ['/Game'])
    if isinstance(package_paths, str):
        package_paths = [package_paths]
    if asset_paths_mode == 'union' and (not isinstance(package_paths, list) or not package_paths):
        raise RuntimeError('asset report package_paths must be a non-empty list or string')
    if asset_paths_mode == 'exact':
        package_paths = []

    recursive = bool(report.get('recursive', True))
    rows_by_object_path = {}

    for package_path in package_paths:
        clean_package_path = str(package_path).strip()
        if not clean_package_path:
            continue
        try:
            asset_data_rows = registry.get_assets_by_path(clean_package_path, recursive=recursive)
        except TypeError:
            asset_data_rows = registry.get_assets_by_path(clean_package_path, recursive)
        for asset_data in asset_data_rows or []:
            rows_by_object_path[_resolve_asset_object_path(asset_data)] = asset_data

    unresolved_asset_paths = []
    for clean_asset_path in explicit_asset_paths:
        package_name = clean_asset_path.split('.', 1)[0]
        asset_name = package_name.rsplit('/', 1)[-1]
        canonical_object_path = f'{package_name}.{asset_name}'
        candidate_paths = (
            [clean_asset_path, canonical_object_path]
            if '.' in clean_asset_path
            else [canonical_object_path]
        )

        asset_data = None
        for candidate_path in candidate_paths:
            try:
                soft_object_path = ue.SoftObjectPath(candidate_path)
                asset_data = registry.get_asset_by_object_path(soft_object_path)
            except TypeError:
                try:
                    asset_data = registry.get_asset_by_object_path(candidate_path)
                except Exception:
                    asset_data = None
            except Exception:
                asset_data = None
            if _is_valid_asset_data(asset_data):
                break

        if _is_valid_asset_data(asset_data):
            rows_by_object_path[_resolve_asset_object_path(asset_data)] = asset_data
        elif asset_paths_mode == 'exact':
            unresolved_asset_paths.append(clean_asset_path)

    if unresolved_asset_paths:
        raise RuntimeError(
            'asset report exact asset_paths could not be resolved: '
            + ', '.join(unresolved_asset_paths)
        )

    return list(rows_by_object_path.values())


def generate_asset_reports(rows: Any):
    if rows is None:
        return []
    if not isinstance(rows, list) or not rows:
        raise RuntimeError('generate_asset_reports requires a non-empty list')

    outputs = []
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('generate_asset_reports row must be an object')

        report_id = str(row.get('report_id', '')).strip() or 'asset_report'
        output_file = str(row.get('output_file', '')).strip()
        if not output_file:
            raise RuntimeError(f'asset report {report_id} requires output_file')

        class_names = row.get('class_names', [])
        if isinstance(class_names, str):
            class_names = [class_names]
        if class_names and not isinstance(class_names, list):
            raise RuntimeError(f'asset report {report_id} class_names must be a list or string')
        normalized_class_names = {_normalize_name(name) for name in class_names if str(name).strip()}

        package_prefixes = row.get('package_path_prefixes', [])
        if isinstance(package_prefixes, str):
            package_prefixes = [package_prefixes]
        normalized_package_prefixes = [str(prefix).strip() for prefix in package_prefixes if str(prefix).strip()]

        name_contains = row.get('name_contains', [])
        if isinstance(name_contains, str):
            name_contains = [name_contains]
        normalized_name_contains = [str(value).strip().lower() for value in name_contains if str(value).strip()]

        include_referencers = bool(row.get('include_referencers', False))
        include_dependencies = bool(row.get('include_dependencies', False))
        include_widget_tree = bool(row.get('include_widget_tree', False))
        include_properties = row.get('include_properties', [])
        if isinstance(include_properties, str):
            include_properties = [include_properties]
        if include_properties and not isinstance(include_properties, list):
            raise RuntimeError(f'asset report {report_id} include_properties must be a list or string')
        include_properties = [str(prop).strip() for prop in include_properties if str(prop).strip()]

        include_properties_by_class = row.get('include_properties_by_class', {})
        normalized_include_properties_by_class = {}
        if include_properties_by_class:
            if not isinstance(include_properties_by_class, dict):
                raise RuntimeError(f'asset report {report_id} include_properties_by_class must be an object')
            for class_name, property_names in include_properties_by_class.items():
                normalized_class_name = _normalize_name(str(class_name))
                if not normalized_class_name:
                    raise RuntimeError(
                        f'asset report {report_id} include_properties_by_class requires non-empty class names'
                    )
                if isinstance(property_names, str):
                    property_names = [property_names]
                if property_names and not isinstance(property_names, list):
                    raise RuntimeError(
                        f'asset report {report_id} include_properties_by_class[{class_name}] must be a list or string'
                    )
                normalized_include_properties_by_class[normalized_class_name] = [
                    str(prop).strip() for prop in property_names if str(prop).strip()
                ]

        max_assets = int(row.get('max_assets', 0) or 0)
        matched_assets = []
        class_counts = {}
        package_counts = {}
        top_level_counts = {}

        for asset_data in _collect_report_assets(row):
            asset_class = _resolve_asset_class_name(asset_data)
            normalized_class = _normalize_name(asset_class)
            object_path = _resolve_asset_object_path(asset_data)
            package_name = str(getattr(asset_data, 'package_name', '') or '')
            package_path = str(getattr(asset_data, 'package_path', '') or '')
            asset_name = str(getattr(asset_data, 'asset_name', '') or '')

            if normalized_class_names and normalized_class not in normalized_class_names:
                continue
            if normalized_package_prefixes and not any(package_path.startswith(prefix) for prefix in normalized_package_prefixes):
                continue
            if normalized_name_contains:
                name_haystack = f'{asset_name} {object_path}'.lower()
                if not all(term in name_haystack for term in normalized_name_contains):
                    continue

            asset_row = {
                'asset_name': asset_name,
                'asset_class': asset_class,
                'package_name': package_name,
                'package_path': package_path,
                'object_path': object_path,
                'on_disk': bool(getattr(asset_data, 'is_asset_loaded', False)) is False,
            }

            tags = _extract_asset_registry_tags(asset_data, row.get('include_asset_registry_tags', []))
            if tags:
                asset_row['asset_registry_tags'] = tags

            active_include_properties = include_properties
            if normalized_include_properties_by_class:
                active_include_properties = normalized_include_properties_by_class.get(
                    normalized_class,
                    include_properties,
                )

            if active_include_properties:
                loaded_asset = load_asset(object_path or package_name)
                properties = {}
                property_errors = {}
                if loaded_asset is not None:
                    for prop_name in active_include_properties:
                        key_name = str(prop_name).strip()
                        if not key_name:
                            continue
                        try:
                            prop_value = loaded_asset.get_editor_property(key_name)
                            properties[key_name] = _serialize_unreal_value(prop_value)
                        except Exception as exc:
                            property_errors[key_name] = str(exc)
                else:
                    property_errors['__load__'] = 'Failed to load asset'
                if properties:
                    asset_row['properties'] = properties
                if property_errors:
                    asset_row['property_errors'] = property_errors

            if include_widget_tree:
                loaded_asset = load_asset(object_path or package_name)
                if loaded_asset is not None:
                    asset_row['widget_tree'] = _describe_widget_tree(loaded_asset)
                else:
                    asset_row['widget_tree'] = {
                        'root_resolution': 'unavailable',
                        'surface_status': 'lookup_only_no_root',
                        'widget_count': 0,
                        'widgets': [],
                        'error': 'Failed to load asset',
                    }

            if include_referencers:
                referencers = find_asset_referencers(package_name)
                asset_row['referencers'] = referencers
                asset_row['referencer_count'] = len(referencers)

            if include_dependencies:
                dependencies = _collect_dependencies_for_asset(object_path or package_name)
                asset_row['dependencies'] = dependencies
                asset_row['dependency_count'] = len(dependencies)

            matched_assets.append(asset_row)
            class_counts[asset_class] = class_counts.get(asset_class, 0) + 1
            package_counts[package_path] = package_counts.get(package_path, 0) + 1

            if package_name.startswith('/'):
                top_level_parts = package_name.split('/')
                top_level_key = top_level_parts[1] if len(top_level_parts) > 1 else package_name
            else:
                top_level_key = package_name
            top_level_counts[top_level_key] = top_level_counts.get(top_level_key, 0) + 1

        matched_assets.sort(key=lambda item: item['object_path'])
        if max_assets > 0:
            matched_assets = matched_assets[:max_assets]

        output_path = _resolve_repo_file_path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        report_payload = {
            'report_id': report_id,
            'package_paths': row.get('package_paths', ['/Game']),
            'asset_paths': row.get('asset_paths', []),
            'asset_paths_mode': row.get('asset_paths_mode', 'union'),
            'class_names': class_names,
            'include_referencers': include_referencers,
            'include_dependencies': include_dependencies,
            'include_widget_tree': include_widget_tree,
            'include_properties': include_properties,
            'include_properties_by_class': include_properties_by_class,
            'matched_count': len(matched_assets),
            'summary': {
                'class_counts': class_counts,
                'package_counts': package_counts,
                'top_level_counts': top_level_counts,
            },
            'assets': matched_assets,
        }
        output_path.write_text(json.dumps(report_payload, ensure_ascii=False, indent=2), encoding='utf-8')
        outputs.append(
            {
                'report_id': report_id,
                'output_file': str(output_path),
                'matched_count': len(matched_assets),
            }
        )

    return outputs


def delete_assets(rows: Any):
    ue = require_unreal()
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise RuntimeError('delete_assets requires a list')

    deleted_rows = []
    any_deleted = False
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('delete_assets row must be an object')

        asset_path = str(row.get('asset_path', '')).strip()
        if not asset_path:
            raise RuntimeError('delete_assets row requires asset_path')

        allow_missing = bool(row.get('allow_missing', False))
        require_unreferenced = bool(row.get('require_unreferenced', True))

        exists = bool(asset_exists(asset_path))
        if not exists:
            if allow_missing:
                deleted_rows.append(
                    {
                        'asset_path': asset_path,
                        'exists_before': False,
                        'deleted': False,
                        'missing': True,
                        'referencers': [],
                    }
                )
                continue
            raise RuntimeError(f'delete_assets target does not exist: {asset_path}')

        referencers = find_asset_referencers(asset_path)
        if require_unreferenced and referencers:
            refs = ', '.join(referencers)
            raise RuntimeError(
                f'delete_assets blocked by referencers for {asset_path}: {refs}'
            )

        deleted = bool(ue.EditorAssetLibrary.delete_asset(asset_path))
        if not deleted:
            raise RuntimeError(f'EditorAssetLibrary.delete_asset failed: {asset_path}')

        any_deleted = True
        deleted_rows.append(
            {
                'asset_path': asset_path,
                'exists_before': True,
                'deleted': True,
                'missing': False,
                'referencers': referencers,
            }
        )

    if any_deleted:
        try:
            ue.SystemLibrary.collect_garbage()
        except Exception:
            pass

    return deleted_rows


def run_import(asset_path: str, source_file: str):
    ue = require_unreal()
    package_path, _ = split_asset_path(asset_path)
    source_path = Path(source_file).expanduser()
    if not source_path.is_absolute():
        source_path = (PROJECT_ROOT / source_path).resolve()
    if not source_path.exists():
        raise RuntimeError(f'Import source file not found: {source_path}')
    task = ue.AssetImportTask()
    task.set_editor_property('filename', str(source_path))
    task.set_editor_property('destination_path', package_path)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', True)
    get_asset_tools().import_asset_tasks([task])
    imported = task.get_editor_property('imported_object_paths')
    if imported:
        return load_asset(imported[0])
    return load_asset(asset_path)


def compile_blueprint(asset):
    ue = require_unreal()
    ue.BlueprintEditorLibrary.compile_blueprint(asset)


def create_blueprint_asset(target: Dict[str, Any], strategy: Dict[str, Any]):
    ue = require_unreal()
    asset_path = target['asset_path']
    if asset_exists(asset_path):
        return load_asset(asset_path), 'loaded'
    package_path, asset_name = split_asset_path(asset_path)
    make_dir(package_path)
    parent_class = strategy.get('parent_class', 'Object')
    try:
        bp = ue.BlueprintEditorLibrary.create_blueprint_asset_with_parent(
            asset_name,
            package_path,
            resolve_class(parent_class),
        )
    except TypeError:
        bp = create_asset(
            asset_path,
            target.get('class_hint') or 'Blueprint',
            'BlueprintFactory',
            parent_class,
        )
    return bp, 'created'


def _gather_blueprint_subobjects(blueprint):
    ue = require_unreal()
    subsys = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
    if subsys is None:
        raise RuntimeError('SubobjectDataSubsystem is unavailable')
    fn = ue.SubobjectDataBlueprintFunctionLibrary
    handles = subsys.k2_gather_subobject_data_for_blueprint(blueprint)

    by_name = {}
    root_handle = None
    for handle in handles:
        if not fn.is_handle_valid(handle):
            continue
        data = subsys.k2_find_subobject_data_from_handle(handle)
        if not data:
            continue

        obj = fn.get_associated_object(data)
        variable_name = fn.get_variable_name(data)
        display_name = fn.get_display_name(data)

        item = {
            'handle': handle,
            'data': data,
            'object': obj,
            'is_component': bool(fn.is_component(data)),
        }

        for raw_name in (variable_name, display_name):
            name = str(raw_name).strip() if raw_name else ''
            if name:
                by_name[name] = item

        if fn.is_root_component(data):
            root_handle = handle

    return subsys, fn, by_name, root_handle


def _ensure_blueprint_component(blueprint, name: str, component_class: str, parent_name: str = ''):
    ue = require_unreal()
    subsys, fn, by_name, root_handle = _gather_blueprint_subobjects(blueprint)
    existing = by_name.get(name)
    if existing is not None:
        return existing['object']

    parent_handle = root_handle
    if parent_name:
        parent = by_name.get(parent_name)
        if parent is None:
            raise RuntimeError(f'Blueprint component parent not found: {parent_name}')
        parent_handle = parent['handle']

    if parent_handle is None:
        raise RuntimeError(f'Blueprint root component not found for {blueprint.get_path_name()}')

    params = ue.AddNewSubobjectParams()
    params.blueprint_context = blueprint
    params.parent_handle = parent_handle
    params.new_class = resolve_class(component_class)
    handle, fail_reason = subsys.add_new_subobject(params)
    if not fn.is_handle_valid(handle):
        raise RuntimeError(f'add_new_subobject failed for {name}: {fail_reason}')

    subsys.rename_subobject(handle, name)
    try:
        subsys.rename_subobject_member_variable(blueprint, handle, name)
    except Exception:
        pass

    _, _, refreshed_by_name, _ = _gather_blueprint_subobjects(blueprint)
    created = refreshed_by_name.get(name)
    if created is None or created.get('object') is None:
        raise RuntimeError(f'Failed to resolve blueprint component after creation: {name}')
    return created['object']


def patch_blueprint_components(blueprint, rows: Any):
    if rows is None:
        return
    if not isinstance(rows, list):
        raise RuntimeError('components requires a list')

    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('components row must be an object')

        name = str(row.get('name', '')).strip()
        component_class = str(
            row.get('component_class')
            or row.get('class')
            or row.get('new_class')
            or ''
        ).strip()
        if not name or not component_class:
            raise RuntimeError('components row requires name and component_class')

        parent_name = str(row.get('parent', '')).strip()
        component = _ensure_blueprint_component(blueprint, name, component_class, parent_name)
        set_editor_properties(component, row.get('set_editor_properties', row.get('props', {})))


def create_widget_blueprint(target: Dict[str, Any], strategy: Dict[str, Any]):
    ue = require_unreal()
    asset_path = target['asset_path']
    if asset_exists(asset_path):
        return load_asset(asset_path), 'loaded'
    package_path, asset_name = split_asset_path(asset_path)
    make_dir(package_path)
    factory_cls = getattr(ue, strategy.get('factory_hint', 'WidgetBlueprintFactory'), ue.WidgetBlueprintFactory)
    factory = factory_cls()
    parent_class = strategy.get('parent_class', '')
    if parent_class:
        try:
            factory.set_editor_property('parent_class', resolve_class(parent_class))
        except Exception:
            pass
    return get_asset_tools().create_asset(asset_name, package_path, ue.WidgetBlueprint, factory), 'created'


def _try_set_widget_variable(widget: Any, enabled: bool = True):
    if not enabled:
        return
    for prop_name in ('is_variable', 'b_is_variable', 'bIsVariable'):
        try:
            widget.set_editor_property(prop_name, bool(enabled))
            return
        except Exception:
            continue


def _is_english_widget_name(name: str) -> bool:
    return bool(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', str(name)))


def _ensure_english_widget_name(name: str, field_name: str):
    if not _is_english_widget_name(name):
        raise RuntimeError(f'Non-english widget object name blocked by guard at {field_name}: {name}')


def _merge_root_layout_bridge(tree: Dict[str, Any], bridge: Dict[str, Any]) -> Dict[str, Any]:
    merged_tree = dict(tree or {})
    if not isinstance(bridge, dict) or not bool(bridge.get('enabled', False)):
        return merged_tree

    root_name = str(bridge.get('root_name', 'RootCanvas')).strip() or 'RootCanvas'
    root_widget_class = str(bridge.get('root_widget_class', 'CanvasPanel')).strip() or 'CanvasPanel'
    container_widget_class = str(
        bridge.get('container_widget_class', 'CommonActivatableWidgetStack')
    ).strip() or 'CommonActivatableWidgetStack'
    container_parent = str(bridge.get('container_parent', root_name)).strip() or root_name

    default_container_names = [
        'GameLayerContainer',
        'MenuLayerContainer',
        'ModalLayerContainer',
        'OverlayLayerContainer',
        'DebugLayerContainer',
    ]

    raw_container_names = bridge.get('container_names', default_container_names)
    if not isinstance(raw_container_names, list) or not raw_container_names:
        container_names = default_container_names
    else:
        container_names = [str(name).strip() for name in raw_container_names if str(name).strip()]
        if not container_names:
            container_names = default_container_names

    ensure_variables = bool(bridge.get('ensure_variables', True))
    container_props = bridge.get('container_props', {})
    if not isinstance(container_props, dict):
        container_props = {}

    root = merged_tree.get('root')
    if not isinstance(root, dict) or not root:
        root = {
            'name': root_name,
            'widget_class': root_widget_class,
            'props': {},
            'is_variable': False,
        }
    else:
        root.setdefault('name', root_name)
        root.setdefault('widget_class', root_widget_class)
        root.setdefault('props', {})
        root.setdefault('is_variable', False)
    merged_tree['root'] = root

    children = merged_tree.get('children')
    if not isinstance(children, list):
        children = []

    existing_by_name = {}
    for child in children:
        if not isinstance(child, dict):
            continue
        child_name = str(child.get('name', '')).strip()
        if child_name:
            existing_by_name[child_name] = child

    for container_name in container_names:
        existing = existing_by_name.get(container_name)
        if existing is None:
            children.append(
                {
                    'name': container_name,
                    'widget_class': container_widget_class,
                    'parent': container_parent,
                    'props': dict(container_props),
                    'is_variable': ensure_variables,
                }
            )
            continue

        existing.setdefault('widget_class', container_widget_class)
        existing.setdefault('parent', container_parent)
        existing.setdefault('props', dict(container_props))
        existing.setdefault('is_variable', ensure_variables)

    merged_tree['children'] = children
    return merged_tree


def _merge_page_widget_bridge(tree: Dict[str, Any], bridge: Dict[str, Any]) -> Dict[str, Any]:
    merged_tree = dict(tree or {})
    if not isinstance(bridge, dict) or not bool(bridge.get('enabled', False)):
        return merged_tree

    root_name = str(bridge.get('root_name', 'RootCanvas')).strip() or 'RootCanvas'
    root_widget_class = str(bridge.get('root_widget_class', 'CanvasPanel')).strip() or 'CanvasPanel'
    ensure_variables = bool(bridge.get('ensure_variables', True))

    content_name = str(bridge.get('content_name', 'ContentRoot')).strip() or 'ContentRoot'
    content_widget_class = str(bridge.get('content_widget_class', 'VerticalBox')).strip() or 'VerticalBox'
    content_parent = str(bridge.get('content_parent', root_name)).strip() or root_name
    content_enabled = bool(bridge.get('ensure_content_root', True))
    content_props = bridge.get('content_props', {})
    if not isinstance(content_props, dict):
        content_props = {}

    action_name = str(bridge.get('action_name', 'ActionRow')).strip() or 'ActionRow'
    action_widget_class = str(bridge.get('action_widget_class', 'HorizontalBox')).strip() or 'HorizontalBox'
    action_parent = str(bridge.get('action_parent', root_name)).strip() or root_name
    action_enabled = bool(bridge.get('ensure_action_row', False))
    action_props = bridge.get('action_props', {})
    if not isinstance(action_props, dict):
        action_props = {}

    root = merged_tree.get('root')
    if not isinstance(root, dict) or not root:
        root = {
            'name': root_name,
            'widget_class': root_widget_class,
            'props': {},
            'is_variable': False,
        }
    else:
        root.setdefault('name', root_name)
        root.setdefault('widget_class', root_widget_class)
        root.setdefault('props', {})
        root.setdefault('is_variable', False)
    merged_tree['root'] = root

    children = merged_tree.get('children')
    if not isinstance(children, list):
        children = []

    existing_by_name = {}
    for child in children:
        if not isinstance(child, dict):
            continue
        child_name = str(child.get('name', '')).strip()
        if child_name:
            existing_by_name[child_name] = child

    def _ensure_child(
        name: str,
        widget_class: str,
        parent: str,
        props: Dict[str, Any],
        enabled: bool,
    ):
        if not enabled:
            return
        existing = existing_by_name.get(name)
        if existing is None:
            children.append(
                {
                    'name': name,
                    'widget_class': widget_class,
                    'parent': parent,
                    'props': dict(props),
                    'is_variable': ensure_variables,
                }
            )
            return
        existing.setdefault('widget_class', widget_class)
        existing.setdefault('parent', parent)
        existing.setdefault('props', dict(props))
        existing.setdefault('is_variable', ensure_variables)

    _ensure_child(content_name, content_widget_class, content_parent, content_props, content_enabled)
    _ensure_child(action_name, action_widget_class, action_parent, action_props, action_enabled)

    extra_widgets = bridge.get('named_widgets', [])
    if isinstance(extra_widgets, list):
        for row in extra_widgets:
            if not isinstance(row, dict):
                continue
            child_name = str(row.get('name', '')).strip()
            child_class = str(row.get('widget_class', '')).strip()
            if not child_name or not child_class:
                continue
            child_parent = str(row.get('parent', content_name)).strip() or content_name
            child_props = row.get('props', {})
            if not isinstance(child_props, dict):
                child_props = {}
            child_variable = bool(row.get('is_variable', ensure_variables))

            existing = existing_by_name.get(child_name)
            if existing is None:
                children.append(
                    {
                        'name': child_name,
                        'widget_class': child_class,
                        'parent': child_parent,
                        'props': dict(child_props),
                        'is_variable': child_variable,
                    }
                )
                continue
            existing.setdefault('widget_class', child_class)
            existing.setdefault('parent', child_parent)
            existing.setdefault('props', dict(child_props))
            existing.setdefault('is_variable', child_variable)

    merged_tree['children'] = children
    return merged_tree


def _collect_widget_root_name_candidates(tree: Dict[str, Any], params: Dict[str, Any]) -> list[str]:
    candidates: list[str] = []

    def _push(name: Any):
        name_str = str(name).strip()
        if not name_str:
            return
        if name_str in candidates:
            return
        candidates.append(name_str)

    if isinstance(tree, dict):
        root = tree.get('root')
        if isinstance(root, dict):
            _push(root.get('name'))

    for bridge_key in ('root_layout_bridge', 'page_widget_bridge'):
        bridge = params.get(bridge_key, {})
        if isinstance(bridge, dict):
            _push(bridge.get('root_name'))

    fallback = params.get('widget_tree_add_fallback', {})
    if isinstance(fallback, dict):
        raw_candidates = fallback.get('existing_root_name_candidates', [])
        if isinstance(raw_candidates, list):
            for item in raw_candidates:
                _push(item)

    _push('RootCanvas')
    _push('Root')
    return candidates


def _resolve_existing_root_widget_name(widget_blueprint, tree: Dict[str, Any], params: Dict[str, Any]) -> str:
    ue = require_unreal()
    for candidate in _collect_widget_root_name_candidates(tree, params):
        try:
            root_widget = ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, candidate)
        except Exception:
            root_widget = None
        if root_widget is not None:
            return candidate
    return ''


def _try_add_source_widget(widget_blueprint, widget_class, widget_name: str, parent_name: str):
    ue = require_unreal()
    try:
        widget = ue.EditorUtilityLibrary.add_source_widget(
            widget_blueprint,
            widget_class,
            widget_name,
            parent_name,
        )
        return widget, ''
    except Exception as exc:
        return None, str(exc)


def _move_source_widget_before(
    widget_blueprint,
    widget,
    widget_name: str,
    parent_name: str,
    before_name: str,
    slot_props: Dict[str, Any],
    reappend_rows: Any,
):
    if not before_name:
        return
    if not parent_name:
        raise RuntimeError(f'Widget "{widget_name}" insert_before requires a named parent')
    if not isinstance(slot_props, dict) or not slot_props:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before requires complete slot_props because moving recreates its panel slot'
        )

    ue = require_unreal()
    parent_widget = ue.EditorUtilityLibrary.find_source_widget_by_name(
        widget_blueprint,
        parent_name,
    )
    before_widget = ue.EditorUtilityLibrary.find_source_widget_by_name(
        widget_blueprint,
        before_name,
    )
    if parent_widget is None:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before parent not found: {parent_name}'
        )
    if before_widget is None:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before target not found: {before_name}'
        )

    try:
        current_index = int(parent_widget.get_child_index(widget))
        before_index = int(parent_widget.get_child_index(before_widget))
    except Exception as exc:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before could not inspect parent order: {exc}'
        ) from exc
    if current_index < 0 or before_index < 0:
        raise RuntimeError(
            f'Widget "{widget_name}" and insert_before target "{before_name}" must share parent "{parent_name}"'
        )

    if current_index + 1 == before_index:
        return
    if not isinstance(reappend_rows, list) or not reappend_rows:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before requires insert_before_reappend because this UE Python runtime cannot insert panel children by index'
        )

    if current_index < before_index:
        try:
            if not bool(parent_widget.remove_child(widget)):
                raise RuntimeError('remove_child returned false')
            parent_widget.add_child(widget)
        except Exception as exc:
            raise RuntimeError(
                f'Widget "{widget_name}" insert_before could not normalize its position: {exc}'
            ) from exc

    try:
        before_index = int(parent_widget.get_child_index(before_widget))
        trailing_widgets = [
            parent_widget.get_child_at(index)
            for index in range(before_index, int(parent_widget.get_children_count()))
            if parent_widget.get_child_at(index) != widget
        ]
        trailing_names = [str(item.get_name()) for item in trailing_widgets]
    except Exception as exc:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before could not inspect trailing siblings: {exc}'
        ) from exc

    declared_names = [
        str(row.get('name', '')).strip()
        for row in reappend_rows
        if isinstance(row, dict)
    ]
    if trailing_names != declared_names:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before_reappend must exactly match trailing sibling order; '
            f'actual={trailing_names}, declared={declared_names}'
        )

    for trailing_widget, row in zip(trailing_widgets, reappend_rows):
        restore_props = row.get('slot_props', {}) if isinstance(row, dict) else {}
        if not isinstance(restore_props, dict) or not restore_props:
            raise RuntimeError(
                f'Widget "{widget_name}" insert_before_reappend row requires complete slot_props: {row}'
            )
        try:
            if not bool(parent_widget.remove_child(trailing_widget)):
                raise RuntimeError('remove_child returned false')
            restored_slot = parent_widget.add_child(trailing_widget)
            if restored_slot is None:
                restored_slot = _try_get_editor_property(trailing_widget, 'slot')
            if restored_slot is None:
                raise RuntimeError('add_child did not return or assign a panel slot')
            set_editor_properties(restored_slot, restore_props)
        except Exception as exc:
            raise RuntimeError(
                f'Widget "{widget_name}" insert_before failed while restoring "{trailing_widget.get_name()}": {exc}'
            ) from exc

    resolved_index = int(parent_widget.get_child_index(widget))
    resolved_before_index = int(parent_widget.get_child_index(before_widget))
    if resolved_index + 1 != resolved_before_index:
        raise RuntimeError(
            f'Widget "{widget_name}" insert_before did not resolve immediately before "{before_name}"'
        )


def _resolve_widget_tree(widget_blueprint):
    candidates = (
        'widget_tree',
        'WidgetTree',
    )
    for property_name in candidates:
        try:
            widget_tree = widget_blueprint.get_editor_property(property_name)
            if widget_tree is not None:
                return widget_tree
        except Exception:
            pass
    for attr_name in candidates:
        try:
            widget_tree = getattr(widget_blueprint, attr_name)
            if widget_tree is not None:
                return widget_tree
        except Exception:
            pass
    return None


def clear_widget_tree(widget_blueprint, params: Dict[str, Any]):
    clear_cfg = params.get('clear_widget_tree', False)
    if not clear_cfg:
        return

    if isinstance(clear_cfg, dict):
        enabled = bool(clear_cfg.get('enabled', True))
        clear_named_slots = bool(clear_cfg.get('clear_named_slot_bindings', True))
    else:
        enabled = bool(clear_cfg)
        clear_named_slots = True

    if not enabled:
        return

    widget_tree = _resolve_widget_tree(widget_blueprint)
    if widget_tree is None:
        helper_class_name = str(params.get('widget_blueprint_helper_class') or os.environ.get('UE_PYTHON_EDITOR_WIDGET_HELPER_CLASS', '')).strip()
        helper_class = getattr(require_unreal(), helper_class_name, None) if helper_class_name else None
        if helper_class is None:
            raise RuntimeError('Failed to resolve WidgetBlueprint.widget_tree for clear_widget_tree')
        try:
            cleared = bool(helper_class.clear_widget_blueprint_source_tree(widget_blueprint, clear_named_slots))
        except Exception as exc:
            raise RuntimeError(f'clear_widget_tree helper call failed: {exc}') from exc
        if not cleared:
            raise RuntimeError('clear_widget_tree helper returned false')
        return

    root_widget = None
    for candidate in ('root_widget', 'RootWidget'):
        try:
            root_widget = widget_tree.get_editor_property(candidate)
            break
        except Exception:
            try:
                root_widget = getattr(widget_tree, candidate)
                break
            except Exception:
                continue

    removed_any = False
    if root_widget is not None:
        try:
            removed_any = bool(widget_tree.remove_widget(root_widget))
        except Exception as exc:
            raise RuntimeError(f'Failed to remove widget tree root "{root_widget.get_name()}": {exc}') from exc

    for candidate in ('root_widget', 'RootWidget'):
        try:
            widget_tree.set_editor_property(candidate, None)
            break
        except Exception:
            try:
                setattr(widget_tree, candidate, None)
                break
            except Exception:
                continue

    if clear_named_slots:
        for candidate in ('named_slot_bindings', 'NamedSlotBindings'):
            try:
                widget_tree.set_editor_property(candidate, {})
                break
            except Exception:
                try:
                    setattr(widget_tree, candidate, {})
                    break
                except Exception:
                    continue

    if not removed_any and root_widget is not None:
        raise RuntimeError(f'clear_widget_tree enabled but failed to remove root widget "{root_widget.get_name()}"')


def patch_widget_tree(widget_blueprint, params: Dict[str, Any]):
    ue = require_unreal()
    clear_widget_tree(widget_blueprint, params)
    tree = params.get('widget_tree', {})
    if not isinstance(tree, dict):
        tree = {}
    tree = _merge_root_layout_bridge(tree, params.get('root_layout_bridge', {}))
    tree = _merge_page_widget_bridge(tree, params.get('page_widget_bridge', {}))

    fallback_cfg = params.get('widget_tree_add_fallback', {})
    fallback_enabled = True
    if isinstance(fallback_cfg, dict):
        fallback_enabled = bool(fallback_cfg.get('use_existing_root_for_empty_parent', True))
    existing_root_name = _resolve_existing_root_widget_name(widget_blueprint, tree, params) if fallback_enabled else ''

    if bool(params.get('enforce_english_widget_names', True)):
        root_guard = tree.get('root')
        if isinstance(root_guard, dict):
            root_name = str(root_guard.get('name', '')).strip()
            if root_name:
                _ensure_english_widget_name(root_name, 'widget_tree.root.name')

        for idx, child_guard in enumerate(tree.get('children', [])):
            if not isinstance(child_guard, dict):
                continue
            child_name_guard = str(child_guard.get('name', '')).strip()
            if child_name_guard:
                _ensure_english_widget_name(child_name_guard, f'widget_tree.children[{idx}].name')
            parent_name_guard = str(child_guard.get('parent', '')).strip()
            if parent_name_guard:
                _ensure_english_widget_name(parent_name_guard, f'widget_tree.children[{idx}].parent')

    root = tree.get('root')
    if root:
        existing = ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, root['name'])
        if existing is None:
            existing = ue.EditorUtilityLibrary.add_source_widget(widget_blueprint, resolve_class(root['widget_class']), root['name'], '')
        set_editor_properties(existing, root.get('props', {}))
        _try_set_widget_variable(existing, bool(root.get('is_variable', False)))

    for child in tree.get('children', []):
        if not isinstance(child, dict):
            continue
        child_name = str(child.get('name', '')).strip()
        if not child_name:
            continue
        child_class = str(child.get('widget_class', '')).strip()
        if not child_class:
            continue
        widget = ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, child['name'])
        if widget is None:
            resolved_child_class = resolve_class(child_class)
            child_parent = str(child.get('parent', '')).strip()
            widget, add_error = _try_add_source_widget(
                widget_blueprint,
                resolved_child_class,
                child_name,
                child_parent,
            )
            if (
                widget is None
                and fallback_enabled
                and not child_parent
                and existing_root_name
            ):
                error_text = add_error.lower()
                if 'root widget' in error_text and 'already exists' in error_text:
                    widget, add_error = _try_add_source_widget(
                        widget_blueprint,
                        resolved_child_class,
                        child_name,
                        existing_root_name,
                    )
            if widget is None:
                if add_error:
                    raise RuntimeError(
                        f'Failed to add widget "{child_name}" ({child_class}) with parent "{child_parent}": {add_error}'
                    )
                raise RuntimeError(
                    f'Failed to add widget "{child_name}" ({child_class}) with parent "{child_parent}"'
                )
        child_parent = str(child.get('parent', '')).strip()
        slot_props = child.get('slot_props', {})
        _move_source_widget_before(
            widget_blueprint,
            widget,
            child_name,
            child_parent,
            str(child.get('insert_before', '')).strip(),
            slot_props,
            child.get('insert_before_reappend', []),
        )
        set_editor_properties(widget, child.get('props', {}))
        if isinstance(slot_props, dict) and slot_props:
            slot = None
            try:
                slot = widget.get_editor_property('slot')
            except Exception:
                slot = None
            if slot is None:
                try:
                    slot = widget.slot
                except Exception:
                    slot = None
            if slot is None:
                raise RuntimeError(f'Widget "{child_name}" does not expose a slot for slot_props')
            set_editor_properties(slot, slot_props)
        _try_set_widget_variable(widget, bool(child.get('is_variable', False)))


def patch_widget_renames(widget_blueprint, rows: Any):
    if rows is None:
        return
    if not isinstance(rows, list):
        raise RuntimeError('widget_renames requires a list')

    ue = require_unreal()

    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('widget_renames row must be an object')

        old_name = str(row.get('old_name') or row.get('from') or '').strip()
        new_name = str(row.get('new_name') or row.get('to') or '').strip()
        allow_missing_source = bool(row.get('allow_missing_source', True))
        allow_existing_target = bool(row.get('allow_existing_target', False))

        if not old_name or not new_name or old_name == new_name:
            continue
        if not _is_english_widget_name(new_name):
            raise RuntimeError(f'widget_renames new_name must be english identifier: {new_name}')

        source_candidates = [old_name]
        extra_candidates = row.get('source_candidates', [])
        if isinstance(extra_candidates, list):
            for candidate in extra_candidates:
                candidate_name = str(candidate).strip()
                if candidate_name and candidate_name not in source_candidates:
                    source_candidates.append(candidate_name)

        source_widget = None
        for candidate_name in source_candidates:
            source_widget = ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, candidate_name)
            if source_widget is not None:
                break

        if source_widget is None:
            if allow_missing_source:
                continue
            raise RuntimeError(f'widget_renames source not found: {old_name}')

        target_widget = ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, new_name)
        effective_new_name = new_name
        if target_widget is not None and target_widget != source_widget:
            if not allow_existing_target:
                raise RuntimeError(f'widget_renames target already exists: {new_name}')

            base_fallback = str(row.get('fallback_name') or f'Legacy_{new_name}').strip()
            if not base_fallback:
                base_fallback = f'Legacy_{new_name}'
            if not _is_english_widget_name(base_fallback):
                raise RuntimeError(f'widget_renames fallback_name must be english identifier: {base_fallback}')
            candidate = base_fallback
            suffix = 1
            while ue.EditorUtilityLibrary.find_source_widget_by_name(widget_blueprint, candidate) is not None:
                candidate = f'{base_fallback}_{suffix}'
                suffix += 1
            effective_new_name = candidate

        if str(source_widget.get_name()) == effective_new_name:
            continue

        if not bool(source_widget.rename(effective_new_name, None)):
            raise RuntimeError(f'widget_renames rename failed: {old_name} -> {effective_new_name}')

        try:
            subsys = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
            fn = ue.SubobjectDataBlueprintFunctionLibrary
            handles = subsys.k2_gather_subobject_data_for_blueprint(widget_blueprint)
            for handle in handles:
                if not fn.is_handle_valid(handle):
                    continue
                data = fn.get_data(handle)
                if not fn.is_valid(data):
                    continue
                obj = fn.get_associated_object(data)
                if obj != source_widget:
                    continue
                try:
                    subsys.rename_subobject(handle, effective_new_name)
                except Exception:
                    pass
                try:
                    subsys.rename_subobject_member_variable(widget_blueprint, handle, effective_new_name)
                except Exception:
                    pass
                break
        except Exception:
            pass


def create_world_map(target: Dict[str, Any]):
    ue = require_unreal()
    asset_path = target['asset_path']
    level_editor = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    if asset_exists(asset_path):
        level_editor.load_level(asset_path)
        return asset_path, 'loaded'
    level_editor.new_level(asset_path)
    return asset_path, 'created'


def create_or_update_data_table(target: Dict[str, Any], strategy: Dict[str, Any], params: Dict[str, Any]):
    ue = require_unreal()
    if asset_exists(target['asset_path']):
        asset = load_asset(target['asset_path'])
    else:
        table_mode = params.get('table_mode', 'data')
        factory_hint = strategy.get('factory_hint') or ('CompositeDataTableFactory' if table_mode == 'composite' else 'DataTableFactory')
        asset = create_asset(target['asset_path'], target.get('class_hint', 'DataTable'), factory_hint)
    src = params.get('source', {})
    if src.get('json_file'):
        ue.DataTableFunctionLibrary.fill_data_table_from_json_file(asset, src['json_file'])
    if src.get('csv_file'):
        ue.DataTableFunctionLibrary.fill_data_table_from_csv_file(asset, src['csv_file'])
    return asset


def create_or_update_string_table(target: Dict[str, Any], strategy: Dict[str, Any], params: Dict[str, Any]):
    if asset_exists(target['asset_path']):
        return load_asset(target['asset_path'])
    return create_asset(target['asset_path'], target.get('class_hint', 'StringTable'), strategy.get('factory_hint', 'StringTableFactory'))


def _normalize_input_subobject_class_name(raw_name: str, kind: str) -> str:
    normalized = _normalize_name(raw_name)
    alias_map = {
        'modifiernegate': 'InputModifierNegate',
        'inputmodifiernegate': 'InputModifierNegate',
        'negate': 'InputModifierNegate',
        'modifierswizzleaxis': 'InputModifierSwizzleAxis',
        'inputmodifierswizzleaxis': 'InputModifierSwizzleAxis',
        'swizzleaxis': 'InputModifierSwizzleAxis',
        'swizzle': 'InputModifierSwizzleAxis',
    }
    if kind == 'trigger':
        alias_map = {}
    return alias_map.get(normalized, raw_name)


def _coerce_negate_axes(axes_value: Any):
    if axes_value is None:
        return set()
    if isinstance(axes_value, str):
        return {part.strip().upper() for part in re.split(r'[^A-Za-z]+', axes_value) if part.strip()}
    if isinstance(axes_value, list):
        return {str(part).strip().upper() for part in axes_value if str(part).strip()}
    return {str(axes_value).strip().upper()}


def _iter_input_property_aliases(class_name: str, property_name: str):
    normalized_class_name = _normalize_name(class_name)
    aliases = [property_name]

    if property_name:
        aliases.append(property_name[:1].lower() + property_name[1:])
        aliases.append(property_name[:1].upper() + property_name[1:])

    if normalized_class_name == 'inputmodifiernegate':
        negate_aliases = {
            'bx': ['X', 'x'],
            'by': ['Y', 'y'],
            'bz': ['Z', 'z'],
        }
        aliases.extend(negate_aliases.get(_normalize_name(property_name), []))

    seen = set()
    for alias in aliases:
        clean_alias = str(alias).strip()
        if not clean_alias:
            continue
        normalized_alias = _normalize_name(clean_alias)
        if normalized_alias in seen:
            continue
        seen.add(normalized_alias)
        yield clean_alias


def _apply_input_subobject_properties(created_object: Any, class_name: str, properties: Dict[str, Any]):
    if not properties:
        return

    property_errors = []
    for key, value in properties.items():
        resolved_value = resolve_property_value(value)
        applied = False
        for alias in _iter_input_property_aliases(class_name, str(key)):
            try:
                created_object.set_editor_property(alias, resolved_value)
                applied = True
                break
            except Exception:
                try:
                    setattr(created_object, alias, resolved_value)
                    applied = True
                    break
                except Exception:
                    continue

        if applied:
            continue

        property_errors.append(f'{key}={resolved_value}')

    if property_errors:
        class_label = class_name or created_object.get_class().get_name()
        raise RuntimeError(
            f'Failed to set input subobject properties on {class_label}: {", ".join(property_errors)}'
        )


def _build_input_mapping_subobjects(owner: Any, specs: Any, kind: str, mapping_index: int):
    ue = require_unreal()
    if not specs:
        return []

    if not isinstance(specs, list):
        raise RuntimeError(f'Input mapping {kind}s must be a list')

    created = []
    for sub_index, raw_spec in enumerate(specs):
        spec = {'class': raw_spec} if isinstance(raw_spec, str) else dict(raw_spec or {})
        raw_class_name = str(
            spec.get('class')
            or spec.get('class_name')
            or spec.get('modifier')
            or spec.get('trigger')
            or spec.get('type')
            or ''
        ).strip()
        if not raw_class_name:
            raise RuntimeError(f'Input mapping {kind} requires a class name')

        class_name = _normalize_input_subobject_class_name(raw_class_name, kind)
        class_ref = getattr(ue, class_name, None)
        if class_ref is None:
            class_path = str(spec.get('class_path') or '').strip()
            if class_path:
                class_ref = ue.load_class(None, class_path)
        if class_ref is None:
            raise RuntimeError(f'Unreal {kind} class not found: {raw_class_name}')

        object_name = str(
            spec.get('name')
            or f'Auto{kind.title()}_{mapping_index}_{sub_index}_{class_name}'
        )
        created_object = ue.new_object(class_ref)

        properties = dict(spec.get('properties', {}))
        negate_axes = _coerce_negate_axes(spec.get('negate_axes'))
        if negate_axes and _normalize_name(class_name) == 'inputmodifiernegate':
            properties.setdefault('bX', 'X' in negate_axes)
            properties.setdefault('bY', 'Y' in negate_axes)
            properties.setdefault('bZ', 'Z' in negate_axes)

        swizzle = str(spec.get('swizzle') or '').strip()
        if swizzle and _normalize_name(class_name) == 'inputmodifierswizzleaxis':
            properties.setdefault(
                'Order',
                {
                    '__type': 'enum',
                    'enum': 'EInputAxisSwizzle',
                    'value': swizzle,
                },
            )

        _apply_input_subobject_properties(created_object, class_name, properties)
        if owner is not None:
            base_object_name = object_name
            suffix = 1
            try:
                while ue.find_object(owner, object_name) is not None:
                    object_name = f'{base_object_name}_{suffix}'
                    suffix += 1
            except Exception:
                pass
            try:
                created_object.rename(object_name, owner)
            except Exception as exc:
                raise RuntimeError(
                    f'Failed to attach input {kind} {class_name} to owner {owner.get_name()}: {exc}'
                ) from exc
        created.append(created_object)

    return created


def create_or_update_input_mapping_context(target: Dict[str, Any], strategy: Dict[str, Any], params: Dict[str, Any]):
    ue = require_unreal()
    asset, asset_state = load_or_prepare_asset(target, strategy, params)
    b_mappings_changed = asset_state in ('created', 'duplicated')
    b_reset_mappings = bool(params.get('reset_mappings', False))
    remove_mappings = params.get('remove_mappings', [])
    replace_mapping_keys = params.get('replace_mapping_keys', [])
    if not isinstance(remove_mappings, list):
        raise RuntimeError('InputMappingContext remove_mappings must be a list')
    if not isinstance(replace_mapping_keys, list):
        raise RuntimeError('InputMappingContext replace_mapping_keys must be a list')
    if b_reset_mappings and remove_mappings:
        raise RuntimeError(
            'InputMappingContext reset_mappings and remove_mappings cannot be used together'
        )
    if b_reset_mappings and replace_mapping_keys:
        raise RuntimeError(
            'InputMappingContext reset_mappings and replace_mapping_keys cannot be used together'
        )
    if b_reset_mappings:
        cleared = False
        try:
            asset.unmap_all()
            cleared = True
        except Exception:
            pass
        try:
            asset.set_editor_property('mappings', [])
            cleared = True
        except Exception:
            pass
        try:
            default_key_mappings = asset.get_editor_property('default_key_mappings')
            default_key_mappings.set_editor_property('mappings', [])
            asset.set_editor_property('default_key_mappings', default_key_mappings)
            cleared = True
        except Exception:
            pass
        if not cleared:
            raise RuntimeError('Failed to reset InputMappingContext mappings')
        b_mappings_changed = True

    resolved_mappings = []
    if not b_reset_mappings:
        try:
            default_key_mappings = asset.get_editor_property('default_key_mappings')
            resolved_mappings = list(default_key_mappings.get_editor_property('mappings'))
        except Exception:
            resolved_mappings = []

    requested_removals = []
    seen_removal_paths = set()
    for removal_index, removal in enumerate(remove_mappings):
        if not isinstance(removal, dict):
            raise RuntimeError(
                f'InputMappingContext remove_mappings[{removal_index}] must be an object'
            )
        action_path = str(removal.get('input_action', '')).strip()
        if not action_path:
            raise RuntimeError(
                f'InputMappingContext remove_mappings[{removal_index}] requires input_action'
            )
        action_object_path = _normalize_object_path(action_path)
        if action_object_path in seen_removal_paths:
            raise RuntimeError(
                f'InputMappingContext remove_mappings contains duplicate input_action: {action_path}'
            )
        seen_removal_paths.add(action_object_path)
        requested_removals.append({
            'source_path': action_path,
            'object_path': action_object_path,
            'removed_count': 0,
        })

    if requested_removals:
        retained_mappings = []
        for mapped_entry in resolved_mappings:
            try:
                mapped_action = mapped_entry.get_editor_property('action')
                mapped_action_path = str(mapped_action.get_path_name()) if mapped_action else ''
            except Exception:
                mapped_action_path = ''

            matched_removal = next(
                (
                    removal
                    for removal in requested_removals
                    if removal['object_path'] == mapped_action_path
                ),
                None,
            )
            if matched_removal is None:
                retained_mappings.append(mapped_entry)
                continue
            matched_removal['removed_count'] += 1

        missing_removals = [
            removal['source_path']
            for removal in requested_removals
            if removal['removed_count'] == 0
        ]
        if missing_removals:
            raise RuntimeError(
                'InputMappingContext remove_mappings did not find requested input actions: '
                + ', '.join(missing_removals)
            )
        resolved_mappings = retained_mappings
        b_mappings_changed = True

    requested_replacements = []
    seen_replacements = set()
    for replacement_index, replacement in enumerate(replace_mapping_keys):
        if not isinstance(replacement, dict):
            raise RuntimeError(
                f'InputMappingContext replace_mapping_keys[{replacement_index}] must be an object'
            )
        action_path = str(replacement.get('input_action', '')).strip()
        from_key_name = str(replacement.get('from_key', '')).strip()
        to_key_name = str(replacement.get('to_key', '')).strip()
        expected_count = replacement.get('expected_count', 1)
        allow_already_applied = replacement.get('allow_already_applied', False)
        if not action_path or not from_key_name or not to_key_name:
            raise RuntimeError(
                f'InputMappingContext replace_mapping_keys[{replacement_index}] requires '
                'input_action, from_key, and to_key'
            )
        if not isinstance(expected_count, int) or isinstance(expected_count, bool) or expected_count < 1:
            raise RuntimeError(
                f'InputMappingContext replace_mapping_keys[{replacement_index}] expected_count '
                'must be a positive integer'
            )
        if not isinstance(allow_already_applied, bool):
            raise RuntimeError(
                f'InputMappingContext replace_mapping_keys[{replacement_index}] '
                'allow_already_applied must be a boolean'
            )
        if from_key_name == to_key_name:
            raise RuntimeError(
                f'InputMappingContext replace_mapping_keys[{replacement_index}] '
                'from_key and to_key must differ'
            )

        action_object_path = _normalize_object_path(action_path)
        replacement_identity = (action_object_path, from_key_name)
        if replacement_identity in seen_replacements:
            raise RuntimeError(
                'InputMappingContext replace_mapping_keys contains duplicate input_action/from_key: '
                f'{action_path} / {from_key_name}'
            )
        seen_replacements.add(replacement_identity)

        from_key = ue.Key()
        from_key.import_text(from_key_name)
        if from_key.export_text() != from_key_name:
            raise RuntimeError(
                f'InputMappingContext replacement from_key is invalid: {from_key_name}'
            )
        to_key = ue.Key()
        to_key.import_text(to_key_name)
        if to_key.export_text() != to_key_name:
            raise RuntimeError(
                f'InputMappingContext replacement to_key is invalid: {to_key_name}'
            )

        requested_replacements.append({
            'source_path': action_path,
            'object_path': action_object_path,
            'from_key': from_key_name,
            'to_key': to_key,
            'to_key_name': to_key_name,
            'expected_count': expected_count,
            'allow_already_applied': allow_already_applied,
            'mapping_indices': [],
            'already_applied_indices': [],
        })

    for mapping_index, existing_mapping in enumerate(resolved_mappings):
        try:
            existing_action = existing_mapping.get_editor_property('action')
            existing_action_path = existing_action.get_path_name() if existing_action else ''
            existing_key_name = existing_mapping.get_editor_property('key').export_text()
        except Exception:
            continue
        for replacement in requested_replacements:
            if (
                existing_action_path == replacement['object_path']
                and existing_key_name == replacement['from_key']
            ):
                replacement['mapping_indices'].append(mapping_index)
            if (
                existing_action_path == replacement['object_path']
                and existing_key_name == replacement['to_key_name']
            ):
                replacement['already_applied_indices'].append(mapping_index)

    for replacement in requested_replacements:
        source_count = len(replacement['mapping_indices'])
        target_count = len(replacement['already_applied_indices'])
        b_needs_replacement = (
            source_count == replacement['expected_count']
            and target_count == 0
        )
        b_already_applied = (
            replacement['allow_already_applied']
            and source_count == 0
            and target_count == replacement['expected_count']
        )
        if not b_needs_replacement and not b_already_applied:
            raise RuntimeError(
                'InputMappingContext replace_mapping_keys count mismatch for '
                f"{replacement['source_path']} / {replacement['from_key']}: "
                f"expected source={replacement['expected_count']} and target=0, "
                f"found source={source_count} and target={target_count}"
            )
        replacement['already_applied'] = b_already_applied

    for replacement in requested_replacements:
        if replacement['already_applied']:
            continue
        for mapping_index in replacement['mapping_indices']:
            resolved_mappings[mapping_index].set_editor_property(
                'key',
                replacement['to_key'],
            )
            b_mappings_changed = True

    for mapping_index, mapping in enumerate(params.get('key_mappings', [])):
        action_path = mapping.get('input_action', '')
        key_name = mapping.get('key', '')
        if not action_path or not key_name:
            continue
        action_asset = load_asset(action_path)
        if action_asset is None:
            raise RuntimeError(f'InputAction asset not found for mapping: {action_path}')
        key_obj = ue.Key()
        key_obj.import_text(str(key_name))
        exported_key = key_obj.export_text()
        if not exported_key or (exported_key == '(' and str(key_name) != '('):
            raise RuntimeError(f'Invalid key for InputMappingContext mapping: {key_name}')
        mapped_entry = ue.EnhancedActionKeyMapping()
        mapped_entry.set_editor_property('action', action_asset)
        mapped_entry.set_editor_property('key', key_obj)
        modifiers = _build_input_mapping_subobjects(asset, mapping.get('modifiers', []), 'modifier', mapping_index)
        triggers = _build_input_mapping_subobjects(asset, mapping.get('triggers', []), 'trigger', mapping_index)
        mapped_entry.set_editor_property('modifiers', modifiers)
        mapped_entry.set_editor_property('triggers', triggers)
        resolved_mappings.append(mapped_entry)
        b_mappings_changed = True

    if b_mappings_changed:
        try:
            default_key_mappings = asset.get_editor_property('default_key_mappings')
            default_key_mappings.set_editor_property('mappings', resolved_mappings)
            asset.set_editor_property('default_key_mappings', default_key_mappings)
        except Exception as exc:
            raise RuntimeError(f'Failed to write default_key_mappings for InputMappingContext: {exc}') from exc

        try:
            asset.set_editor_property('mappings', resolved_mappings)
        except Exception:
            pass
    return asset, b_mappings_changed


def create_or_update_data_layer(target: Dict[str, Any], strategy: Dict[str, Any], params: Dict[str, Any]):
    ue = require_unreal()
    mode = params.get('mode', 'asset')
    if mode == 'instance':
        world_asset_path = params.get('world_asset_path', '')
        if not world_asset_path:
            raise RuntimeError('DataLayer instance mode requires params.world_asset_path')
        ue.get_editor_subsystem(ue.LevelEditorSubsystem).load_level(world_asset_path)
        dles = ue.get_editor_subsystem(ue.DataLayerEditorSubsystem)
        name = params.get('data_layer_name') or split_asset_path(target['asset_path'])[1]
        instance = dles.get_data_layer_instance(name)
        return instance if instance is not None else dles.create_data_layer_instance(resolve_class('DataLayerAsset'), name)
    return load_or_prepare_asset(target, strategy, params)[0]
