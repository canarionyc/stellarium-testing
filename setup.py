from setuptools import setup, find_packages
from pathlib import Path

this_directory = Path(__file__).parent
requirements = []
req_file = this_directory / "requirements.txt"
if req_file.exists():
    requirements = [
        line.strip()
        for line in req_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="pytemplate-workspace",
    version="0.1.0",
    description="Python workspace template for Antigravity with Marimo support",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": ["pytest", "ruff"],
    },
)
