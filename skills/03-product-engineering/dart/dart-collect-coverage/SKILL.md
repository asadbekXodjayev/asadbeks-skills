# Dart and Flutter Test Coverage Guide

## Key Testing Types

The guide emphasizes three testing approaches:

- **Unit Tests:** Focus on individual functions, methods, or classes
- **Component/Widget Tests:** Validate component behavior using mock objects via `package:mockito`
- **Integration Tests:** Verify complete application flows across simulated or actual devices

## Coverage Exclusion Methods

Developers can exclude code from coverage metrics using inline directives:

- Single lines: `// coverage:ignore-line`
- Code blocks: `// coverage:ignore-start` and `// coverage:ignore-end`
- Entire files: `// coverage:ignore-file`

## Two Implementation Workflows

**Automated Approach:**
The simpler method uses `dart run coverage:test_with_coverage`, which automatically executes tests, collects JSON data from the Dart VM, and generates an LCOV report without manual steps.

**Manual Approach:**
For advanced requirements, developers can run tests with VM service enabled on a specific port, extract raw coverage data via the VM service, then convert the JSON output to LCOV format using separate commands for granular control over metrics like branch and function coverage.

## Setup Requirements

Add the `coverage` package as a `dev_dependency` (not standard dependencies) using either `dart pub add dev:coverage` for Dart projects or `flutter pub add dev:coverage` for Flutter projects.
