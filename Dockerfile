FROM python:3.12-slim

# don't write .pyc files, and print logs straight away
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    F1_DATA_DIR=/project/data

WORKDIR /project

COPY requirements.txt .
RUN pip install -r requirements.txt

# the notebooks and data folders are mounted from your computer by docker-compose,
# so edits and downloaded data survive when the container is stopped
EXPOSE 8888

CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", \
     "--ServerApp.token=", "--ServerApp.password=", "--ServerApp.root_dir=/project/notebooks"]
