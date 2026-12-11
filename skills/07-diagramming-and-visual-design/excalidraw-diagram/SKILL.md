---
name: excalidraw-diagram
description: Generate Excalidraw diagrams as JSON where diagrams ARGUE (show relationships and causality), not merely display. Use when the user asks for an Excalidraw diagram or a hand-drawn-style visual argument.
---

# Excalidraw Diagram Creator Skill

This skill generates visual arguments through Excalidraw JSON files, emphasizing that "diagrams should ARGUE, not DISPLAY" by showing relationships and causality that text alone cannot convey.

## Key Design Principles

**Depth Assessment First**: Determine whether the diagram needs to be simple/conceptual (abstract shapes for mental models) or comprehensive/technical (concrete examples with evidence artifacts like code snippets and real data).

**Research Mandate**: For technical diagrams, you must look up actual specifications, JSON formats, event names, and API endpoints rather than using generic placeholders.

**Evidence Artifacts**: Technical diagrams should include concrete examples—code snippets, data formats, real event sequences, UI mockups, or actual input/output samples—to prove accuracy and provide educational value.

## Multi-Zoom Architecture

Comprehensive diagrams operate at three levels simultaneously: a summary flow overview, section boundaries that group related components, and detailed evidence artifacts within sections that teach viewers actual implementation details.

## Visual Patterns & Structure

Rather than uniform boxes, assign each concept a distinctive visual pattern:
- **Fan-out**: One-to-many relationships
- **Convergence**: Many-to-one merging
- **Timeline**: Sequence with markers
- **Tree**: Hierarchy through lines (not boxes)
- **Spiral**: Continuous loops
- **Cloud**: Abstract states

Use free-floating text by default; add containers only when they serve structural meaning.

## Large Diagram Strategy

For comprehensive diagrams, build JSON section-by-section rather than all at once to avoid token limits and ensure quality. Use descriptive IDs and namespace seeds by section to prevent collisions.

## Mandatory Validation

After generating JSON, you must render the diagram to PNG, view it, audit it against your original design vision, fix visual defects (clipping, overlaps, spacing), and iterate until the composition is balanced and matches your conceptual plan.
