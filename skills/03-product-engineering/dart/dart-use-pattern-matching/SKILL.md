# Dart Pattern Matching Guide

## Key Takeaways

**Pattern Selection Depends on Context:**
The guide recommends choosing patterns based on your data structure—use Map and List patterns for JSON validation, Record patterns for multiple return values, and Object patterns with sealed classes for type-safe algebraic data types.

**Switch Expressions vs. Statements:**
"If producing a value: Use a switch expression" with syntax `switch (value) { pattern => expression, }`. For side effects, use switch statements where "Empty cases fall through to the next case."

**Core Pattern Types:**
The document covers logical operators (`||`, `&&`), relational comparisons, type casting, null-handling (`?`, `!`), and collection patterns (List, Map, Record, Object).

**Exhaustiveness Validation:**
When working with sealed classes or enums, the guide recommends running `dart analyze` to catch unhandled subtypes and ensure comprehensive pattern coverage.

**Practical Examples:**
The included examples demonstrate JSON destructuring, sealed class handling for geometric shapes, variable swapping via records, and guard clauses for conditional logic.

The workflow checklist helps developers systematically implement pattern matching by identifying data structures, selecting appropriate constructs, and validating exhaustiveness.
