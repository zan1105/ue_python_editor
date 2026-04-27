from __future__ import annotations

from typing import Any, Dict, Iterable, Tuple

from core.scripts.runtime import BaseAction, ActionOutcome
from core.scripts import ue_ops


EMITTER_TEMPLATE_ALIASES: Dict[str, str] = {
    'empty': '/Niagara/DefaultAssets/Templates/CascadeConversion/CompletelyEmpty',
    'minimal': '/Niagara/DefaultAssets/Templates/Emitters/Minimal',
    'simplespriteburst': '/Niagara/DefaultAssets/Templates/Emitters/SimpleSpriteBurst',
    'directionalburst': '/Niagara/DefaultAssets/Templates/Emitters/DirectionalBurst',
    'omnidirectionalburst': '/Niagara/DefaultAssets/Templates/Emitters/OmnidirectionalBurst',
    'fountain': '/Niagara/DefaultAssets/Templates/Emitters/Fountain',
    'locationbasedribbon': '/Niagara/DefaultAssets/Templates/Emitters/LocationBasedRibbon',
    'dynamicbeam': '/Niagara/DefaultAssets/Templates/Emitters/DynamicBeam',
    'staticbeam': '/Niagara/DefaultAssets/Templates/Emitters/StaticBeam',
    'upwardmeshburst': '/Niagara/DefaultAssets/Templates/Emitters/UpwardMeshBurst',
}

SYSTEM_TEMPLATE_ALIASES: Dict[str, str] = {
    'simpleexplosion': '/Niagara/DefaultAssets/Templates/Systems/SimpleExplosion',
    'directionalburst': '/Niagara/DefaultAssets/Templates/Systems/DirectionalBurst',
    'radialburst': '/Niagara/DefaultAssets/Templates/Systems/RadialBurst',
    'attributereadertrails': '/Niagara/DefaultAssets/Templates/Systems/AttributeReaderTrails',
    'minimallightweight': '/Niagara/DefaultAssets/Templates/Systems/MinimalLightweight',
}

MODULE_ASSET_ALIASES: Dict[str, Dict[str, str]] = {
    'emitterstate': {
        'asset_path': '/Niagara/Modules/Emitter/EmitterState',
        'execution_category': 'EmitterUpdate',
    },
    'emitterlifecycle': {
        'asset_path': '/Niagara/Modules/Emitter/EmitterLifeCycle',
        'execution_category': 'EmitterUpdate',
    },
    'initializeparticle': {
        'asset_path': '/Niagara/Modules/Spawn/Initialization/InitializeParticle',
        'execution_category': 'ParticleSpawn',
    },
    'initializeribbon': {
        'asset_path': '/Niagara/Modules/Spawn/Initialization/InitializeRibbon',
        'execution_category': 'ParticleSpawn',
    },
    'shapelocation': {
        'asset_path': '/Niagara/Modules/Spawn/Location/V2/ShapeLocation',
        'execution_category': 'ParticleSpawn',
    },
    'spawnburstinstantaneous': {
        'asset_path': '/Niagara/Modules/Emitter/SpawnBurst_Instantaneous',
        'execution_category': 'EmitterUpdate',
    },
    'spawnrate': {
        'asset_path': '/Niagara/Modules/Emitter/SpawnRate',
        'execution_category': 'EmitterUpdate',
    },
    'spawnperunit': {
        'asset_path': '/Niagara/Modules/Emitter/SpawnPerUnit',
        'execution_category': 'EmitterUpdate',
    },
    'addvelocity': {
        'asset_path': '/Niagara/Modules/Spawn/Velocity/AddVelocity',
        'execution_category': 'ParticleSpawn',
    },
    'addvelocityincone': {
        'asset_path': '/Niagara/Modules/Spawn/Velocity/AddVelocityInCone',
        'execution_category': 'ParticleSpawn',
    },
    'scalevelocity': {
        'asset_path': '/Niagara/Modules/Update/Velocity/ScaleVelocity',
        'execution_category': 'ParticleUpdate',
    },
    'scalecolor': {
        'asset_path': '/Niagara/Modules/Update/Color/ScaleColor',
        'execution_category': 'ParticleUpdate',
    },
    'scalecolorbyspeed': {
        'asset_path': '/Niagara/Modules/Update/Color/ScaleColorBySpeed',
        'execution_category': 'ParticleUpdate',
    },
    'scalespritesize': {
        'asset_path': '/Niagara/Modules/Update/Size/ScaleSpriteSize',
        'execution_category': 'ParticleUpdate',
    },
    'spritesizescale': {
        'asset_path': '/Niagara/Modules/Update/Size/SpriteSizeScale',
        'execution_category': 'ParticleUpdate',
    },
    'spritesizescalebyspeed': {
        'asset_path': '/Niagara/Modules/Update/Size/SpriteSizeScaleBySpeed',
        'execution_category': 'ParticleUpdate',
    },
    'spritesizescalebyvelocity': {
        'asset_path': '/Niagara/Modules/Update/Size/SpriteSizeScaleByVelocity',
        'execution_category': 'ParticleUpdate',
    },
    'spriterotationrate': {
        'asset_path': '/Niagara/Modules/Update/Orientation/SpriteRotationRate',
        'execution_category': 'ParticleUpdate',
    },
    'spritefacingandalignment': {
        'asset_path': '/Niagara/Modules/Update/Renderers/Sprite/SpriteFacingAndAlignment',
        'execution_category': 'ParticleUpdate',
    },
    'solveforcesandvelocity': {
        'asset_path': '/Niagara/Modules/Solvers/SolveForcesAndVelocity',
        'execution_category': 'ParticleUpdate',
    },
    'particlestate': {
        'asset_path': '/Niagara/Modules/Update/Lifetime/ParticleState',
        'execution_category': 'ParticleUpdate',
    },
    'scaleribbonwidth': {
        'asset_path': '/Niagara/Modules/Ribbons/ScaleRibbonWidth',
        'execution_category': 'ParticleUpdate',
    },
}

