#!/usr/bin/env bash
# Isaac Sim 6.2 / BX200L ver2. --check는 창 없이 위젯 연결을 확인하고 종료합니다.
set -euo pipefail
case "${1:-}" in
  "") export BX_CHECK=0 ;;
  --check) export BX_CHECK=1 ;;
  *) echo "사용법: $0 [--check]" >&2; exit 2 ;;
esac
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
sim="${ISAAC_SIM_PATH:-$HOME/isaacsim}"
ch3=$(dirname -- "$here")
export BX_USD="$ch3/BX200L-C001_ver2.usd"
export BX_YAML="$here/BX200L_C001_ver2_robot_descriptor.yaml"
export BX_URDF="$here/BX200L_C001_ver2.urdf"
for file in "$sim/python.sh" "$BX_USD" "$BX_YAML" "$BX_URDF"; do
    [[ -r "$file" ]] || { echo "파일을 읽을 수 없습니다: $file" >&2; exit 1; }
done
cd "$sim"
exec ./python.sh - <<'PY'
import os
import gc
import traceback
from pathlib import Path
from isaacsim import SimulationApp

check = os.environ["BX_CHECK"] == "1"
app = SimulationApp({"headless": check, "extra_args": [
    "--enable", "isaacsim.robot_motion.lula_test_widget"
]})
widget = None
status = 0
try:
    import omni.usd
    import omni.timeline
    from isaacsim.robot_motion.lula_test_widget.extension import Extension
    from isaacsim.core.utils.viewports import set_camera_view

    def tick(count):
        for _ in range(count):
            app.update()

    ctx = omni.usd.get_context()
    ctx.open_stage(str(Path(os.environ["BX_USD"]).resolve()))
    tick(10)
    if not ctx.get_stage().GetPrimAtPath("/World/link6"):
        raise RuntimeError("BX200L ver2 USD 로드 실패")
    if not check:
        set_camera_view(eye=[-3.7, 3.1, 2.5], target=[0, .65, 1.1])
    # Kit에서 이미 실행 중인 위젯을 사용해 창을 중복 생성하지 않습니다.
    widget = next(obj for obj in gc.get_objects() if type(obj) is Extension)
    widget._window.visible = True
    tick(3)
    omni.timeline.get_timeline_interface().play()
    tick(15)
    widget._refresh_selection_combobox()
    models = widget._models
    models["ar_selection_model"].get_item_value_model().set_value(
        widget.articulation_list.index("/World"))
    tick(3)
    for key, env in [("robot_description_file", "BX_YAML"), ("robot_urdf_file", "BX_URDF")]:
        models["input_" + key].set_value(str(Path(os.environ[env]).resolve()))
    tick(2)
    widget._robot_description_file = widget._selected_robot_description_file
    widget._robot_urdf_file = widget._selected_robot_urdf_file
    widget._refresh_ee_frame_combobox()
    models["ee_frame"].get_item_value_model().set_value(widget._ee_frame_options.index("link6"))
    widget._enable_lula_dropdowns()
    widget._set_enable_trajectory_panel(False)
    tick(5)
    if widget.articulation is None or widget._get_selected_ee_frame() != "link6" or not models["kinematics_frame"].enabled:
        raise RuntimeError("Lula Test Widget 연결 실패")
    print("[BX200L] /World → link6 | Lula Test Widget 준비 완료", flush=True)
    while not check and app.is_running():
        app.update()
except Exception:
    traceback.print_exc()
    status = 1
finally:
    if widget is not None and app.is_running():
        widget._window.visible = False
        omni.timeline.get_timeline_interface().stop()
        tick(3)
    app.close(exit_code=status)
PY
