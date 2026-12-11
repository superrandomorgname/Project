# pinned to the exact image verified on 2026-12-11 (Python 3.12.16, Debian trixie), so rebuilds
# don't pick up a newer Python or OS. the digest covers both Intel/AMD and ARM (Apple Silicon)
FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

# don't write .pyc files, and print logs straight away
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    F1_DATA_DIR=/project/data

WORKDIR /project

COPY requirements.txt .
RUN pip install -r requirements.txt

# run as a normal user, not root, so files the notebook writes into the project folder
# (data, plots, docs) belong to you on Linux. uid 1000 is the first user on most Linux
# machines; docker compose passes HOST_UID to change it, and the VS Code dev container
# remaps it to your own uid automatically.
ARG HOST_UID=1000
RUN useradd --create-home --uid ${HOST_UID} --shell /bin/bash f1 && chown f1:f1 /project
USER f1

# the whole project folder is mounted from your computer (see docker-compose.yml and
# .devcontainer/devcontainer.json), so edits, data, charts and exports survive when the container stops
EXPOSE 8888

CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", \
     "--ServerApp.token=", "--ServerApp.password=", "--ServerApp.root_dir=/project"]
