# Unreal Python API Local Snapshot

This folder stores a local snapshot of the official Unreal Engine Python API landing page for `ue_python_editor`.

Source:
- <https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/>

From the framework root in PowerShell

```powershell
./tools/update_ue_python_api_reference.ps1 -Version 5.9 -Symbols EditorAssetSubsystem,ToolsetDefinition,AgentSkillToolset
python tools/query_ue_python_api_reference.py --version 5.9 --symbol ToolsetDefinition
```

The updater verifies the version in the Epic page title and uses the ignored cache `versions/<major.minor>/`. After a successful refresh, `current.txt` selects the default snapshot. A custom `-OutputDir` keeps the active version unchanged. The bundled legacy index remains available through `--version 5.7`. Explicit versions never fall back to a different release.

Current files:
- `index.html`: downloaded landing page snapshot
- `snapshot.json`: fetch metadata for the current local copy
- `symbol_index.json`: parsed symbol-to-page map for offline lookup helpers
- `class/*.html`: optional locally cached symbol pages downloaded on demand

Usage policy:
- Prefer this local snapshot for quick symbol or workflow lookup while authoring `ue_python_editor` jobs and handlers.
- If a required API detail is not present in the snapshot, refresh it first. Only fall back to the live Epic site when the refreshed local snapshot is still insufficient.