RENDERER_CLASS_ALIASES: Dict[str, str] = {
    'sprite': 'NiagaraSpriteRendererProperties',
    'ribbon': 'NiagaraRibbonRendererProperties',
    'mesh': 'NiagaraMeshRendererProperties',
    'light': 'NiagaraLightRendererProperties',
    'component': 'NiagaraComponentRendererProperties',
    'decal': 'NiagaraDecalRendererProperties',
}


def _normalize_name(name: str) -> str:
    return ''.join(ch for ch in str(name).lower() if ch.isalnum())


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ('true', '1', 'yes', 'on'):
            return True
        if lowered in ('false', '0', 'no', 'off'):
            return False
    return bool(value)


def _coerce_vector_values(value: Any, expected_len: int, label: str) -> Tuple[float, ...]:
    if isinstance(value, dict):
        keys = (
            ('x', 'y'),
            ('x', 'y', 'z'),
            ('x', 'y', 'z', 'w'),
        )[expected_len - 2]
        try:
            return tuple(float(value[key]) for key in keys)
        except Exception as exc:
            raise RuntimeError(f'{label} requires keys {keys}') from exc
    if not isinstance(value, (list, tuple)) or len(value) != expected_len:
        raise RuntimeError(f'{label} requires a list with {expected_len} numbers')
    return tuple(float(component) for component in value)


def _coerce_linear_color(value: Any):
    ue = ue_ops.require_unreal()
    if isinstance(value, dict):
        rgba = (
            float(value.get('r', 0.0)),
            float(value.get('g', 0.0)),
            float(value.get('b', 0.0)),
            float(value.get('a', 1.0)),
        )
    elif isinstance(value, (list, tuple)) and len(value) in (3, 4):
        rgba = tuple(float(component) for component in value)
        if len(rgba) == 3:
            rgba = (*rgba, 1.0)
    else:
        raise RuntimeError('color inputs require {"r","g","b","a"} or a 3/4-element list')
    return ue.LinearColor(*rgba)


def _coerce_quat(value: Any):
    ue = ue_ops.require_unreal()
    if isinstance(value, dict):
        xyzw = (
            float(value.get('x', 0.0)),
            float(value.get('y', 0.0)),
            float(value.get('z', 0.0)),
            float(value.get('w', 1.0)),
        )
    elif isinstance(value, (list, tuple)) and len(value) == 4:
        xyzw = tuple(float(component) for component in value)
    else:
        raise RuntimeError('quat inputs require {"x","y","z","w"} or a 4-element list')
    return ue.Quat(*xyzw)


def _resolve_alias_or_path(raw_value: Any, aliases: Dict[str, str], label: str) -> str:
    text = str(raw_value or '').strip()
    if not text:
        raise RuntimeError(f'{label} requires a non-empty asset reference')
    return aliases.get(_normalize_name(text), text)


def _find_module_alias_info(raw_value: Any) -> Dict[str, str] | None:
    text = str(raw_value or '').strip()
    if not text:
        return None

    candidates = [text]
    tail = text.rsplit('/', 1)[-1]
    if tail not in candidates:
        candidates.append(tail)
    if '.' in tail:
        asset_name, object_name = tail.split('.', 1)
        candidates.extend([asset_name, object_name])

    seen = set()
    for candidate in candidates:
        normalized = _normalize_name(candidate)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        alias_info = MODULE_ASSET_ALIASES.get(normalized)
        if alias_info is not None:
            return alias_info
    return None


