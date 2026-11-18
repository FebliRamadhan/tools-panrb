#!/bin/sh
# Dijalankan di server, di map aplikasi, oleh deploy.sh.
# Membangun image, mengujinya, lalu mengganti kontainer hanya kalau pengujian lulus.
set -eu
cd "$(dirname "$0")/.."

echo "== Membangun image"
docker compose build

echo "== Menguji image baru"
if ! sh scripts/test-image.sh tools-panrb:latest; then
    echo "Pengujian GAGAL. Kontainer lama tetap berjalan; jangan jalankan 'docker compose up' sampai diperbaiki." >&2
    exit 1
fi

echo "== Mengganti kontainer"
docker compose up -d

echo "== Menunggu kontainer sehat (maksimal 3 menit)"
i=0
while [ $i -lt 36 ]; do
    status="$(docker inspect --format '{{.State.Health.Status}}' "$(docker compose ps -q app)")"
    [ "$status" = "healthy" ] && break
    i=$((i + 1)); sleep 5
done
if [ "$status" != "healthy" ]; then
    echo "Kontainer belum sehat setelah 3 menit (status: $status). Periksa: docker compose logs app" >&2
    exit 1
fi

echo "== Membersihkan cache build lebih dari 7 hari"
docker builder prune -f --filter until=168h >/dev/null
docker image prune -f >/dev/null

echo "== Selesai: $(git log --oneline -1)"
