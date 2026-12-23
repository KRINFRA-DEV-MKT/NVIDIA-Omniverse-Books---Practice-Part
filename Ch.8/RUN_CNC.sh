#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
sim="${ISAAC_SIM_PATH:-$HOME/isaacsim}"
case "${1:-}" in
  "") ;;
  --check) ;;
  *) echo "사용법: $0 [--check]" >&2; exit 2 ;;
esac
[[ -x "$sim/python.sh" ]] || { echo "Isaac Sim 경로를 확인하세요: $sim" >&2; exit 1; }
cd "$sim"
exec ./python.sh "$root/exts/start_cnc.py" "${1:-gui}"