def _find_module_alias_info_from_spec(module_spec: Dict[str, Any]) -> Tuple[str | None, Dict[str, str] | None]:
    candidate_values = (
        module_spec.get('script_asset'),
        module_spec.get('module_asset'),
        module_spec.get('asset_path'),
        module_spec.get('template'),
        module_spec.get('name'),
        module_spec.get('script_name'),
    )

    for candidate in candidate_values:
        alias_info = _find_module_alias_info(candidate)
        if alias_info is None:
            continue
        normalized = _normalize_name(candidate)
        if normalized in MODULE_ASSET_ALIASES:
            return normalized, alias_info

        text = str(candidate or '').strip()
        tail = text.rsplit('/', 1)[-1]
        tail_normalized = _normalize_name(tail)
        if tail_normalized in MODULE_ASSET_ALIASES:
            return tail_normalized, alias_info
        if '.' in tail:
            asset_name, object_name = tail.split('.', 1)
            for value in (asset_name, object_name):
                value_normalized = _normalize_name(value)
                if value_normalized in MODULE_ASSET_ALIASES:
                    return value_normalized, alias_info
        for alias_key, info in MODULE_ASSET_ALIASES.items():
            if info is alias_info:
                return alias_key, alias_info
    return None, None


def _resolve_module_asset(module_spec: Dict[str, Any]) -> Tuple[str, str | None]:
    raw_ref = (
        module_spec.get('script_asset')
        or module_spec.get('module_asset')
        or module_spec.get('asset_path')
        or module_spec.get('template')
    )
    asset_path = _resolve_alias_or_path(raw_ref, {k: v['asset_path'] for k, v in MODULE_ASSET_ALIASES.items()}, 'module script')
    alias_info = _find_module_alias_info(raw_ref)
    default_category = alias_info.get('execution_category') if alias_info else None
    return asset_path, default_category


def _resolve_module_execution_category_name(module_spec: Dict[str, Any], default_category: str | None) -> str:
    requested_category = str(
        module_spec.get('execution_category') or module_spec.get('category') or default_category or 'ParticleUpdate'
    ).strip()
    alias_key, _ = _find_module_alias_info_from_spec(module_spec)
    normalized_requested = _normalize_name(requested_category)

    # Spawn modules belong in EmitterUpdate. Older generated jobs used EmitterSpawn,
    # which leaves Niagara unable to place the required EmitterState dependency.
    if alias_key in ('spawnburstinstantaneous', 'spawnrate', 'spawnperunit') and normalized_requested == 'emitterspawn':
        return 'EmitterUpdate'
    return requested_category


def _module_matches_alias(module_spec: Dict[str, Any], alias_key: str) -> bool:
    resolved_alias_key, _ = _find_module_alias_info_from_spec(module_spec)
    if resolved_alias_key == alias_key:
        return True
    module_name = _normalize_name(module_spec.get('name') or module_spec.get('script_name') or '')
    return module_name == alias_key


def _make_dependency_module(alias_key: str, display_name: str) -> Dict[str, Any]:
    alias_info = MODULE_ASSET_ALIASES[alias_key]
    return {
        'name': display_name,
        'script_asset': alias_info['asset_path'],
        'execution_category': alias_info['execution_category'],
    }


def _prepare_module_specs(module_specs: Iterable[Any]) -> list[Dict[str, Any]]:
    prepared_specs: list[Dict[str, Any]] = []
    has_emitter_update_module = False
    has_particle_update_module = False
    has_emitter_state = False
    has_particle_state = False

    for module_spec in module_specs:
        if not isinstance(module_spec, dict):
            raise RuntimeError('modules entries must be objects')
        prepared_spec = dict(module_spec)
        _, default_category = _resolve_module_asset(prepared_spec)
        category_name = _resolve_module_execution_category_name(prepared_spec, default_category)
        normalized_category = _normalize_name(category_name)

        if normalized_category == 'emitterupdate':
            has_emitter_update_module = True
        elif normalized_category == 'particleupdate':
            has_particle_update_module = True

        if _module_matches_alias(prepared_spec, 'emitterstate'):
            has_emitter_state = True
        elif _module_matches_alias(prepared_spec, 'particlestate'):
            has_particle_state = True

        prepared_specs.append(prepared_spec)

    dependency_specs: list[Dict[str, Any]] = []
    if has_emitter_update_module and not has_emitter_state:
        dependency_specs.append(_make_dependency_module('emitterstate', 'Emitter State'))
    if has_particle_update_module and not has_particle_state:
        dependency_specs.append(_make_dependency_module('particlestate', 'Particle State'))

    return dependency_specs + prepared_specs


def _resolve_enum_value(enum_name: str, value: Any):
    return ue_ops.resolve_property_value(
        {
            '__type': 'enum',
            'enum': enum_name,
            'value': value,
        }
    )


