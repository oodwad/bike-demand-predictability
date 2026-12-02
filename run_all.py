"""Reproduce the whole analysis in stage order (Role B entrypoint).

Runs the four notebooks sequentially: 01 data/features → 02 EDA → 03 models →
04 SHAP/subgroups. Notebooks that do not exist yet are skipped with a warning,
so the pipeline can be exercised before every Role's notebook lands.

Usage:
    python run_all.py
"""
from pathlib import Path
import os

import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from nbformat.v4 import new_output

ROOT = Path(__file__).resolve().parent
NOTEBOOK_DIR = ROOT / "notebooks"

# Stage order must stay chronological: data → EDA → models → interpretation.
STAGES = [
    "01_data_and_features.ipynb",
    "02_eda.ipynb",
    "03_models.ipynb",
    "04_shap_and_subgroups.ipynb",
]


def run_notebook(name: str) -> None:
    path = NOTEBOOK_DIR / name
    if not path.exists():
        print(f"[skip] {name} is not present yet")
        return

    notebook = nbformat.read(path, as_version=4)
    shell = InteractiveShell.instance()
    code_cells = [c for c in notebook.cells if c.cell_type == "code"]

    for number, cell in enumerate(code_cells, start=1):
        with capture_output() as captured:
            result = shell.run_cell(cell.source, store_history=False)
        if not result.success:
            raise RuntimeError(f"{name} cell {number} failed") from (
                result.error_before_exec or result.error_in_exec
            )
        cell.execution_count = number
        cell.outputs = [
            new_output("stream", name=stream, text=text)
            for stream, text in (("stdout", captured.stdout), ("stderr", captured.stderr))
            if text
        ]
        cell.outputs.extend(
            new_output("display_data", data=item.data, metadata=item.metadata)
            for item in captured.outputs
        )

    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    print(f"[done] {name}")


if __name__ == "__main__":
    os.chdir(ROOT)
    for stage in STAGES:
        run_notebook(stage)
    print("All available stages finished.")
