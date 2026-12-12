# Predicting the F1 podium from the starting grid

Final group project for Math 5465 (Mathematics of Machine Learning and Data Analysis, University of Minnesota). The question: can the podium finishers of a Formula 1 race be predicted from the starting grid, and do other pre-race variables (qualifying, practice pace, recent form, weather, team) make the prediction better? The analysis uses the 2023 to 2025 seasons (70 races), implements every model from scratch in NumPy, and finally tries the models on the first three races of 2026.

**Just want to see the results?** Open [`docs/F1_Podium_Project_report.html`](docs/F1_Podium_Project_report.html) in a browser (download it first if you are on GitHub). It is the full notebook with all charts, no code, and needs no installation or internet connection. [`docs/F1_Podium_Project.html`](docs/F1_Podium_Project.html) is the same with the code shown.

## Contents

1. [Repo layout](#repo-layout)
2. [Prerequisites](#prerequisites) for [macOS](#macos), [Windows](#windows) and [Linux](#linux)
3. [Get the project](#get-the-project)
4. [Run the notebook](#run-the-notebook): [A. VS Code dev container](#a-vs-code-dev-container-recommended), [B. JupyterLab with docker compose](#b-jupyterlab-in-the-browser-with-docker-compose), [C. Virtual environment without Docker](#c-virtual-environment-without-docker)
5. [Data and the API cache](#data-and-the-api-cache)
6. [Charts](#charts)
7. [HTML export](#html-export)
8. [Changes from the reference script](#changes-from-the-reference-script)
9. [Troubleshooting](#troubleshooting)

## Repo layout

```
f1-project/
├── notebooks/
│   ├── F1_Podium_Project.ipynb     # the project: all analysis lives here
│   └── MATH_5465_Project.ipynb     # earlier analysis (finish vs practice pace), kept for reference
├── data/                           # API caches and saved tables (not in git, see "Data")
│   ├── ff1_cache/openf1/           #   saved OpenF1 answers (practice laps, weather, sessions)
│   ├── ff1_cache/jolpica/          #   saved Jolpica answers (schedules, grid, results, qualifying)
│   ├── f1_podium_results_2023_2025.parquet
│   ├── f1_weather_2023_2025.parquet
│   ├── f1_podium_results_2026_r1_r3.parquet   # the three 2026 races of section 8
│   └── f1_weather_2026_r1_r3.parquet
├── plots/                          # charts 01 to 12, saved by the notebook as interactive HTML
├── docs/                           # HTML exports of the notebook (see "HTML export")
├── scripts/
│   └── export_html.py              # runs the notebook and writes the files in docs/
├── Dockerfile                      # Python 3.12.16 + everything in requirements.txt
├── docker-compose.yml              # JupyterLab in the browser on localhost:8888
├── .devcontainer/devcontainer.json # VS Code dev container setup
└── requirements.txt                # exact package versions (see "Pinned versions")
```

The notebook finds its data through the `F1_DATA_DIR` environment variable. If it is not set, it uses `../data` relative to the notebook, which is the `data/` folder above. Both Docker setups set it for you.

## Prerequisites

You need **Git** and **VS Code** on every OS. After that, pick what matches how you want to run the notebook (see [Run the notebook](#run-the-notebook)):

- Options A and B need **Docker**. Python on your own computer is not needed.
- Option C needs **Python 3.12**. Docker is not needed.

Installing both does no harm.

### macOS

Works on both Apple Silicon (M1 and later) and Intel Macs. **On an Intel Mac, use the Docker options (A or B).** A few of the pinned packages have no ready-made Intel macOS version, so option C would have to compile them, which needs Xcode's command line tools and a Rust compiler.

1. **Homebrew** (optional, but makes the rest one command each). Install it from [brew.sh](https://brew.sh). On Apple Silicon it lives in `/opt/homebrew`; follow the "Next steps" the installer prints so that `brew` is on your `PATH`.
2. **Git:** `brew install git`, or run `xcode-select --install` to get Apple's command line tools, which include Git.
3. **VS Code:** `brew install --cask visual-studio-code`, or download it from [code.visualstudio.com](https://code.visualstudio.com/). Then install the extensions it recommends when you open the project (Dev Containers, Python, Jupyter).
4. **Docker Desktop** (options A and B): `brew install --cask docker-desktop`, or download it from [docker.com](https://www.docker.com/products/docker-desktop/). On the download page, pick **Apple Silicon** or **Intel chip** to match your Mac (Apple menu > About This Mac). Open Docker Desktop once and wait until it says it is running.
5. **Python 3.12** (option C): `brew install python@3.12`, which gives you the `python3.12` command. Or use the macOS installer from [python.org](https://www.python.org/downloads/macos/).

Apple Silicon notes:

- macOS 12 (Monterey) or newer is needed, for the pinned `pyarrow`.
- The Docker image (`python:3.12-slim`) and every package in `requirements.txt` are available natively for Apple Silicon, so nothing runs under Rosetta emulation and you don't need to change any settings.
- If you install the Intel version of Homebrew or Python by mistake (under `/usr/local` instead of `/opt/homebrew`), packages may be built for the wrong architecture. `python3.12 -c "import platform; print(platform.machine())"` should print `arm64`.

### Windows

Windows 10 (22H2) or Windows 11. The commands below work in PowerShell. The `winget` ones also work in Command Prompt.

1. **Git:** `winget install -e --id Git.Git`, or download it from [git-scm.com](https://git-scm.com/download/win). The default installer options are fine.
2. **VS Code:** `winget install -e --id Microsoft.VisualStudioCode`, or download it from [code.visualstudio.com](https://code.visualstudio.com/). Then install the extensions it recommends when you open the project (Dev Containers, Python, Jupyter).
3. **Docker Desktop with WSL 2** (options A and B):
   1. Open PowerShell **as Administrator**, run `wsl --install`, and restart the computer. This installs WSL 2, which Docker Desktop uses to run Linux containers. If WSL is already installed, run `wsl --update` instead.
   2. `winget install -e --id Docker.DockerDesktop`, or download it from [docker.com](https://www.docker.com/products/docker-desktop/). Leave **Use WSL 2 instead of Hyper-V** checked during setup.
   3. Start Docker Desktop and wait until it says it is running.
4. **Python 3.12** (option C): `winget install -e --id Python.Python.3.12`, or the installer from [python.org](https://www.python.org/downloads/windows/). With the python.org installer, check **Add python.exe to PATH** on the first screen. Both installers also install the **`py` launcher**, which lets you choose a Python version on the command line: `py -3.12 --version` should print `Python 3.12.x`. Use `py -3.12` wherever this README says `python3.12`.

### Linux

Any recent distribution. Commands are given for Debian/Ubuntu and for Fedora.

1. **Git and Python 3.12** (Python only for option C):
   - Debian/Ubuntu: `sudo apt update && sudo apt install git python3.12 python3.12-venv`. The `python3.12-venv` package is required: without it, `python3.12 -m venv` fails with "ensurepip is not available". Ubuntu 24.04 ships Python 3.12. On other releases, if `python3.12` is not found, use the Docker options or add the [deadsnakes PPA](https://launchpad.net/~deadsnakes/+archive/ubuntu/ppa) (Ubuntu only).
   - Fedora: `sudo dnf install git python3.12`. Fedora packages older Python versions alongside the default one, and `venv` is included.
2. **VS Code:** follow [code.visualstudio.com/docs/setup/linux](https://code.visualstudio.com/docs/setup/linux) (a `.deb` or `.rpm` package, or `sudo snap install code --classic` on Ubuntu). Then install the extensions it recommends when you open the project (Dev Containers, Python, Jupyter).
3. **Docker Engine and the compose plugin** (options A and B). Docker Desktop is not needed on Linux.
   - Debian/Ubuntu: follow the "Install using the apt repository" steps for [Ubuntu](https://docs.docker.com/engine/install/ubuntu/) or [Debian](https://docs.docker.com/engine/install/debian/), which end with
     `sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin`.
     Do not use the distribution's own `docker.io` package; it often lacks the compose plugin.
   - Fedora:
     ```bash
     sudo dnf install dnf-plugins-core
     sudo dnf config-manager addrepo --from-repofile https://download.docker.com/linux/fedora/docker-ce.repo
     sudo dnf install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
     ```
   - Then, on both:
     ```bash
     sudo systemctl enable --now docker   # start Docker now and at every boot
     sudo usermod -aG docker $USER        # let your user run docker without sudo
     ```
     **Log out and back in** (or restart) so the group change takes effect, then check with `docker run hello-world` and `docker compose version`.

## Get the project

```bash
git clone <repo-url> f1-project
cd f1-project
```

Then copy the shared `data/` folder into the project folder (see [Data and the API cache](#data-and-the-api-cache)). It is not in git. Without it the notebook still works, but the first run downloads everything again, which takes 20 to 30 minutes.

## Run the notebook

Three options, from least to most setup on your own computer. All three use the same `data/`, `plots/` and `docs/` folders in the project, so you can switch between them.

### A. VS Code dev container (recommended)

VS Code builds a container with Python 3.12 and every package, and runs the notebook inside it. The commands are the same on every OS.

1. Start Docker (Docker Desktop on macOS and Windows; on Linux it is already running after the setup above).
2. In VS Code, install the **Dev Containers** extension (`ms-vscode-remote.remote-containers`).
3. **File > Open Folder** and pick the `f1-project` folder.
4. Click **Reopen in Container** when VS Code offers it. Or open the command palette (`Ctrl+Shift+P`, or `Cmd+Shift+P` on macOS) and run **Dev Containers: Reopen in Container**. The first build takes one to three minutes; after that it opens in seconds.
5. Open `notebooks/F1_Podium_Project.ipynb`. If VS Code asks for a kernel, pick **Python 3.12** (`/usr/local/bin/python`).
6. Click **Run All**. With the cached data it finishes in about 30 seconds.

The project folder is shared with the container, so notebook edits, data, charts and exports stay on your computer. To leave the container: command palette > **Dev Containers: Reopen Folder Locally**.

### B. JupyterLab in the browser with docker compose

The same commands work in a macOS/Linux terminal and in Windows PowerShell. Run them in the project folder, with Docker running:

```bash
docker compose up --build
```

1. Wait until the log shows `Jupyter Server ... is running at:` followed by `http://127.0.0.1:8888/lab`.
2. Open **http://localhost:8888** in your browser. There is no password; the port is only reachable from your own computer.
3. In the file browser, open `notebooks/F1_Podium_Project.ipynb`, then **Run > Run All Cells**.
4. To stop, press `Ctrl+C` in the terminal, then run `docker compose down`.

The first `--build` takes one to three minutes. Later, `docker compose up` alone starts in a few seconds. Add `--build` again after `requirements.txt` changes.

**Linux only:** the container runs as user id 1000, the first user account on most Linux systems, so files it creates belong to you. If `id -u` prints something else, build with your own id:

```bash
HOST_UID=$(id -u) docker compose up --build
```

(macOS and Windows don't need this, and the VS Code dev container handles it automatically.)

### C. Virtual environment without Docker

Create the environment once, in the project folder:

macOS and Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows Command Prompt (cmd):

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell refuses to run `Activate.ps1` with "running scripts is disabled on this system", allow local scripts for your user once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

(Or `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` to allow it for the current window only.)

When the environment is active, your prompt starts with `(.venv)`. Activate it again in every new terminal. Then either:

- **VS Code:** open `notebooks/F1_Podium_Project.ipynb`, click **Select Kernel** (top right), choose **Python Environments**, then the `.venv` one, and click **Run All**.
- **JupyterLab:** run `jupyter lab` and open the notebook in the browser tab that appears.

The installation takes about a minute. Python 3.12 matches the Docker image; 3.15 was also tested with the same package versions.

### Pinned versions

`requirements.txt` lists the exact version of every package (121 in all, including the ones installed indirectly), and the `Dockerfile` names the exact Python image, both as tested on 2026-12-11. So every setup installs exactly what produced the results in `docs/`, and nothing changes on a rebuild. To upgrade something on purpose, change its pin, reinstall (`--build` for Docker), rerun the notebook and compare the results. Checked platforms: Linux (x86 and ARM), Windows x64, and Apple Silicon Macs on macOS 12 or newer.

## Data and the API cache

The notebook collects its data from two free APIs:

- **Jolpica** (the community replacement for the Ergast API), through FastF1's `Ergast` interface: schedules, starting grid, finishing positions, DNF status, teams, qualifying.
- **OpenF1**: practice lap times, track weather and session lists. Its free history starts in 2023, which is why the project covers 2023 to 2025.

**The cache.** Every API answer is saved in `data/ff1_cache/` (`jolpica/` and `openf1/`, one file per request) the first time it is fetched. After that it is read from disk, without any network access or waiting. The cleaned tables are also saved as `data/f1_podium_results_2023_2025.parquet` and `data/f1_weather_2023_2025.parquet`, and the 2026 races of section 8 as `data/f1_podium_results_2026_r1_r3.parquet` and `data/f1_weather_2026_r1_r3.parquet`. `REBUILD` applies to both.

**First run with an empty `data/` folder.** The notebook makes roughly 150 Jolpica requests and 400 OpenF1 requests. It spaces them out to stay under the free rate limits (Jolpica one per second, OpenF1 about 24 per minute), so expect **20 to 30 minutes**. It prints each race as it goes. If it is interrupted, just run it again: everything already downloaded is reused.

**`REBUILD`.** The first line of the collection cell (in section 1, "Collection") is `REBUILD = False`:

- `False` (default): if the saved parquet tables exist, they are loaded and collection is skipped. With the shared `data/` folder, the whole notebook runs in about 30 seconds.
- `True`: the tables are rebuilt from the API answers. Answers already in the cache are not downloaded again, so this is still quick. Only requests missing from the cache go to the APIs.

**Reusing an existing `data/` folder.** `data/` is not in git, so get a copy from a teammate or the group's shared drive, and copy the **whole folder**, including `ff1_cache/` with its `openf1/` and `jolpica/` subfolders, into the project as `data/`. **Never delete `data/`**: rebuilding it from scratch takes 20 to 30 minutes.

- If you run with option C, you can instead point the notebook at a `data` folder somewhere else by setting `F1_DATA_DIR` before starting VS Code or Jupyter. In macOS/Linux: `export F1_DATA_DIR=/path/to/data`. In PowerShell: `$env:F1_DATA_DIR = "C:\path\to\data"`. Charts are then saved in a `plots` folder next to that `data` folder.
- The Docker options always use the project's own `data/` folder.

The older `f1_results_2023_2024.parquet` and `f1_weather_2023_2024.parquet` files belong to the reference notebook `MATH_5465_Project.ipynb`.

## Charts

Each chart is shown in the notebook and also saved as an interactive HTML file in `plots/`, numbered `01` to `12` (for example `plots/01_podium_by_grid.html`). Open them in any browser. These files load plotly.js from the internet, so they need a connection. The [HTML export](#html-export) works offline.

**Saving a chart as PNG** (for the report or slides): hover over the chart and click the **camera icon** ("Download plot as a png") in the toolbar at its top right. This works in the notebook, in the `plots/` files and in the HTML export. The PNG is saved at twice the screen resolution to your browser's downloads folder.

## HTML export

`scripts/export_html.py` runs the notebook from top to bottom and writes two self-contained HTML files:

- `docs/F1_Podium_Project.html`: code, outputs and charts
- `docs/F1_Podium_Project_report.html`: the "report view", with code cells hidden

Each file is about 5 MB because plotly.js is embedded, so the charts work offline and the files can be emailed or uploaded as they are. The notebook file itself is not changed.

Run it from the project folder:

| Setup | Command |
|---|---|
| Docker (any OS) | `docker compose run --rm jupyter python scripts/export_html.py` |
| Dev container (VS Code terminal) | `python scripts/export_html.py` |
| Virtual environment, macOS/Linux | `python scripts/export_html.py` (with `.venv` active) |
| Virtual environment, Windows | `python scripts\export_html.py` (with `.venv` active) |

It takes about 30 seconds with the cached data. Options:

- `--no-execute` exports the outputs already saved in the notebook without running it. This is useful if the data folder isn't available.
- `--out-dir FOLDER` writes the files somewhere other than `docs/`.

The exported pages print the path of the data folder they were run with. Export through Docker if you share them, so they show `/project/data` instead of a path from your own computer.

Why a script and not plain `jupyter nbconvert --to html`: plotly charts are saved in the notebook in a format that only a live Jupyter session draws, so a plain export leaves the charts blank. The script converts each chart to regular HTML and embeds plotly.js once.

Math formulas in the markdown cells are typeset by MathJax, which loads from the internet. Offline, they show as raw `$...$` text; everything else, including the charts, works offline.

## Changes from the reference script

The group also has a reference script (scikit-learn, one `.py` file) that was updated in December to switch its weather source from Open-Meteo to OpenF1 and to predict the first three races of 2026. Its models did not change: they are still scikit-learn's. The notebook already used OpenF1 weather, so these are the parts that were brought over, written from scratch like the rest of the notebook:

| Change | Where in the notebook |
|---|---|
| **Kernel SVM (RBF)**: soft-margin SVM with the squared hinge loss, solved by gradient descent on the kernel coefficients | section 4, and in every comparison table |
| **Kernel PCA + k-NN**: RBF kernel, centered kernel matrix, eigendecomposition, then the same k-NN as PCA + k-NN | section 4 |
| **Neural network**: one hidden layer of tanh units, sigmoid output, trained by gradient descent with hand-written backpropagation | section 4 |
| **Track temperature** (`RaceTrackTemp`) as a feature in the conditions group. It was already collected but not used | section 2 |
| **2026 rounds 1 to 3**: predictions for Australia, China and Japan, compared with the real podiums, with chart 12 | section 8 (new) |

With these, the notebook covers the syllabus methods the reference script has (kernel SVM, kernel PCA, neural networks) without using scikit-learn.

Notes on how they were brought over:

- The reference script types the 2026 grids, results and weather into the code. The notebook downloads them from Jolpica and OpenF1 instead, through the same cached helpers as the 2023 to 2025 data, so they get practice pace and recent form like every other race. (The typed-in grids and podiums matched Jolpica.)
- Team columns are left out for 2026: they describe 2023 to 2025 cars, and 2026 has new rules and two new teams. Audi is treated as Sauber's successor (`TEAM_LINEAGE`) for team form.
- The collection, weather and feature steps are now functions (`collect_race`, `weather_row`, `build_features`) so section 8 reuses them. Their output for 2023 to 2025 is unchanged.

Results after the changes, as in `docs/`:

- Cross-validated podium hit rate on the 60 development races: kernel SVM 73.9% (now the best method), L1 logistic 73.3%, lasso 72.8%, kernel PCA + k-NN 72.2%, neural net 71.7%, grid baseline 68.9%.
- Held-out test races: kernel SVM 70.0%, tied with least squares and LDA. Kernel PCA + k-NN scored 60.0%, the neural net 66.7%, and the grid baseline 66.7%.
- 2026 rounds 1 to 3: in Australia and Japan every approach got 2 of the 3 podium places. In China the grid baseline, least squares and LDA got all 3 (78% over the three races); the other methods picked Piastri over Hamilton because of McLaren's 2025 form, and Piastri did not start (67%). With only nine podium places, this is an illustration, not evidence for or against any method.
- Track temperature changed little: the L1 model sets its weight to zero.

## Troubleshooting

**HTTP 429 / "rate limit, waiting ..." messages.** The APIs limit how fast you can ask: OpenF1's free tier allows 3 requests per second and 30 per minute, and Jolpica has similar limits. The notebook already spaces requests out, and when it still gets a 429 ("Too Many Requests") it waits and retries on its own (up to 5 or 6 times, waiting longer each time). Just let it run. If it eventually stops with "kept rate limiting", wait a few minutes and run the notebook again; the cache keeps everything downloaded so far. Avoid running the collection in two places at the same time with the same network connection.

**FastF1 `session.load()` returns nothing or fails.** Formula 1's own live-timing data, which FastF1's `session.load()` uses, has required a paid F1TV account since October 2026, so it no longer works without one. This project never calls it: race data comes from Jolpica and practice and weather from OpenF1. If you extend the notebook, use the `ergast()` and `openf1()` helpers in the "Helpers" section, not `session.load()`.

**Docker isn't running.** Errors like `Cannot connect to the Docker daemon` (macOS/Linux), `error during connect ... dockerDesktopLinuxEngine` (Windows), or VS Code saying Docker is not available.

- macOS/Windows: start Docker Desktop and wait until it says it is running, then try again.
- Linux: `sudo systemctl start docker`. If you get `permission denied ... docker.sock`, your user is not in the `docker` group yet: run `sudo usermod -aG docker $USER` and log out and back in.
- Windows: if Docker Desktop complains about WSL, run `wsl --update` in an Administrator PowerShell and restart.

**Port 8888 is already in use** (`Bind for 127.0.0.1:8888 failed: port is already allocated`). Another Jupyter server or container is using the port.

- Find what's using it. macOS/Linux: `lsof -i :8888`. Windows: `netstat -ano | findstr :8888`, then look up the process id in Task Manager.
- If it's an old run of this project, stop it with `docker compose down`.
- If it's a local Jupyter server, `jupyter server stop 8888` stops it.
- Or use another port: in `docker-compose.yml`, change `"127.0.0.1:8888:8888"` to `"127.0.0.1:8889:8888"` and open http://localhost:8889.

**VS Code: "unable to find user f1" (or another error) when reopening the dev container.** VS Code reuses the container it built last time, so after the `Dockerfile`, `requirements.txt` or `.devcontainer/devcontainer.json` change (for example after a `git pull`), an old container may not match the new setup. Command palette > **Dev Containers: Rebuild Container** (or **Rebuild and Reopen in Container**) builds a fresh one. Your notebooks, `data/`, `plots/` and `docs/` are in the project folder on your computer, so a rebuild doesn't touch them.

**Linux: "Permission denied" writing to `data/` or `plots/`.** Files created by an older version of this Docker setup, which ran as root, belong to root. Give them back to your user once, from the project folder: `sudo chown -R "$USER": data plots docs`.

**VS Code doesn't list the `.venv` kernel.** Make sure the Python and Jupyter extensions are installed, then command palette > **Python: Select Interpreter** > the one in `.venv`. Reload the window if it still doesn't show up.