def _build_script_input(input_spec: Any):
    ue = ue_ops.require_unreal()
    fx_utils = ue.FXConverterUtilitiesLibrary

    if isinstance(input_spec, bool):
        return fx_utils.create_script_input_bool(bool(input_spec))
    if isinstance(input_spec, int) and not isinstance(input_spec, bool):
        return fx_utils.create_script_input_int(int(input_spec))
    if isinstance(input_spec, float):
        return fx_utils.create_script_input_float(float(input_spec))
    if isinstance(input_spec, (list, tuple)):
        if len(input_spec) == 2:
            return fx_utils.create_script_input_vec2(ue.Vector2D(*_coerce_vector_values(input_spec, 2, 'vec2 input')))
        if len(input_spec) == 3:
            return fx_utils.create_script_input_vector(ue.Vector(*_coerce_vector_values(input_spec, 3, 'vec3 input')))
        if len(input_spec) == 4:
            return fx_utils.create_script_input_vec4(ue.Vector4(*_coerce_vector_values(input_spec, 4, 'vec4 input')))
        raise RuntimeError('script inputs only infer vectors from 2, 3, or 4 element lists')

    if not isinstance(input_spec, dict):
        raise RuntimeError(f'Unsupported Niagara script input: {input_spec!r}')

    inferred_value = input_spec.get('value')
    input_kind = _normalize_name(input_spec.get('kind') or input_spec.get('input_type') or '')
    if not input_kind and inferred_value is not None:
        if isinstance(inferred_value, bool):
            input_kind = 'bool'
        elif isinstance(inferred_value, int):
            input_kind = 'int'
        elif isinstance(inferred_value, float):
            input_kind = 'float'
        elif isinstance(inferred_value, (list, tuple)):
            input_kind = {2: 'vec2', 3: 'vec3', 4: 'vec4'}.get(len(inferred_value), '')
        elif isinstance(inferred_value, dict) and {'r', 'g', 'b'} & set(inferred_value.keys()):
            input_kind = 'color'

    if input_kind in ('float',):
        return fx_utils.create_script_input_float(float(inferred_value))
    if input_kind in ('int', 'integer'):
        return fx_utils.create_script_input_int(int(inferred_value))
    if input_kind in ('bool', 'boolean'):
        return fx_utils.create_script_input_bool(_coerce_bool(inferred_value))
    if input_kind in ('vec2', 'vector2', 'vector2d'):
        return fx_utils.create_script_input_vec2(ue.Vector2D(*_coerce_vector_values(inferred_value, 2, 'vec2 input')))
    if input_kind in ('vec3', 'vector', 'vector3'):
        return fx_utils.create_script_input_vector(ue.Vector(*_coerce_vector_values(inferred_value, 3, 'vec3 input')))
    if input_kind in ('vec4', 'vector4'):
        return fx_utils.create_script_input_vec4(ue.Vector4(*_coerce_vector_values(inferred_value, 4, 'vec4 input')))
    if input_kind in ('color', 'linearcolor'):
        return fx_utils.create_script_input_linear_color(_coerce_linear_color(inferred_value))
    if input_kind in ('quat', 'quaternion'):
        return fx_utils.create_script_input_quat(_coerce_quat(inferred_value))
    if input_kind in ('enum',):
        enum_asset_path = _resolve_alias_or_path(
            input_spec.get('user_defined_enum_asset_path') or input_spec.get('enum_asset_path'),
            {},
            'enum input asset',
        )
        enum_value = str(
            input_spec.get('enum_value')
            or input_spec.get('value_name')
            or input_spec.get('member')
            or inferred_value
            or ''
        ).strip()
        if not enum_value:
            raise RuntimeError('enum inputs require enum_value or value_name')
        return fx_utils.create_script_input_enum(enum_asset_path, enum_value)
    if input_kind in ('linkedparameter', 'linked'):
        parameter_name = str(
            input_spec.get('parameter_name')
            or input_spec.get('linked_parameter')
            or input_spec.get('name')
            or ''
        ).strip()
        if not parameter_name:
            raise RuntimeError('linked_parameter inputs require parameter_name')
        input_type = input_spec.get('linked_input_type') or input_spec.get('script_input_type') or input_spec.get('value_type')
        if input_type is None:
            raise RuntimeError('linked_parameter inputs require linked_input_type')
        resolved_input_type = _resolve_enum_value('NiagaraScriptInputType', input_type)
        return fx_utils.create_script_input_linked_parameter(parameter_name, resolved_input_type)
    if input_kind in ('linkedenum',):
        parameter_name = str(input_spec.get('parameter_name') or input_spec.get('name') or '').strip()
        enum_asset_path = _resolve_alias_or_path(
            input_spec.get('user_defined_enum_asset_path') or input_spec.get('enum_asset_path'),
            {},
            'linked enum asset',
        )
        if not parameter_name:
            raise RuntimeError('linked_enum inputs require parameter_name')
        return fx_utils.create_script_input_linked_enum(parameter_name, enum_asset_path)
    if input_kind in ('datainterface', 'di'):
        class_name = str(input_spec.get('class_name') or input_spec.get('data_interface_class') or '').strip()
        if not class_name:
            raise RuntimeError('data_interface inputs require class_name')
        di_class = getattr(ue, class_name, None)
        if di_class is None:
            raise RuntimeError(f'Niagara data interface class not found: {class_name}')
        data_interface = ue.new_object(di_class)
        ue_ops.set_editor_properties(
            data_interface,
            input_spec.get('set_editor_properties') or input_spec.get('properties') or {},
        )
        return fx_utils.create_script_input_di(data_interface)

    raise RuntimeError(f'Unsupported Niagara script input kind: {input_kind or input_spec}')


