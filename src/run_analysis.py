"""Execute the submitted Notebook using this Python environment and a fresh kernel."""
from pathlib import Path
from datetime import datetime, timezone
import importlib.metadata
import sys
import os
import time

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager


def main():
    root = Path(__file__).resolve().parents[1]
    path = root / 'notebooks' / 'CA_Earthquake_Improved.ipynb'
    notebook = nbformat.read(path, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == 'code':
            cell.outputs = []
            cell.execution_count = None
    total = sum(c.cell_type == 'code' for c in notebook.cells)
    started = time.monotonic()
    counter = {'code_cells': 0}

    def progress(cell, **kwargs):
        if cell.cell_type == 'code':
            counter['code_cells'] += 1
            print(f"Executing code cell {counter['code_cells']}/{total}", flush=True)

    manager = KernelManager(kernel_name='python3')
    # Use the active interpreter even when a system python3 kernelspec points elsewhere.
    manager.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher',
                                '-f', '{connection_file}']
    client = NotebookClient(notebook, km=manager, timeout=900, allow_errors=False,
                            resources={'metadata': {'path': str(root)}},
                            on_cell_start=progress, record_timing=True)
    try:
        client.execute(env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
    finally:
        client._cleanup_kernel()
    errors = [o for c in notebook.cells if c.cell_type == 'code'
              for o in c.get('outputs', []) if o.output_type == 'error']
    if errors:
        raise RuntimeError('Execution produced error outputs; original Notebook not replaced.')
    packages = ['numpy', 'pandas', 'matplotlib', 'scipy', 'statsmodels',
                'nbclient', 'nbformat', 'ipykernel', 'jupyterlab']
    notebook.metadata['execution_validation'] = {
        'code_cells_executed': total, 'errors': 0,
        'elapsed_seconds': round(time.monotonic() - started, 2),
        'engine': 'nbclient; fresh ipykernel; active Python interpreter',
        'python_version': sys.version.split()[0],
        'packages': {name: importlib.metadata.version(name) for name in packages},
        'completed_at_utc': datetime.now(timezone.utc).isoformat(),
    }
    temporary = path.with_suffix('.ipynb.tmp')
    nbformat.write(notebook, temporary)
    temporary.replace(path)
    print(f"SUCCESS: {total} code cells; no errors; {time.monotonic()-started:.1f} seconds.")


if __name__ == '__main__':
    main()
