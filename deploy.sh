#!/bin/sh
# Deploy Tools PANRB ke server produksi dari laptop.
#
# Server tidak mengambil kode dari GitHub; kode dikirim langsung lewat SSH ke
# repositori di server (receive.denyCurrentBranch=updateInstead), lalu server
# membangun, menguji, dan mengganti kontainer (scripts/server-deploy.sh).
#
# Pemakaian: sh deploy.sh
# Bisa diubah lewat variabel: DEPLOY_HOST, DEPLOY_PATH, DEPLOY_BRANCH.
set -eu
HOST="${DEPLOY_HOST:-root@192.168.66.142}"
DIR="${DEPLOY_PATH:-/root/apps/toolpanrb}"
BRANCH="${DEPLOY_BRANCH:-main}"

cd "$(dirname "$0")"
current="$(git rev-parse --abbrev-ref HEAD)"
if [ "$current" != "$BRANCH" ]; then
    echo "Sedang di branch '$current'. Deploy hanya dari '$BRANCH'." >&2
    exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "Ada perubahan yang belum di-commit. Commit atau simpan dulu." >&2
    exit 1
fi

echo "== Mengirim $BRANCH ($(git log --oneline -1)) ke $HOST:$DIR"
git push "ssh://$HOST$DIR" "$BRANCH"
ssh "$HOST" "cd '$DIR' && sh scripts/server-deploy.sh"
