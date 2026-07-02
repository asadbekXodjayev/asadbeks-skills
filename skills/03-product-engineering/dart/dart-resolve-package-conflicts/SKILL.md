# Dart Dependency Management Guide

## Key Principles

The foundation rests on Dart's single-version rule: "a project and all its transitive dependencies must resolve to a single, shared version of any given package." Rather than pinning exact versions in configuration files, the system uses version constraints paired with lockfiles.

## Primary Workflows

**Auditing** involves running `dart pub outdated` to categorize packages by upgrade potential—distinguishing between those eligible for updates within existing constraints versus those requiring manual constraint modifications.

**Upgrading** follows conditional logic: minor/patch updates use `dart pub upgrade --tighten` to automatically adjust lower bounds, while major version updates require manual `pubspec.yaml` edits followed by testing cycles.

**Conflict Resolution** employs targeted lockfile surgery—removing only the specific problematic package entry rather than deleting the entire lockfile, preventing uncontrolled cascading upgrades across dependencies.

## Critical Safeguards

The document emphasizes avoiding full lockfile deletion, instead recommending selective package removal followed by `dart pub get` to resolve compatible alternatives. Testing cycles (analysis and unit tests) should follow any constraint modifications to catch breaking changes early.

This approach balances reproducibility through lockfiles with flexibility via version constraints, enabling teams to manage technical debt while maintaining build stability.
