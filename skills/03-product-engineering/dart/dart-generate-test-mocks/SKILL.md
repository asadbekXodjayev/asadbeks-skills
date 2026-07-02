# Dart Mock Testing Guide

## Key Principles

**Dependency Injection & Testability**: The guide emphasizes designing classes that accept external services through constructors, enabling replacement with mock objects during testing.

**Critical Async Handling**: A major point highlighted is that asynchronous methods require `thenAnswer((_) async => value)` rather than `thenReturn()`. As stated in the guide: "Always use thenAnswer((_) async => value) for methods returning a Future or Stream. Never use thenReturn for asynchronous returns."

## Core Workflow

The structured approach includes:
1. Identifying external dependencies to mock
2. Injecting dependencies via constructors
3. Using `@GenerateNiceMocks` annotations in test files
4. Running `dart run build_runner build` to generate mock classes
5. Stubbing behaviors with `when()` statements
6. Verifying interactions with `verify()`

## Practical Example

The documentation includes a complete example with an `ApiService` class that accepts an `http.Client` and a corresponding test file demonstrating proper mocking of HTTP responses, including verification of method calls with argument matching.

## Troubleshooting

Common issues addressed include null errors (requiring `@GenerateNiceMocks`), async stubbing mistakes, and import mismatches in generated files.
