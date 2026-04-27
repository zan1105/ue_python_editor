# VFX Workflow

`ue_python_editor` now supports Niagara-oriented effect authoring through three layers:

1. `factory_properties`
   Use Unreal factory fields such as `SystemToCopy`, `EmitterToCopy`, or default-module flags to start from a strong base asset instead of an empty shell.
2. `niagara_system`
   Add emitters, choose engine template aliases, append module scripts, add renderer properties, bind renderer attributes, set warmup, and run pre-finalize custom Python against Niagara conversion contexts.
3. `custom_python`
   Use the inline escape hatch when the declarative recipe is not enough for a bespoke effect. This runs inside Unreal Python with `unreal`, `ue_ops`, `build_script_input`, and `make_renderer` already available.

## Supported Niagara recipe fields

At the operation level:

- `params.factory_properties`
- `params.set_editor_properties`
- `params.niagara_system`
- `params.custom_python`

Inside `params.niagara_system`:

- `warmup_time`
- `warmup_tick_delta`
- `emitters`
- `custom_python`
- `finalize`

Inside each emitter entry:

- `name`
- `template` or `template_asset_path`
- `enabled`
- `local_space`
- `sim_target`
- `detail_bit_mask`
- `modules`
- `renderers`
- `set_parameters_directly`
- `remove_module_scripts`
- `custom_python`

Inside each module entry:

- `name`
- `script_asset`
- `execution_category`
- `script_version`
- `enabled`
- `parameters`

Inside each renderer entry:

- `name`
- `renderer_type` or `renderer_class`
- `set_editor_properties`
- `bindings`

## Built-in aliases

Emitter template aliases:

- `empty`
- `minimal`
- `simple_sprite_burst`
- `directional_burst`
- `omnidirectional_burst`
- `fountain`
- `location_based_ribbon`
- `dynamic_beam`
- `static_beam`
- `upward_mesh_burst`

System template aliases:

- `simple_explosion`
- `directional_burst`
- `radial_burst`
- `attribute_reader_trails`
- `minimal_lightweight`

Common module aliases:

- `initialize_particle`
- `initialize_ribbon`
- `spawn_burst_instantaneous`
- `spawn_rate`
- `spawn_per_unit`
- `add_velocity`
- `add_velocity_in_cone`
- `scale_velocity`
- `scale_color`
- `scale_color_by_speed`
- `scale_sprite_size`
- `sprite_size_scale`
- `sprite_size_scale_by_speed`
- `sprite_size_scale_by_velocity`
- `sprite_rotation_rate`
- `sprite_facing_and_alignment`
- `solve_forces_and_velocity`

## Practical guidance

- Prefer `NiagaraSystem` jobs for production effect authoring. That path exposes full emitter/module/renderer assembly.
- Use standalone `NiagaraEmitter` jobs mainly for reusable source emitters and copy/template workflows.
- If a specific module input or renderer property is too custom for the declarative layer, switch to `custom_python` instead of forcing the schema.
- Parameter names inside `modules[].parameters` must match the target Niagara module's exposed input names.
