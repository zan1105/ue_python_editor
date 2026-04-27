# Unreal Python API Local Snapshot

This folder stores a local snapshot of the official Unreal Engine Python API landing page for `ue_python_editor`.

Source:
- <https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/>

Refresh:
- `powershell -ExecutionPolicy Bypass -File tools/update_ue_python_api_reference.ps1`

Current files:
- `index.html`: downloaded landing page snapshot
- `snapshot.json`: fetch metadata for the current local copy
- `symbol_index.json`: parsed symbol-to-page map for offline lookup helpers
- `class/*.html`: optional locally cached symbol pages downloaded on demand

Usage policy:
- Prefer this local snapshot for quick symbol or workflow lookup while authoring `ue_python_editor` jobs and handlers.
- If a required API detail is not present in the snapshot, refresh it first. Only fall back to the live Epic site when the refreshed local snapshot is still insufficient.
