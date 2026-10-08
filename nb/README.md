# Notebooks Directory (`nb/`)

This directory contains interactive notebooks and applications built with [Marimo](https://marimo.io/).

## Working with Marimo Notebooks

### 1. Launch Interactive Editor
Open a terminal in the workspace root and run:
```bash
marimo edit nb/template_marimo.py
```
Or use the Antigravity / VS Code task:
- Press `Ctrl+Shift+P` -> `Tasks: Run Task` -> `Marimo: Edit Active File`
- Or use the launch configuration in `launch.json`: **Marimo: Edit Current File** (`F5`)

### 2. Run as a Web Application
```bash
marimo run nb/template_marimo.py
```
Or via launch configuration: **Marimo: Run App**.

### 3. Converting Existing Jupyter Notebooks to Marimo
To convert a `.ipynb` notebook into a Marimo reactive script:
```bash
marimo convert path/to/notebook.ipynb > nb/new_marimo_notebook.py
```

### 4. Importing Custom Packages from `src/`
All packages located in `src/` (e.g. `import core`, `from core import ...`, or any custom package you create) are automatically available via `PYTHONPATH` configured in `.env`, `.vscode/settings.json`, and `pyTemplate-master.code-workspace`.
