# dart-use-ffigen Skill Guide

## Overview
This guide instructs developers to use `package:ffigen` for automatically generating FFI bindings rather than writing them manually. The approach standardizes binding creation and eliminates error-prone hand-crafted code.

## Key Constraints

**Mandatory practices:**
- Never write manual `DynamicLibrary.lookup` or `@Native` external functions when headers exist
- Place generator scripts at `tool/ffigen.dart` within the package
- Store native headers in `third_party/` or `src/` directories
- Apply precise inclusion filters to minimize generated code size
- Output third-party bindings to `lib/src/third_party/` with `.g.dart` extension
- Include license preambles matching the native library's license

**Critical for optimization:**
- Enable `recordUse: (_) => true` for functions to support tree-shaking
- Specify `recordUseMapping` targets for symbol registration
- Run the generator and verify changes before finishing tasks

## Workflow Summary

1. Add `ffigen` to dev dependencies via `pubspec.yaml`
2. Create `tool/ffigen.dart` with dynamic path resolution using `Platform.script`
3. Configure `FfiGenerator` with `Headers`, `Functions`, and `Output` objects
4. Execute: `dart run tool/ffigen.dart`
5. Verify with `dart analyze` and suppress lint warnings through generator preamble configuration

## Core Configuration Objects

- **FfiGenerator**: Orchestrates parsing and code generation
- **Headers**: Configures Clang parsing with entry points and compiler flags
- **Functions**: Specifies native functions to expose with inclusion matchers
- **Output**: Sets target files, preamble text, and formatting options

The approach eliminates manual boilerplate and integrates with modern native asset compilation pipelines.
