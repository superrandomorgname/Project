"""Run the podium notebook and export it to self-contained HTML files.

Usage (from the project folder, on any OS):

    python scripts/export_html.py                # run the notebook, then export
    python scripts/export_html.py --no-execute   # export the outputs already saved in the notebook

Writes two files to docs/:

    F1_Podium_Project.html          code, outputs and charts
    F1_Podium_Project_report.html   "report view": code cells hidden, outputs and charts only

The notebook file itself is never modified.

Why the charts need extra work: plotly charts in a notebook are stored as the
`application/vnd.plotly.v1+json` output type, which only a live Jupyter front end can
draw. nbconvert's static HTML skips that output type, so the charts would be missing.
This script turns every plotly output into ordinary HTML and embeds plotly.js once,
so the charts render offline with no internet connection.
"""

import argparse
import copy
import os
import sys
import time
from pathlib import Path

import nbformat
import plotly.io as pio
from plotly.offline import get_plotlyjs
from nbclient import NotebookClient
from nbconvert import HTMLExporter

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_NOTEBOOK = PROJECT_DIR / 'notebooks' / 'F1_Podium_Project.ipynb'
DEFAULT_OUT_DIR = PROJECT_DIR / 'docs'

PLOTLY_MIME = 'application/vnd.plotly.v1+json'
# same PNG export settings as the notebook's camera button
PNG_CONFIG = {'toImageButtonOptions': {'format': 'png', 'scale': 2}}


def execute(nb, notebook_path, timeout):
    """run every cell, with the notebook's own folder as the working directory
    (so the default ../data and ../plots paths resolve the same way as in Jupyter)."""
    client = NotebookClient(nb, timeout=timeout, kernel_name='python3',
                            resources={'metadata': {'path': str(notebook_path.parent)}})
    client.execute()
    return nb


def plotly_outputs_to_html(nb):
    """give every plotly output a text/html version that static HTML can display."""
    n = 0
    for cell in nb.cells:
        for out in cell.get('outputs', []):
            data = out.get('data', {})
            if PLOTLY_MIME not in data:
                continue
            fig = dict(data[PLOTLY_MIME])
            config = {**PNG_CONFIG, **fig.pop('config', {})}
            html = pio.to_html(fig, config=config, include_plotlyjs=False, full_html=False,
                               validate=False)
            # keep only the HTML version, so the exporter can't pick the JSON one
            out['data'] = {'text/html': html}
            n += 1
    return n


def to_html(nb, hide_code):
    exporter = HTMLExporter(template_name='lab')
    if hide_code:
        exporter.exclude_input = True
        exporter.exclude_input_prompt = True
        exporter.exclude_output_prompt = True
    body, _ = exporter.from_notebook_node(nb)

    # put plotly.js first in <head>, before nbconvert's require.js loads: with require.js
    # already on the page, plotly.js registers as an AMD module and window.Plotly stays undefined
    plotly_tag = f'<script type="text/javascript">{get_plotlyjs()}</script>'
    head_at = body.index('<head>') + len('<head>')
    return body[:head_at] + '\n' + plotly_tag + '\n' + body[head_at:]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--notebook', type=Path, default=DEFAULT_NOTEBOOK, help='notebook to export')
    parser.add_argument('--out-dir', type=Path, default=DEFAULT_OUT_DIR, help='folder for the HTML files')
    parser.add_argument('--no-execute', action='store_true',
                        help='export the outputs already saved in the notebook instead of running it')
    parser.add_argument('--timeout', type=int, default=3600,
                        help='seconds allowed per cell (a full data rebuild can take 30 minutes)')
    args = parser.parse_args()

    notebook_path = args.notebook.resolve()
    nb = nbformat.read(notebook_path, as_version=4)

    if args.no_execute:
        print(f'using the saved outputs in {notebook_path.name}')
    else:
        data_dir = os.environ.get('F1_DATA_DIR', str(notebook_path.parent.parent / 'data'))
        print(f'running {notebook_path.name} (data folder: {data_dir}) ...')
        start = time.time()
        try:
            execute(nb, notebook_path, args.timeout)
        except Exception as e:  # show the failing cell's error, not a long traceback
            print(f'\nthe notebook failed while running:\n{e}', file=sys.stderr)
            return 1
        print(f'  finished in {time.time() - start:.0f}s')

    n_charts = plotly_outputs_to_html(nb)
    if n_charts == 0:
        print('warning: no plotly charts found in the outputs. was the notebook run?', file=sys.stderr)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stem = notebook_path.stem
    for suffix, hide_code in [('', False), ('_report', True)]:
        out = args.out_dir / f'{stem}{suffix}.html'
        out.write_text(to_html(copy.deepcopy(nb), hide_code), encoding='utf-8')
        print(f'wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {n_charts} charts)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
