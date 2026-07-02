# Flutter Architecture Best Practices Guide

This document outlines a layered architectural approach for Flutter applications, organizing code into three distinct layers: UI (Presentation), Data, and Logic (Domain).

## Key Architectural Principles

The guide emphasizes **Separation of Concerns** by prohibiting the mixing of "UI rendering with business logic or data fetching." The recommended patterns include:

- **MVVM Pattern** for the UI layer, where ViewModels manage state by extending `ChangeNotifier`
- **Repository Pattern** for data access, creating a "single source of truth"
- **Optional Use Cases** for complex business logic that requires reuse across multiple ViewModels

## Project Organization

The structure follows a hybrid approach:
- **Data components** (models, repositories, services) are grouped by type
- **UI components** are grouped by feature within a `features/` directory
- **Core resources** (themes, shared widgets) are centralized

## Implementation Workflow

The guide provides an 8-step checklist for adding features:

1. Define domain models (immutable classes)
2. Create Service classes for API communication
3. Build Repositories that transform API data into domain models
4. Add conditional business logic via Use Cases if needed
5. Implement ViewModels with dependency injection
6. Create Views using `ListenableBuilder` or `AnimatedBuilder`
7. Register dependencies in a DI container
8. Execute unit tests with a feedback loop

The document includes practical code examples demonstrating a `UserRepository` consuming an `ApiClient`, alongside a `ProfileViewModel` and `ProfileView` implementation.