def _make_renderer(renderer_spec: Dict[str, Any]):
    ue = ue_ops.require_unreal()
    fx_utils = ue.FXConverterUtilitiesLibrary
    renderer_type = str(
        renderer_spec.get('renderer_type')
        or renderer_spec.get('renderer_class')
        or renderer_spec.get('class_name')
        or renderer_spec.get('type')
        or ''
    ).strip()
    normalized = _normalize_name(renderer_type)
    renderer_class_name = RENDERER_CLASS_ALIASES.get(normalized, renderer_type)

    if normalized == 'ribbon':
        renderer = fx_utils.create_ribbon_renderer_properties()
    elif normalized == 'mesh':
        renderer = fx_utils.create_mesh_renderer_properties()
    elif normalized == 'light':
        renderer = fx_utils.create_light_renderer_properties()
    elif normalized == 'component':
        renderer = fx_utils.create_component_renderer_properties()
    else:
        renderer_class = getattr(ue, renderer_class_name, None)
        if renderer_class is None:
            raise RuntimeError(f'Niagara renderer class not found: {renderer_type or renderer_class_name}')
        renderer = ue.new_object(renderer_class)

    ue_ops.set_editor_properties(
        renderer,
        renderer_spec.get('set_editor_properties') or renderer_spec.get('properties') or {},
    )
    if normalized in ('sprite', 'ribbon'):
        try:
            renderer.set_editor_property('source_mode', _resolve_enum_value('NiagaraRendererSourceDataMode', 'Particles'))
        except Exception:
            pass
    return renderer


def _default_renderer_bindings(renderer_spec: Dict[str, Any]) -> list[Dict[str, str]]:
    renderer_type = str(
        renderer_spec.get('renderer_type')
        or renderer_spec.get('renderer_class')
        or renderer_spec.get('class_name')
        or renderer_spec.get('type')
        or ''
    ).strip()
    normalized = _normalize_name(renderer_type)
    if normalized == 'sprite':
        return [
            {'binding_name': 'PositionBinding', 'variable_to_bind_name': 'Particles.Position'},
            {'binding_name': 'ColorBinding', 'variable_to_bind_name': 'Particles.Color'},
            {'binding_name': 'SpriteSizeBinding', 'variable_to_bind_name': 'Particles.SpriteSize'},
            {'binding_name': 'SpriteRotationBinding', 'variable_to_bind_name': 'Particles.SpriteRotation'},
        ]
    if normalized == 'ribbon':
        return [
            {'binding_name': 'PositionBinding', 'variable_to_bind_name': 'Particles.Position'},
            {'binding_name': 'ColorBinding', 'variable_to_bind_name': 'Particles.Color'},
            {'binding_name': 'RibbonWidthBinding', 'variable_to_bind_name': 'Particles.RibbonWidth'},
            {'binding_name': 'RibbonIdBinding', 'variable_to_bind_name': 'Particles.RibbonID'},
            {'binding_name': 'RibbonLinkOrderBinding', 'variable_to_bind_name': 'Particles.RibbonLinkOrder'},
        ]
    return []


def _create_script_context_args(module_spec: Dict[str, Any]):
    ue = ue_ops.require_unreal()
    asset_path, default_execution_category = _resolve_module_asset(module_spec)
    if ue_ops.load_asset(asset_path) is None:
        raise RuntimeError(f'Niagara module asset not found: {asset_path}')

    version_spec = module_spec.get('script_version')
    if version_spec:
        if isinstance(version_spec, dict):
            major_version = int(version_spec.get('major_version', version_spec.get('major', 0)) or 0)
            minor_version = int(version_spec.get('minor_version', version_spec.get('minor', 0)) or 0)
        elif isinstance(version_spec, (list, tuple)) and len(version_spec) >= 2:
            major_version = int(version_spec[0])
            minor_version = int(version_spec[1])
        else:
            raise RuntimeError('script_version must be an object or [major, minor]')
        script_version = ue.NiagaraScriptVersion(
            major_version=major_version,
            minor_version=minor_version,
        )
        args = ue.CreateScriptContextArgs(
            script_asset=ue.FXConverterUtilitiesLibrary.create_asset_data(asset_path),
            script_version=script_version,
        )
    else:
        args = ue.CreateScriptContextArgs(
            script_asset=ue.FXConverterUtilitiesLibrary.create_asset_data(asset_path),
        )
    return args, default_execution_category, asset_path


