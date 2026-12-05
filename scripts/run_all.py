"""Execute the analysis notebook and save its outputs back into the file.

One command refreshes every table and figure under results/.

Usage:
    python scripts/run_all.py
"""
import os
from pathlib import Path

import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from nbformat.v4 import new_output

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "CSS5230_full_pipeline.ipynb"


def run_notebook(path: Path) -> None:
    """Execute every code cell in order and store stdout plus rich output."""
    notebook = nbformat.read(path, as_version=4)
    shell = InteractiveShell.instance()

    number = 0
    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue
        number += 1
        with capture_output() as captured:
            result = shell.run_cell(cell.source, store_history=False)
        if not result.success:
            raise RuntimeError(f"{path.name} cell {number} failed") from (
                result.error_before_exec or result.error_in_exec
            )
        cell.execution_count = number
        outputs = ([new_output("stream", name="stdout", text=captured.stdout)]
                   if captured.stdout else [])
        outputs.extend(
            new_output("display_data", data=item.data, metadata=item.metadata)
            for item in captured.outputs
        )
        cell.outputs = outputs
        print(f"[{number:2d}] ok")

    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    print(f"[done] {path.name}")


if __name__ == "__main__":
    os.chdir(ROOT)
    run_notebook(NOTEBOOK)
    print("Finished.")
