# Python + Marimo Workspace Template for Google Antigravity

A batteries-included workspace template optimized for **Google Antigravity IDE** and **Marimo** reactive notebooks.

---

## 🌟 Highlights

- **Google Antigravity Ready:** Includes `.agents/` rules, skills, and root `AGENTS.md` context for seamless agentic pair-programming.
- **Marimo Reactive Notebooks:** Interactive Python notebooks and apps located in `nb/`, with dedicated launch configurations and VS Code tasks.
- **Clean `src/` Layout:** Custom-made packages are placed under `src/` and are automatically recognized by Antigravity, Pyright, and Python runtime without manual path hacking.
- **Ported & Tuned IDE Settings:** Pre-configured `.vscode/settings.json`, `.vscode/launch.json`, `.vscode/tasks.json`, and `.code-workspace` matching production patterns from `Construction`.
- **Packaging Support:** Modern `setup.py` and `pyproject.toml` with dynamic package discovery (`where="src"`), enabling editable installs (`pip install -e .`).

---

## 📁 Workspace Directory Structure

```
.
├── .agents/                    # Antigravity agent rules and skills
│   ├── rules/                  # Python and Marimo guidelines
│   └── skills/                 # Custom Marimo workflows
├── .vscode/                    # Antigravity IDE settings, launch, tasks, extensions
│   ├── settings.json           # Python paths, extraPaths, inline values
│   ├── launch.json             # Debugging for scripts and Marimo apps
│   ├── tasks.json              # Shell tasks for Marimo and Pytest
│   └── extensions.json         # Extension recommendations
├── data/                       # Input data and resources
├── docs/                       # Project documentation
├── examples/                   # Usage examples and scripts
├── img/                        # Project images and assets
├── md/                         # Markdown reports and summaries
├── nb/                         # Marimo interactive notebooks (.py)
│   ├── template_marimo.py      # Starter template Marimo reactive notebook
│   └── README.md               # Guide to using Marimo in this workspace
├── output/                     # Generated results and export artifacts
├── priv/                       # Private files / local configs (gitignored)
├── queries/                    # SQL queries and data extraction scripts
├── src/                        # Custom-made domain packages
│   ├── core/                   # Base package (units, Pint registry, domain logic)
│   └── utils/                  # Utility functions
├── tests/                      # Automated test suite (pytest)
│   └── test_setup.py           # Verification of sys.path and package imports
├── tex/                        # LaTeX documents and reports
├── .env                        # Sets PYTHONPATH=src
├── .gitattributes              # Auto line ending normalization
├── .gitignore                  # Git ignore rules for Python, Marimo, and TeX
├── AGENTS.md                   # Project guidelines for Antigravity agents
├── jupytext.toml               # Jupytext notebook pairing configuration
├── pyproject.toml              # Modern Python build metadata
├── pyrightconfig.json          # Pyright extraPaths configuration
├── pyTemplate-master.code-workspace  # Antigravity workspace definition
├── requirements.txt            # Dependency list
└── setup.py                    # Setuptools configuration
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. (Optional) Install in Editable Mode
```powershell
pip install -e .
```

### 3. Launch the Starter Marimo Notebook
To open the interactive reactive notebook editor:
```powershell
marimo edit nb/template_marimo.py
```
Or run as a web app:
```powershell
marimo run nb/template_marimo.py
```
You can also press `F5` in Antigravity IDE to run via the debugger configuration (`Marimo: Edit Current File` or `Marimo: Run App`).

### 4. Run Tests
```powershell
pytest
```
or
```powershell
python tests/test_setup.py
```

---

## 🛠 Adding Custom Packages
To add a new domain package to the workspace:
1. Create a subdirectory under `src/` (e.g., `src/my_domain/`).
2. Add an `__init__.py` file inside `src/my_domain/`.
3. Import it anywhere in your scripts, tests, or Marimo notebooks directly:
   ```python
   import my_domain
   ```
Both the Python runtime (via `.env` / `PYTHONPATH`) and the Antigravity IDE language server (via `python.analysis.extraPaths` and `pyrightconfig.json`) will recognize it immediately.
