# Animation Authoring

`ue_python_editor` now supports a reusable animation authoring layer for assets that need more than simple `set_editor_properties`.

## Two layers

1. `params.factory_properties`
   Use this when the asset should be created with UE factory inputs already filled.
   Typical examples:
   - `AnimMontageFactory.target_skeleton`
   - `AnimMontageFactory.source_animation`
   - `BlendSpaceFactoryNew.target_skeleton`
   - `BlendSpaceFactoryNew.preview_skeletal_mesh`

2. `params.animation_authoring`
   Use this when the asset must be edited through UE Python calls or when nested animation data must be replaced after creation.

## Supported authoring ops

- `set_properties`
  - Sets editor properties on the current asset or another resolved target.
- `set_array_property`
  - Replaces or appends an array property.
  - Use `mode: replace` or `mode: append`.
- `set_map_property`
  - Replaces or appends a map property.
  - Use `mode: replace` or `mode: append`.
- `load_asset`
  - Loads any asset into a variable for later steps.
- `resolve_controller`
  - Resolves a controller and stores it as a variable.
  - Supported kinds: `ik_rig`, `ik_retargeter`
- `call_method`
  - Calls an instance method on the resolved target.
- `call_static`
  - Calls a classmethod or static method on a UE Python class.
- `author_control_rig_animation`
  - Creates or reuses an intermediate `LevelSequence`, spawns a preview actor, adds a Control Rig track, writes control keys, and bakes the solved pose back into the target `AnimSequence`.
  - Supports project Control Rig classes and built-in classes such as `FKControlRig`.
  - The default backend is `sequencer_export`.
  - `rig_hierarchy` is now treated as an experimental probe path only because hierarchy-local bone transforms can be written back in the wrong pose space and produce visibly twisted characters.
  - To opt into that probe path, set both `backend: rig_hierarchy` and `allow_experimental_rig_hierarchy: true`.
- `save_asset`
  - Saves the current asset or another resolved target.

## Value references

Inside `animation_authoring`, values can reference runtime objects:

- `__var`
  - Read a value stored by `load_asset`, `resolve_controller`, `call_method`, or `call_static`.
- `__self: true`
  - Refers to the current asset.
- `__ref: asset`
  - Same as `__self: true`.
- `__class`
  - Resolves a UE Python class by name.

All existing value resolvers still work inside authoring steps:

- `__type: asset`
- `__type: class`
- `__type: struct`
- `__type: enum`

## Example patterns

Create a montage from a source sequence:

```yaml
params:
  factory_properties:
    target_skeleton:
      __type: asset
      asset_path: /Game/Characters/SK_Example_Skeleton.SK_Example_Skeleton
    source_animation:
      __type: asset
      asset_path: /Game/Animations/AS_Attack.AS_Attack
  animation_authoring:
  - op: set_properties
    properties:
      enable_auto_blend_out: true
      sync_group: Combat
  - op: save_asset
```

Create and configure an IK Rig:

```yaml
params:
  animation_authoring:
  - op: resolve_controller
    kind: ik_rig
    store_as: rig
  - op: call_method
    target:
      __var: rig
    method: set_skeletal_mesh
    args:
    - __type: asset
      asset_path: /Game/Characters/SK_Example.SK_Example
  - op: call_method
    target:
      __var: rig
    method: apply_auto_generated_retarget_definition
  - op: call_method
    target:
      __var: rig
    method: apply_auto_fbik
  - op: save_asset
```

Create and configure an IK Retargeter:

```yaml
params:
  animation_authoring:
  - op: resolve_controller
    kind: ik_retargeter
    store_as: retargeter
  - op: call_method
    target:
      __var: retargeter
    method: add_default_ops
  - op: call_method
    target:
      __var: retargeter
    method: auto_map_chains
    args:
    - __type: enum
      enum: AutoMapChainType
      member: Fuzzy
    - true
  - op: save_asset
```

Create a new animation in Sequencer with a project Control Rig and bake it back into the target `AnimSequence`:

```yaml
params:
  factory_properties:
    target_skeleton:
      __type: asset
      asset_path: /Game/Assets/Characters/Shared/SK_Mannequin.SK_Mannequin
    preview_skeletal_mesh:
      __type: asset
      asset_path: /Game/Assets/Characters/Manny/S001/Meshes/SKM_Manny.SKM_Manny
  animation_authoring:
  - op: author_control_rig_animation
    backend: sequencer_export
    preview_mesh_path: /Game/Assets/Characters/Manny/S001/Meshes/SKM_Manny.SKM_Manny
    control_rig:
      class_path: /Game/Assets/Characters/Shared/Rigs/CR_Mannequin_Body.CR_Mannequin_Body_C
      layered: false
    sequence:
      asset_path: /Game/Developers/Codex/ControlRigBake/LS_EX_DrawSlash
      display_rate: 30
      start_frame: 0
      end_frame: 20
      replace_existing: true
      delete_after_export: false
    actor:
      label: Codex_EX_DrawSlash
      location: [1320, 1120, 480]
      rotation: [0, 0, 0]
      destroy_after_export: true
    controls:
    - name: upperarm_r_fk_ctrl
      keys:
      - frame: 0
        rotator: [0, 0, 0]
      - frame: 10
        rotator_offset: [-8, 0, -25]
      - frame: 20
        rotator_offset: [-18, 0, -42]
    - name: lowerarm_r_fk_ctrl
      keys:
      - frame: 0
        rotator: [0, 0, 0]
      - frame: 10
        rotator_offset: [-2, 0, -18]
      - frame: 20
        rotator_offset: [-4, 0, -30]
    - name: hand_r_fk_ctrl
      keys:
      - frame: 0
        rotator: [0, 0, 0]
      - frame: 10
        rotator_offset: [0, 0, -12]
      - frame: 20
        rotator_offset: [0, 0, -18]
    - name: body_offset_ctrl
      keys:
      - frame: 0
        position: [0, 0, 0]
      - frame: 10
        position_offset: [0, 4, 2]
      - frame: 20
        position_offset: [0, 12, 3]
    export:
      use_custom_time_range: true
      use_custom_frame_rate: true
      custom_display_rate: 30
      custom_frame_rate: 30
      custom_start_frame: 0
      custom_end_frame: 20
      export_transforms: true
      record_in_world_space: false
      create_link: false
      target_sequence_properties:
        enable_root_motion: false
        force_root_lock: false
```

Notes for `author_control_rig_animation`:

- The target asset should be an `AnimSequence` created with matching `target_skeleton` and `preview_skeletal_mesh`.
- `control_rig.class_path` accepts generated class paths such as `/Game/.../CR_Mannequin_Body.CR_Mannequin_Body_C`.
- `controls[].keys[]` can set any supported channel directly with `position`, `rotator`, `scale`, `float`, `int`, `bool`.
- `controls[].keys[]` can also use `position_offset`, `rotator_offset`, `scale_offset`, `float_offset`, or `int_offset` to author relative to the current control default at frame `0`.
- `sequencer_export` is the safe default backend.
- `rig_hierarchy` should only be used for isolated debugging while the pose-space writeback issue is unresolved.
- Use `export.target_sequence_properties` or `target_sequence_properties` when the generated `AnimSequence` should also receive root-motion flags or other final sequence properties.
- If `sequence.asset_path` is omitted, the framework creates a derived intermediate sequence under `/Game/Developers/Codex/ControlRigBake/`.
- If the sequence path is auto-generated, `delete_after_export` defaults to `true`; explicit sequence paths default to keeping the source sequence.

## Recommended workflow

- Start from the animation template YAML.
- Fill `factory_properties` first when the asset has a UE factory with meaningful inputs.
- Add `animation_authoring` only for the parts that cannot be expressed as plain properties.
- Prefer controller APIs for `IKRig` and `IKRetargeter`.
- Prefer `author_control_rig_animation` for new handcrafted actions that need anticipation, follow-through, or other non-trivial motion polish.
- Prefer property replacement for `BlendSpace.sample_data`, `BlendSpace.blend_parameters`, and similar authorable arrays.
