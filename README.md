# F1 practice vs qualifying project (local version)

Runs the Math 5465 project notebook on your own computer, inside a Docker container, from VS Code.

```
f1-project/
├── .devcontainer/
│   └── devcontainer.json # tells VS Code how to build and open the container
├── .vscode/
│   └── extensions.json   # recommends the extensions below
├── Dockerfile            # Python 3.12 + everything in requirements.txt
├── docker-compose.yml    # optional: JupyterLab in the browser instead of VS Code
├── requirements.txt
├── notebooks/
│   └── MATH_5465_Project.ipynb
└── data/                 # api caches and saved tables end up here
```

## Run it in VS Code (recommended)

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and start it.
2. In VS Code, install the **Dev Containers** extension (`ms-vscode-remote.remote-containers`).
3. File → Open Folder → pick this `f1-project` folder.
4. When VS Code offers **Reopen in Container**, click it. Or open the command palette (`Ctrl+Shift+P` / `Cmd+Shift+P`) and run **Dev Containers: Reopen in Container**.
   The first build takes a few minutes. Later it opens in seconds.
5. Open `notebooks/MATH_5465_Project.ipynb`. If VS Code asks for a kernel, pick **Python 3.12** (`/usr/local/bin/python`).
6. Click **Run All**.

The Python and Jupyter extensions are installed inside the container automatically. The whole project folder is shared with the container, so notebook edits and downloaded data stay on your computer.

To go back to working outside the container: command palette → **Dev Containers: Reopen Folder Locally**.

## Reuse what you already downloaded in Colab (optional)

Copy these from your Google Drive (`MyDrive`) into `data/` to skip downloading everything again:

- `f1_results_2023_2024.parquet`
- `f1_weather_2023_2024.parquet`
- the `ff1_cache` folder (contains `openf1/` and `jolpica/`)

## Other ways to run it

**JupyterLab in the browser (Docker):** `docker compose up --build` in this folder, then open http://localhost:8888. Stop with `Ctrl+C` or `docker compose down`.

**VS Code without Docker:**

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then open the notebook in VS Code and pick the `.venv` interpreter as the kernel. The data folder defaults to `../data` relative to the notebook, so the same `data/` folder is used.

## Notes

- `REBUILD = False` at the top of the collection cell loads the saved table instead of collecting again. Set it to `True` to rebuild. Saved API answers are still reused, so a rebuild takes seconds.
- A first run with an empty `data/` folder makes about 95 Jolpica requests and about 220 OpenF1 requests, spaced out to respect their rate limits, so expect roughly 10 to 15 minutes.
- Formula 1's own timing data still needs a paid F1TV account when running locally, which is why practice laps come from OpenF1.
