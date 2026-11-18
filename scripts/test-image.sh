#!/bin/sh
# Jalankan pengujian di dalam image Docker yang akan dideploy, dengan versi
# pustaka yang sama persis. Pemakaian: sh scripts/test-image.sh [image]
set -eu
IMAGE="${1:-tools-panrb:latest}"
cd "$(dirname "$0")/.."
docker run --rm --user root --entrypoint sh \
    -v "$PWD/tests:/app/tests:ro" \
    -v "$PWD/requirements.lock:/tmp/requirements.lock:ro" \
    -e PYTHONDONTWRITEBYTECODE=1 \
    "$IMAGE" -c '
        pip install --no-cache-dir -q --disable-pip-version-check -c /tmp/requirements.lock pytest &&
        cd /app && python -m pytest -q -p no:cacheprovider tests'
