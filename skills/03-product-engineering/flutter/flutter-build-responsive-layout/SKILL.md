# Flutter Adaptive Layout Guidelines

## Core Principles

The documentation emphasizes using **available window space** rather than device type to drive layout decisions. Key measurements include:

- `MediaQuery.sizeOf(context)` for app window dimensions
- `LayoutBuilder` with `constraints.maxWidth` for parent-based sizing
- Avoid orientation-based switches at the widget tree top

## Layout Construction

The adaptive workflow relies on three main patterns:

1. **Space Distribution**: Use `Expanded` and `Flexible` within flex containers to allocate proportional space
2. **Width Constraints**: Wrap full-width components in `ConstrainedBox` with defined `maxWidth` values
3. **Lazy Rendering**: Employ `ListView.builder` and `GridView.builder` for efficient list handling

## Critical Considerations

- Don't lock screen orientation, as this "causes severe layout issues on foldable devices"
- Support keyboard and mouse inputs alongside touch
- Use `SliverGridDelegateWithMaxCrossAxisExtent` to auto-adjust grid columns based on available space

## Practical Implementation

The examples demonstrate:
- Conditional layout switching at a 600-pixel breakpoint
- Centering constrained content within expanded containers
- Builder patterns for responsive grid creation

This approach ensures consistent, functional layouts across phones, tablets, foldables, and desktop windows without relying on hardware detection.
