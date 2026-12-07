#!/usr/bin/env bash
# usage: run.sh <cases.csv> <out.csv>   (paths must lie inside the repo)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
impl="$(basename "$here")"
[ $# -eq 2 ] || { echo "usage: $0 <cases.csv> <out.csv>" >&2; exit 2; }
in="$(realpath -m "$1")"; out="$(realpath -m "$2")"
case "$in" in "$repo"/*) ;; *) echo "input must be inside $repo" >&2; exit 2;; esac
case "$out" in "$repo"/*) ;; *) echo "output must be inside $repo" >&2; exit 2;; esac
mkdir -p "$(dirname "$out")"
# build the shared image if it is missing (idempotent)
docker image inspect growth-audit-r:latest >/dev/null 2>&1 || \
  docker build -t growth-audit-r:latest "$repo/adapters/r-common"
docker run --rm --user "$(id -u):$(id -g)" -v "$repo":/work growth-audit-r:latest \
  Rscript "/work/adapters/$impl/run.R" "/work/${in#"$repo"/}" "/work/${out#"$repo"/}"
