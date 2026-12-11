---
name: flutter-tester
description: Flutter test engineering across layers: widget tests, integration tests, repository/DAO mocking, and isolation strategy. Use when writing or reviewing Flutter tests or setting up a Flutter testing architecture.
---

# Flutter Tester Guide

## Key Testing Layers

The framework emphasizes isolating each architectural layer:

- **Repository**: Mock DAOs and APIs
- **DAO**: Use in-memory databases with real queries
- **Provider**: Override dependencies rather than mocking providers directly
- **Service**: Mock repositories and network clients
- **Widget**: Override provider dependencies via test containers

## Essential Practices

The guide advocates for the **Given-When-Then structure** to organize test logic into clear Arrange-Act-Assert phases. A critical requirement is resetting GetIt after each test to prevent state pollution between tests.

Key technical points:

- Generate mocks using `@GenerateMocks` followed by `dart run build_runner build`
- Use **Fakes** (silent stubs) when call verification isn't needed
- Use **Mocks** when you need `when()`, `verify()`, or `thenThrow()`
- Always test both success and failure paths

## Common Pitfalls

The resource identifies seven frequent mistakes, including directly mocking providers instead of their dependencies, omitting `GetIt.I.reset()` in tearDown, and using `Future.delayed()` instead of pump methods in widget tests.

## Running & Coverage

Tests execute via `flutter test` with optional coverage flags, filterable by test name or file path.
