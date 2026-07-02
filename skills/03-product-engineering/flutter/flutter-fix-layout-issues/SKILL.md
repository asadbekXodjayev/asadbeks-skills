# Flutter Layout Error Resolution Guide

This resource provides systematic diagnostics and fixes for common Flutter constraint violations. The core principle underlying all solutions is: **"Constraints go down. Sizes go up. Parent sets position."**

## Key Error Types

The guide identifies five primary layout failures:

1. **Unbounded Height** - Scrollables like `ListView` in a `Column` receive infinite vertical space
2. **Unbounded Width** - Text input fields in a `Row` cannot determine their width
3. **RenderFlex Overflow** - Child widgets exceed parent-allocated space (shown with yellow/black stripes)
4. **ParentData Misuse** - Widgets like `Expanded` placed outside required parents
5. **Cascading Failures** - "RenderBox was not laid out" errors that mask primary violations

## Solution Pattern

All fixes follow a consistent approach: wrap constrained children in `Expanded` or `Flexible` widgets to explicitly define their relationship to parent constraints. The workflow involves:

- Identifying the primary error message
- Applying the conditional wrapper
- Testing via hot reload
- Validating the UI visually

The guide includes three worked examples demonstrating these fixes for ListView height constraints, TextField width constraints, and text overflow scenarios.
