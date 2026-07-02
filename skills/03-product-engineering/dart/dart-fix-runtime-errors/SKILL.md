# Dart Static Analysis Error Resolution Guide

## Key Principles

**Type System:** The guide emphasizes maintaining sound typing through proper method overrides, explicit generic annotations, and avoiding unsafe downcasts. It recommends enabling `strict-casts: true` in analysis options.

**Null Safety:** Variables should be marked with `?` for nullable types or `!` for assertions. The `late` keyword defers initialization checks for non-nullable variables guaranteed to initialize before use.

**Error Handling:** The document distinguishes between recoverable exceptions (catch `Exception` subtypes) and programming errors (never catch `Error` types). Use `rethrow` to preserve stack traces.

## Resolution Workflow

The four-step process involves:

1. Running `dart analyze . --fatal-infos` to identify errors
2. Applying `dart fix --apply` for automated corrections
3. Manually resolving remaining issues based on error category
4. Verifying with `dart analyze` and `dart test`

Each error type has specific remediation guidance—null safety issues need optional chaining or `late`, type mismatches require explicit annotations, and invalid overrides need parameter widening or the `covariant` keyword.

The document includes practical examples demonstrating fixes for dynamic list assignments, contravariance violations, and null safety initialization patterns.
