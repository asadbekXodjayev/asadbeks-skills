# Flutter Integration Testing Guide

This document outlines Flutter integration testing using the `integration_test` package and Flutter Driver extensions.

## Key Setup Steps

The guide recommends adding development dependencies via:
```
flutter pub add 'dev:integration_test:{"sdk":"flutter"}'
flutter pub add 'dev:flutter_test:{"sdk":"flutter"}'
```

Enable the Flutter Driver extension in your app entry point by importing `package:flutter_driver/driver_extension.dart` and calling `enableFlutterDriverExtension();` before `runApp()`.

## Interactive Exploration Workflow

Before writing permanent tests, you can use MCP tools to explore your app:
- Launch the application with `launch_app`
- Discover widget structure via `get_widget_tree`
- Simulate interactions with `tap`, `enter_text`, and `scroll`
- Verify state changes using `get_health` or `waitFor`

## Test Structure

Tests belong in `integration_test/` with names following the `<name>_test.dart` convention. Initialize bindings with `IntegrationTestWidgetsFlutterBinding.ensureInitialized();` and use `WidgetTester` APIs for assertions and interactions.

## Execution

Run tests via `flutter drive --driver=test_driver/integration_test.dart --target=integration_test/app_test.dart`. The guide provides platform-specific commands for Chrome, web, Android, and Firebase Test Lab environments.

## Feedback Loop

If tests fail with `PumpAndSettleTimedOutException`, investigate infinite animations. If widgets aren't found, use `scrollUntilVisible` to force mounting before re-running.
