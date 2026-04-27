# Architecture

## Layers
- `core/`: global runtime, shared schemas, JSON runner
- `domains/`: per-domain templates and handler wrappers
- `tools/`: example generation, merge, validation, execution, packaging
- `manifests/`: indexes for templates, handlers, and strategy routing
- `examples/`: generated examples, bundle examples, merged outputs, reports

## Key design choice
YAML parsing stays outside Unreal. UE-side code only reads JSON plans.

## Merge model
Operations merge only when all of the following match:
- target asset path
- handler module
- handler class
- create strategy
- compatibility bucket
