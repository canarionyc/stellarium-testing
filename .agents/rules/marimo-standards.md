---
name: marimo-standards
description: Best practices and rules for developing reactive notebooks and apps with Marimo.
always_on: true
---

# Marimo Reactive Notebook Guidelines

1. **Reactivity & Pure Cells:**
   - In Marimo, cells run in DAG order determined by their inputs and outputs.
   - Do not define variables with the same name across different top-level cells (no variable shadowing).
   - Avoid mutating shared collections or globals inside a cell; return new instances instead.
   - Each cell returning values must explicitly return them in a tuple, e.g., `return a, b`.

2. **UI & Layout:**
   - Use `marimo as mo`.
   - Instantiate widgets using `mo.ui.*` (e.g. `mo.ui.slider`, `mo.ui.table`, `mo.ui.dropdown`).
   - Group and arrange UI components with layout functions like `mo.hstack`, `mo.vstack`, `mo.tabs`, `mo.accordion`.

3. **Domain Code Separation:**
   - Keep heavy computation, domain models, and business logic inside packages under `src/`.
   - Notebook cells in `nb/` should import logic from `src/` and focus on visualization, parameter exploration, and reporting.
