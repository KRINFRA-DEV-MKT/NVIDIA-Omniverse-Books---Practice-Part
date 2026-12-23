#!/usr/bin/env bash
# Kit-CAE 샘플은 각 PC에 따로 준비합니다.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
sim="${ISAAC_SIM_PATH:-$HOME/isaacsim}"
data="${1:-$HOME/Downloads/kit_cae_user_guide_data}"
[[ -x "$sim/python.sh" ]] || { echo "Isaac Sim python.sh 경로를 확인하세요: $sim" >&2; exit 1; }
[[ -f "$data/examples/01_time-varying-structural/bumper_beam.case" ]] || { echo "샘플 폴더를 확인하세요: $data" >&2; exit 1; }
exec "$sim/python.sh" "$here/prepare.py" "$(realpath "$data")"
