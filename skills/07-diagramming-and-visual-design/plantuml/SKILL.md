---
name: plantuml
description: Create and convert PlantUML diagrams across 19 diagram types (sequence, class, activity, state, component, ER, Gantt, mindmap, and more). Use when the user asks for a PlantUML diagram or PlantUML-to-image conversion.
---

# PlantUML Diagram Generation and Conversion Skill

This skill covers creating and converting PlantUML diagrams across 19 different diagram types.

## Core Capabilities

The tool supports both UML diagrams (sequence, class, activity, state, component, deployment, use case, object, timing) and non-UML formats (entity-relationship, Gantt charts, mindmaps, work breakdown structures, and more).

## Key Workflows

**Primary diagram creation process** follows four structured steps:

1. Identify the appropriate diagram type from user intent
2. Create a `.puml` file with organized naming conventions
3. Convert with error handling and up to 3 retry attempts
4. Validate output and integrate image links into documentation

## Conversion Tools

The skill provides three conversion approaches:

- Standalone `.puml` file conversion to PNG or SVG formats
- Markdown processing that extracts embedded code blocks and linked diagram files
- Direct Java command-line usage for batch operations

## Prerequisites

Successful diagram generation requires Java JRE/JDK 8 or later, the `plantuml.jar` file, and optionally Graphviz for complex layouts.

## Documentation Structure

The system includes extensive reference materials organized by diagram type, comprehensive troubleshooting guides addressing over 215 documented errors, styling instructions using modern CSS-like syntax, and framework-specific examples for Spring Boot, FastAPI, Python ETL, Node.js, and React applications.