def _derive_module_name(module_spec: Dict[str, Any], asset_path: str) -> str:
    explicit = str(module_spec.get('name') or module_spec.get('script_name') or '').strip()
    if explicit:
        return explicit
    return asset_path.rstrip('/').rsplit('/', 1)[-1]


def _run_custom_python(body: str, context: Dict[str, Any], filename: str) -> Any:
    if not str(body or '').strip():
        return None
    ue = ue_ops.require_unreal()
    exec_globals = {
        '__builtins__': __builtins__,
        'unreal': ue,
        'ue_ops': ue_ops,
        'load_asset': ue_ops.load_asset,
        'save_asset': ue_ops.save_asset,
        'set_editor_properties': ue_ops.set_editor_properties,
        'resolve_property_value': ue_ops.resolve_property_value,
        'build_script_input': _build_script_input,
        'make_renderer': _make_renderer,
        'module_aliases': MODULE_ASSET_ALIASES,
        'emitter_template_aliases': EMITTER_TEMPLATE_ALIASES,
        'system_template_aliases': SYSTEM_TEMPLATE_ALIASES,
        'renderer_class_aliases': RENDERER_CLASS_ALIASES,
    }
    exec_locals = dict(context)
    exec(compile(body, filename, 'exec'), exec_globals, exec_locals)
    return exec_locals.get('result')


