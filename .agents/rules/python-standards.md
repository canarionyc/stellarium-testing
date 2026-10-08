---
name: python-standards
description: Enforces coding standards, package import conventions, and code preservation for Python projects.
always_on: true
---

# Python Standards & Development Guidelines

1. **Source Package Imports:**
   - All custom packages reside in `src/`.
   - Never use relative imports that navigate above `src/`.
   - Always assume `src` is in `PYTHONPATH`.

2. **Code Style & Integrity:**
   - Do not remove comments from the code.
   - Do not reformat code arbitrarily.
   - Use type hints for function signatures and public APIs.
   - Prefer `pathlib.Path` over `os.path`.

3. **Package Configuration:**
   - Any new package added into `src/` should include an `__init__.py` file and export its public API in `__all__`.
