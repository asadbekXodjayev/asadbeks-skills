# Flutter Widget Preview System

## Key Requirements

**Valid Preview Targets:**
- Top-level functions, static methods, or parameter-less public constructors returning `Widget` or `WidgetBuilder`
- Requires importing `package:flutter/widget_previews.dart`

**Critical Constraints:**
The previewer operates in a web environment, so widgets must avoid "native plugins or APIs from `dart:io` or `dart:ffi`." Asset paths require package-based formatting like `packages/my_package_name/assets/image.png`.

## Implementation Approach

Apply the `@Preview` annotation with configurable parameters (`name`, `group`, `size`, `theme`, `brightness`). For repeated configurations across multiple widgets, extend the `Preview` class to create custom annotations.

**Advanced Pattern:**
Override the `transform()` method in custom `Preview` or `MultiPreview` classes for dynamic runtime modifications—useful when constant contexts prevent complex logic.

## Development Workflow

Launch via supported IDEs (Android Studio, IntelliJ, VS Code 3.38+) with automatic previewer startup, or use CLI: `flutter widget-preview start`. The system supports hot reload with granular restart options for global state versus local widget state changes.
