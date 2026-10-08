import marimo

__generated_with = "0.10.0"
app = marimo.App(width="medium", auto_download=["ipynb"])


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
        # Workspace Marimo Notebook Template
        Welcome to the **Antigravity** Python + Marimo project template.
        
        ### Features
        - **Reactive execution:** Changes in upstream cells immediately propagate to dependents.
        - **Source integration:** Packages placed in `src/` are directly importable.
        - **Interactive UI:** Dynamic controls with `mo.ui` widgets.
        """
    )
    return


@app.cell
def _():
    # Import modules from src/ directory
    import core
    from core import ureg, Quantity

    return Quantity, core, ureg


@app.cell
def _(mo):
    # Interactive UI controls
    length_input = mo.ui.slider(start=1, stop=100, step=1, value=15, label="Length (m)")
    width_input = mo.ui.slider(start=1, stop=50, step=1, value=8, label="Width (m)")
    mo.hstack([length_input, width_input], justify="start")
    return length_input, width_input


@app.cell
def _(Quantity, length_input, mo, width_input):
    # Reactive calculation using Pint units from src/core
    len_val = Quantity(length_input.value, "meter")
    wid_val = Quantity(width_input.value, "meter")
    area = len_val * wid_val

    mo.md(
        f"""
        ### Calculation Results
        - **Dimensions:** {len_val:~} × {wid_val:~}
        - **Computed Area:** **{area:~}**
        """
    )
    return area, len_val, wid_val


if __name__ == "__main__":
    app.run()
