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

SSH="ssh -o ConnectTimeout=15 -o ServerAliveInterval=20 -o ServerAliveCountMax=3"
LOG="$DIR/deploy.log"

echo "== Mengirim $BRANCH ($(git log --oneline -1)) ke $HOST:$DIR"
git push "ssh://$HOST$DIR" "$BRANCH"

# Proses di server berjalan terlepas dari sesi SSH ini, jadi koneksi yang putus
# tidak menghentikan build di tengah jalan. Hasilnya ditulis ke deploy.log.
$SSH "$HOST" "cd '$DIR' && if [ -f deploy.running ]; then echo 'Deploy lain sedang berjalan' >&2; exit 1; fi; \
    touch deploy.running; nohup sh -c 'sh scripts/server-deploy.sh; echo \"== exit \$?\"; rm -f deploy.running' > '$LOG' 2>&1 < /dev/null &"

echo "== Memantau $LOG (koneksi yang putus akan dicoba lagi)"
shown=0
while :; do
    if out="$($SSH "$HOST" "cat '$LOG'" 2>/dev/null)"; then
        printf '%s\n' "$out" | tail -n "+$((shown + 1))"
        shown="$(printf '%s\n' "$out" | wc -l | tr -d ' ')"
        code="$(printf '%s\n' "$out" | sed -n 's/^== exit //p' | tail -n 1)"
        if [ -n "$code" ]; then
            exit "$code"
        fi
    else
        echo "(server tidak terjangkau, mencoba lagi)" >&2
    fi
    sleep 15
done
