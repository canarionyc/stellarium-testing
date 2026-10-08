---
name: marimo-workflow
description: Step-by-step workflow for creating, running, editing, and converting Marimo reactive notebooks in this workspace.
---

# Marimo Workflow Skill

## 1. Quick Commands

Task | Command
:--- | :---
Edit existing notebook | `marimo edit nb/<notebook>.py`
Create new notebook | `marimo edit nb/<new_name>.py`
Run as read-only web app | `marimo run nb/<notebook>.py`
Convert Jupyter (.ipynb) to Marimo | `marimo convert <notebook>.ipynb -o nb/<notebook>.py`
Export Marimo to static HTML | `marimo export html nb/<notebook>.py -o output/<notebook>.html`
Export Marimo to Markdown | `marimo export md nb/<notebook>.py -o md/<notebook>.md`

## 2. Typical Cell Structure

```python
import marimo

app = marimo.App(width="medium")

@app.cell
def _():
    import marimo as mo
    import core
    return mo, core

@app.cell
def _(mo):
    slider = mo.ui.slider(1, 100, value=10, label="Input Parameter")
    slider
    return slider,

@app.cell
def _(mo, slider):
    mo.md(f"Computed value: **{slider.value * 2}**")
    return

if __name__ == "__main__":
    app.run()
```