def apply_niagara_system_recipe(system_asset: Any, recipe: Dict[str, Any]) -> Dict[str, Any]:
    ue = ue_ops.require_unreal()
    fx_utils = ue.FXConverterUtilitiesLibrary
    system_context = fx_utils.create_system_conversion_context(system_asset)
    emitter_contexts: Dict[str, Any] = {}
    recipe_summary = {
        'emitters': [],
        'module_count': 0,
        'renderer_count': 0,
    }
    post_finalize_emitter_scripts = []

    try:
        warmup_time = recipe.get('warmup_time')
        if warmup_time is not None:
            system_context.set_warmup_time(float(warmup_time))

        warmup_tick_delta = recipe.get('warmup_tick_delta')
        if warmup_tick_delta is not None:
            system_context.set_warmup_tick_delta(float(warmup_tick_delta))

        for index, emitter_spec in enumerate(recipe.get('emitters', []), start=1):
            if not isinstance(emitter_spec, dict):
                raise RuntimeError('niagara_system.emitters must contain objects')

            emitter_name = str(
                emitter_spec.get('name')
                or emitter_spec.get('emitter_name')
                or f'Emitter_{index}'
            ).strip()
            if not emitter_name:
                raise RuntimeError('Every Niagara emitter recipe requires a name')

            emitter_mode = _normalize_name(
                emitter_spec.get('mode')
                or ('template' if emitter_spec.get('template') or emitter_spec.get('template_asset_path') else 'empty')
            )

            if emitter_mode in ('template', 'copy', 'templateemitter'):
                template_path = _resolve_alias_or_path(
                    emitter_spec.get('template') or emitter_spec.get('template_asset_path'),
                    EMITTER_TEMPLATE_ALIASES,
                    f'Emitter template for {emitter_name}',
                )
                emitter_context = system_context.add_template_emitter(emitter_name, template_path)
            else:
                emitter_context = system_context.add_empty_emitter(emitter_name)

            emitter_contexts[emitter_name] = emitter_context

            if 'enabled' in emitter_spec:
                emitter_context.set_enabled(_coerce_bool(emitter_spec.get('enabled')))
            if 'local_space' in emitter_spec:
                emitter_context.set_local_space(_coerce_bool(emitter_spec.get('local_space')))
            if 'sim_target' in emitter_spec:
                emitter_context.set_sim_target(_resolve_enum_value('NiagaraSimTarget', emitter_spec.get('sim_target')))
            if 'detail_bit_mask' in emitter_spec:
                emitter_context.set_detail_bit_mask(int(emitter_spec.get('detail_bit_mask')))

            for direct_param_spec in emitter_spec.get('set_parameters_directly', []):
                if not isinstance(direct_param_spec, dict):
                    raise RuntimeError('set_parameters_directly entries must be objects')
                parameter_name = str(direct_param_spec.get('name') or direct_param_spec.get('parameter_name') or '').strip()
                if not parameter_name:
                    raise RuntimeError('set_parameters_directly entries require name')
                execution_category = _resolve_enum_value(
                    'ScriptExecutionCategory',
                    direct_param_spec.get('execution_category') or direct_param_spec.get('category') or 'ParticleUpdate',
                )
                parameter_input = _build_script_input(
                    direct_param_spec.get('input')
                    if 'input' in direct_param_spec
                    else direct_param_spec.get('value')
                )
                emitter_context.set_parameter_directly(parameter_name, parameter_input, execution_category)

            for renderer_spec in emitter_spec.get('renderers', []):
                if not isinstance(renderer_spec, dict):
                    raise RuntimeError('renderers entries must be objects')
                renderer_name = str(renderer_spec.get('name') or renderer_spec.get('renderer_name') or '').strip()
                if not renderer_name:
                    raise RuntimeError(f'Renderer entries for {emitter_name} require a name')
                renderer = _make_renderer(renderer_spec)
                emitter_context.add_renderer(renderer_name, renderer)
                binding_specs = renderer_spec.get('bindings')
                if binding_specs is None:
                    binding_specs = _default_renderer_bindings(renderer_spec)
                for binding_spec in binding_specs:
                    if not isinstance(binding_spec, dict):
                        raise RuntimeError('renderer bindings must be objects')
                    binding_name = binding_spec.get('binding_name') or binding_spec.get('name')
                    variable_name = binding_spec.get('variable_to_bind_name') or binding_spec.get('variable_name')
                    if not binding_name or not variable_name:
                        raise RuntimeError('renderer bindings require binding_name and variable_to_bind_name')
                    emitter_context.set_renderer_binding(
                        renderer,
                        binding_name,
                        variable_name,
                        _resolve_enum_value(
                            'NiagaraRendererSourceDataMode',
                            binding_spec.get('source_data_mode') or 'Particles',
                        ),
                    )
                recipe_summary['renderer_count'] += 1

            for module_spec in _prepare_module_specs(emitter_spec.get('modules', [])):
                create_args, default_category, module_asset_path = _create_script_context_args(module_spec)
                execution_category = _resolve_enum_value(
                    'ScriptExecutionCategory',
                    _resolve_module_execution_category_name(module_spec, default_category),
                )
                module_name = _derive_module_name(module_spec, module_asset_path)
                script_context = emitter_context.find_or_add_module_script(module_name, create_args, execution_category)
                if 'enabled' in module_spec:
                    script_context.set_module_enabled(_coerce_bool(module_spec.get('enabled')))
                module_parameters = module_spec.get('parameters', {})
                if not isinstance(module_parameters, dict):
                    raise RuntimeError(f'module parameters for {module_name} must be an object')
                for parameter_name, parameter_spec in module_parameters.items():
                    if isinstance(parameter_spec, dict) and 'input' in parameter_spec:
                        input_payload = parameter_spec.get('input')
                        has_edit_condition = _coerce_bool(parameter_spec.get('has_edit_condition', False))
                        edit_condition_value = _coerce_bool(parameter_spec.get('edit_condition_value', False))
                    else:
                        input_payload = parameter_spec
                        has_edit_condition = False
                        edit_condition_value = False
                    if not script_context.set_parameter(
                        str(parameter_name),
                        _build_script_input(input_payload),
                        has_edit_condition,
                        edit_condition_value,
                    ):
                        raise RuntimeError(f'Failed to set Niagara module parameter {parameter_name} on {module_name}')
                recipe_summary['module_count'] += 1

            for direct_param_spec in emitter_spec.get('set_parameters_directly_after_modules', []):
                if not isinstance(direct_param_spec, dict):
                    raise RuntimeError('set_parameters_directly_after_modules entries must be objects')
                parameter_name = str(direct_param_spec.get('name') or direct_param_spec.get('parameter_name') or '').strip()
                if not parameter_name:
                    raise RuntimeError('set_parameters_directly_after_modules entries require name')
                execution_category = _resolve_enum_value(
                    'ScriptExecutionCategory',
                    direct_param_spec.get('execution_category') or direct_param_spec.get('category') or 'ParticleUpdate',
                )
                parameter_input = _build_script_input(
                    direct_param_spec.get('input')
                    if 'input' in direct_param_spec
                    else direct_param_spec.get('value')
                )
                emitter_context.set_parameter_directly(parameter_name, parameter_input, execution_category)

            remove_scripts = emitter_spec.get('remove_module_scripts', [])
            if remove_scripts:
                asset_rows = [
                    ue.FXConverterUtilitiesLibrary.create_asset_data(
                        _resolve_alias_or_path(item, {k: v['asset_path'] for k, v in MODULE_ASSET_ALIASES.items()}, 'remove_module_scripts entry')
                    )
                    for item in remove_scripts
                ]
                emitter_context.remove_module_scripts_for_assets(asset_rows)

            emitter_custom_python = str(emitter_spec.get('custom_python') or '').strip()
            if emitter_custom_python:
                _run_custom_python(
                    emitter_custom_python,
                    {
                        'recipe': recipe,
                        'emitter_spec': emitter_spec,
                        'system_asset': system_asset,
                        'system_context': system_context,
                        'emitter_context': emitter_context,
                        'emitter_contexts': emitter_contexts,
                        'emitter_name': emitter_name,
                    },
                    f'<niagara_emitter_custom_python:{emitter_name}>',
                )

            emitter_custom_python_after_finalize = str(emitter_spec.get('custom_python_after_finalize') or '').strip()
            if emitter_custom_python_after_finalize:
                post_finalize_emitter_scripts.append(
                    (emitter_name, emitter_spec, emitter_context, emitter_custom_python_after_finalize)
                )

            recipe_summary['emitters'].append(emitter_name)

        recipe_custom_python = str(recipe.get('custom_python') or '').strip()
        if recipe_custom_python:
            _run_custom_python(
                recipe_custom_python,
                {
                    'recipe': recipe,
                    'system_asset': system_asset,
                    'system_context': system_context,
                    'emitter_contexts': emitter_contexts,
                },
                '<niagara_system_custom_python>',
            )

        if recipe.get('finalize', True):
            system_context.finalize()

            for emitter_name, emitter_spec, emitter_context, emitter_custom_python_after_finalize in post_finalize_emitter_scripts:
                _run_custom_python(
                    emitter_custom_python_after_finalize,
                    {
                        'recipe': recipe,
                        'emitter_spec': emitter_spec,
                        'system_asset': system_asset,
                        'system_context': system_context,
                        'emitter_context': emitter_context,
                        'emitter_contexts': emitter_contexts,
                        'emitter_name': emitter_name,
                    },
                    f'<niagara_emitter_custom_python_after_finalize:{emitter_name}>',
                )

            recipe_custom_python_after_finalize = str(recipe.get('custom_python_after_finalize') or '').strip()
            if recipe_custom_python_after_finalize:
                _run_custom_python(
                    recipe_custom_python_after_finalize,
                    {
                        'recipe': recipe,
                        'system_asset': system_asset,
                        'system_context': system_context,
                        'emitter_contexts': emitter_contexts,
                    },
                    '<niagara_system_custom_python_after_finalize>',
                )

        return recipe_summary
    finally:
        try:
            system_context.cleanup()
        except Exception:
            pass


