---
name: draw-io
description: Generate draw.io (diagrams.net) XML diagrams that pass strict structural and style validation. Use when the user asks for a draw.io diagram or diagrams.net XML.
---

# draw.io XML Generation Specification v2.0

This specification establishes structural and stylistic requirements for AI-generated draw.io diagrams, enforced through 23 validation rules across six severity categories.

## Key Requirements

**Structural Foundation:**
The document mandates a strict hierarchy: `mxfile > diagram > mxGraphModel > root > mxCell`. Two root cells must always exist—an invisible root (`id="0"`) and a default layer (`id="1"` with `parent="0"`).

**Style String Enforcement:**
All text-bearing cells require `fontFamily=FontName;` declarations. Boolean values must use `0` or `1` rather than `true`/`false`. Font sizes should not fall below 14px, with 18px recommended.

**Edge Management:**
Edges demand `relative="1"` in their geometry and should precede vertices in XML declaration for proper Z-ordering. The specification recommends orthogonal routing with `edgeStyle=orthogonalEdgeStyle` and suggests `jumpStyle=arc` for crossing edges.

**Container Patterns:**
Three container types are supported: invisible groups (`style="group;"`), swimlanes with title bars, and custom shapes. The specification notes that "Children MUST use **relative coordinates** within their parent container."

**Japanese Text Support:**
Documents recommend allocating 30-40px width per Japanese character and defaulting to `Noto Sans JP` for cross-platform compatibility.

## Validation Tools

The `draw-mcp-validate` CLI processes single or multiple `.drawio` files, returning text or JSON output filtered by severity level (error, warning, informational).

## Source

Fetched from: https://raw.githubusercontent.com/ekusiadadus/draw-mcp/main/skills/draw-io/SKILL.md
