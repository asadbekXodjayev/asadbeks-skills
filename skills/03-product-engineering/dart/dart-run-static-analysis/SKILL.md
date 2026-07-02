# Dart Static Analysis and Fixing Guide

## Key Configuration Elements

The `analysis_options.yaml` file serves as the central hub for analyzer settings. The guide recommends including standard rule sets like `package:flutter_lints/recommended.yaml` and enabling strict type checking features: `strict-casts`, `strict-inference`, and `strict-raw-types`.

## Diagnostic Management

The guide outlines multiple suppression strategies:

- **File-level exclusion** via glob patterns in `analysis_options.yaml`
- **File-level suppression** using `// ignore_for_file: <diagnostic_code>`
- **Line-level suppression** with `// ignore: <diagnostic_code>`
- **Pubspec suppression** for dependency-related diagnostics

## Two-Workflow Approach

**Static Analysis Workflow** focuses on identifying issues by running `dart analyze` and reviewing diagnostic output, optionally using the `--fatal-infos` flag for stricter enforcement.

**Automated Fixes Workflow** involves executing `dart fix --dry-run` to preview changes, reviewing modifications, and applying them with `dart fix --apply`, followed by formatting and re-analysis.

## Practical Example

The documentation includes a sample configuration demonstrating formatter settings like `page_width: 100` and `trailing_commas: preserve`, along with specific rule overrides and suppression patterns for real-world scenarios.