class NiagaraAssetAction(BaseAction):
    TYPE_SPEC: Dict[str, Any] = {}
    RECIPE_KEY = ''

    def validate(self) -> None:
        if 'asset_path' not in self.target:
            raise RuntimeError('target.asset_path is required')

    def apply_recipe(self, asset: Any, recipe: Dict[str, Any]) -> Dict[str, Any]:
        recipe_custom_python = str(recipe.get('custom_python') or '').strip()
        if recipe_custom_python:
            _run_custom_python(
                recipe_custom_python,
                {
                    'recipe': recipe,
                    'asset': asset,
                },
                f'<{self.RECIPE_KEY or "niagara_recipe"}_custom_python>',
            )
            return {'custom_python': True}
        return {}

    def run(self) -> ActionOutcome:
        spec = dict(self.TYPE_SPEC)
        spec.update(self.strategy or {})
        target = dict(self.target)
        target.setdefault('class_hint', spec.get('asset_class', ''))
        params = self.params or {}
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

        asset, _ = ue_ops.load_or_prepare_asset(target, spec, params)
        changed = True

        recipe_summary: Dict[str, Any] = {}
        recipe = params.get(self.RECIPE_KEY, {})
        if recipe:
            if not isinstance(recipe, dict):
                raise RuntimeError(f'params.{self.RECIPE_KEY} must be an object')
            recipe_summary = self.apply_recipe(asset, recipe)
            changed = True

        ue_ops.set_editor_properties(asset, params.get('set_editor_properties', {}))

        top_level_python = str(params.get('custom_python') or '').strip()
        if top_level_python:
            _run_custom_python(
                top_level_python,
                {
                    'asset': asset,
                    'params': params,
                    'target': target,
                    'strategy': spec,
                    'recipe_summary': recipe_summary,
                },
                f'<{self.action_id}:custom_python>',
            )
            changed = True

        ue_ops.save_asset(asset)

        batch_updates = params.get('batch_set_editor_properties', [])
        if batch_updates:
            batch_assets = ue_ops.batch_set_editor_properties(batch_updates)
            changed = True
        else:
            batch_assets = []

        delete_assets = params.get('delete_assets', [])
        if delete_assets:
            deleted_assets = ue_ops.delete_assets(delete_assets)
            changed = True
        else:
            deleted_assets = []

        out = ActionOutcome.ok(self.action_id)
        out.changed = changed
        if isinstance(target.get('asset_path'), str):
            out.data['asset_path'] = target['asset_path']
        if ensured_assets:
            out.data['ensured_assets'] = ensured_assets
        if batch_assets:
            out.data['batch_assets'] = batch_assets
        if deleted_assets:
            out.data['deleted_assets'] = deleted_assets
        if recipe_summary:
            out.data['recipe_summary'] = recipe_summary
        return out


class NiagaraSystemAction(NiagaraAssetAction):
    RECIPE_KEY = 'niagara_system'

    def apply_recipe(self, asset: Any, recipe: Dict[str, Any]) -> Dict[str, Any]:
        return apply_niagara_system_recipe(asset, recipe)


class NiagaraEmitterAction(NiagaraAssetAction):
    RECIPE_KEY = 'niagara_emitter'
