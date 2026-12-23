"""One catalog for the repository and chapter launchers."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
SIM = Path(os.environ.get("ISAAC_SIM_PATH") or HOME / "isaacsim").expanduser().resolve()
labs = {str(i): {} for i in range(1, 9)}


def add(ch, key, target, script="", guide=""):
    folder = ROOT / f"Ch.{ch}"
    paths = tuple((folder / x).resolve() if x else None for x in (target, script, guide))
    if key in labs[str(ch)]:
        raise ValueError(key)
    labs[str(ch)][key] = paths


add(1, "robot", "Robot.usda")
add(1, "fleet", "Fleet_WASD.usda")
add(1, "ros", "ROS_CONTROL.sh")
add(2, "sensor", "KukaArm1.usda")
for name in ("01_local 02_over_root 02a_over_base 02b_over_override 03_inherits "
             "04_variant 05_reference 06_payload 07_specializes 08_combined "
             "sensor_module source_payload source_reference").split():
    add(2, name, f"LIVERPS_실습_usda파일/{name}.usda")
# This file contains Python despite the .usda suffix.
add(2, "telemetry", "", "LIVERPS_실습_usda파일/telemetryAttribute.usda")
add(3, "cad", "BX200L-C001.usd")
add(3, "v2", "BX200L-C001_ver2.usd")
add(3, "lula", "LULA/RUN_LULA.sh")
add(3, "convert", "", "../Ch.8/scripts/14_cad_convert.py")
add(4, "dofbot", "dofbot.usd")
add(4, "v2", "dofbot_v2/dofbot.usd")
add(4, "ros2", "dofbot_v2/dofbot_ros2.usd")
add(4, "turtlebot3", "turtiebot3.usd")
add(4, "relay", "dofbot_relay.sh")
add(5, "camera", "../Ch.3/BX200L-C001_ver2.usd", "5.5.2.2. Camera Publish Rate.py")
add(5, "publish", "5.5.5.4. Publish Joint Commands.sh")
add(5, "relay", "5.6. Relay ROS2 Topic.sh")
add(6, "quick", "", "6.5.1_Dataset_Creation_compat.py")
add(6, "dataset", "", "6.5.1. Dataset Creation.py")
for key, name in [
    ("prepare", "7.4.1. Prepare uv, Isaac Lab Source"),
    ("install", "7.4.2. Install Python VE, Isaac Lab Package"),
    ("tasks", "7.4.3. Task List Check"), ("verify", "7.4.3. Verify Install - 1, 2"),
    ("smoke", "7.5.2. Smoke Test"), ("train", "7.5.3. Headless"),
    ("play", "7.5.4. Play Result"), ("evaluate", "7.5.5. Evaluate Result"),
    ("dofbot-ready", "7.7.1. Dofbot Ready"), ("dofbot-train", "7.7.2. Dofbot RL"),
    ("dofbot-play", "7.7.3. Dofbot Play"), ("tensorboard", "tensorboard"),
]:
    add(7, key, name + ".sh")

add(8, "cnc", "RUN_CNC.sh")
add(8, "prepare-cae", "cae/PREPARE.sh")
add(8, "cae", "docs/KIT_CAE.md")
add(8, "drop", "impact_lab/DropLab.usda")
add(8, "team", "impact_lab/Team.usda")
add(8, "robot", "shared/assets/two_wheel/Robot.usda")
add(8, "fleet", "../Ch.1/Fleet_WASD.usda")
add(8, "ros", "../Ch.1/ROS_CONTROL.sh")
add(8, "cad", "shared/assets/cad/BX200L-C001.usd")
for name in ("part", "assembly", "review"):
    add(8, name, f"shared/assets/usd_basics/{name}.usda")
for name in labs["2"]:
    if name not in ("sensor", "telemetry"):
        add(8, name, f"shared/assets/legacy_liverps/{name}.usda")
add(8, "telemetry", "", "shared/assets/legacy_liverps/telemetryAttribute.py")

scenes = [""] + ["checkpoints/" + name + ".usda" for name in (
    "01_layout 02_structured 03_physics 04_status 05_layout_variants "
    "06_physics_comparison 07_batch_layout 08_multi_equipment 09_thermal_field "
    "10_fault_units 11_fault_collision").split()]
for i, scene in enumerate(scenes[1:], 1):
    add(8, f"cp{i:02}", scene)
for name, scene in [
    ("00_start_here", 1), ("01_inspect_stage", 2), ("02_apply_physics", 2),
    ("03_change_properties", 3), ("04_automate_simulation", 3), ("05_replay_status", 3),
    ("06_stop_tasks", 3), ("07_layout_variant", 5), ("08_check_readiness", 3),
    ("09_batch_layout", 7), ("10_multi_equipment", 8), ("11_thermal_field", 9),
    ("13_save_result", 4), ("14_cad_convert", 0), ("15_drop_setup", "impact_lab/DropLab.usda"),
    ("16_drop_measure", "impact_lab/DropLab.usda"), ("17_fleet_snapshot", "../Ch.1/Fleet_WASD.usda"),
    ("18_inspect_lab", "impact_lab/DropLab.usda"),
]:
    add(8, name[:2], scenes[scene] if isinstance(scene, int) else scene, f"scripts/{name}.py")
for day, parts in enumerate([
    ["orientation", "ui", "openusd", "usd_features", "cad", "robot"],
    ["simready", "hierarchy", "physics_concepts", "physics_setup", "python",
     "automation", "digital_twin", "nucleus"]
], 1):
    keys = (["cp01", "cp01", "part", "assembly", "cad", "robot"] if day == 1 else
            ["cp02", "cp02", "cp03", "cp02", "cp03", "cp03", "cp03", "team"])
    for i, (part, key) in enumerate(zip(parts, keys), 1):
        add(8, f"d{day}p{i}", labs["8"][key][0], guide=f"day{day}/part{i}_{part}/GUIDE.md")
add(8, "collab", scenes[2], guide="day1/part6_collaboration/GUIDE.md")


def validate(paths):
    for file in filter(None, paths):
        if not file.is_file():
            raise FileNotFoundError(file)
        if file.suffix == ".sh":
            subprocess.run(["bash", "-n", file], check=True)
    if paths[1]:
        compile(paths[1].read_bytes(), str(paths[1]), "exec")


def main():
    parser = argparse.ArgumentParser(prog="RUN.sh", description="RUN.sh [장 번호] [실습 ID] [옵션]")
    parser.add_argument("chapter", choices=labs, nargs="?")
    parser.add_argument("key", nargs="?")
    parser.add_argument("--list", action="store_true", help="실습 ID와 대상 파일 표시")
    parser.add_argument("--check", action="store_true", help="경로·문법 검사만 수행")
    parser.add_argument("--headless", action="store_true", help="창 없이 실행 가능한 실습")
    parser.add_argument("--stage", type=Path, help="직접 준비한 USD 장면")
    parser.add_argument("--data", type=Path, help="Kit-CAE 샘플 경로")
    a = parser.parse_args()
    ch, key = a.chapter, a.key
    entries = [(c, k, p) for c, group in labs.items() if not ch or ch == c
               for k, p in group.items() if not key or k == key]
    if not entries:
        parser.error("없는 실습 ID입니다. --list로 확인하세요.")
    if a.list or (not key and not a.check):
        print("실행 예시  ./RUN.sh 8 07    |    ./Ch.8/RUN.sh 07")
        print("사용 안내 ", ROOT / "RUN.md")
        for c, k, paths in entries:
            print(f"{c} {k:20}", " → ".join(str(p.relative_to(ROOT)) for p in paths if p))
        return
    if a.stage and not (ch == "5" and key == "camera" or ch == "8" and key and key.isdigit() and key != "14"):
        parser.error("--stage는 camera 또는 Ch.8 번호 실습(14 제외)에 사용하세요.")
    if a.data and key != "prepare-cae":
        parser.error("--data는 prepare-cae 전용입니다.")
    if a.check:
        for file in (Path(__file__), ROOT / "launch/isaac.py"):
            compile(file.read_bytes(), str(file), "exec")
        for file in [ROOT / "RUN.sh", *(ROOT / ("Ch." + c) / "RUN.sh" for c in labs)]:
            subprocess.run(["bash", "-n", file], check=True)
    for _, _, paths in entries:
        validate(paths)
    if a.stage and not a.stage.is_file():
        parser.error(f"장면 없음 {a.stage}")
    if a.check:
        print(f"경로·문법 PASS ({len(entries)}개)")
        return
    target, script, guide = entries[0][2]
    if guide:
        print(guide.read_text(), flush=True)
    if target and target.suffix == ".sh":
        args = []
        if a.headless:
            if key not in ("cnc", "lula"):
                parser.error("이 셸 실습은 --headless를 지원하지 않습니다.")
            args.append("--check")
        if a.data:
            args.append(str(a.data.expanduser().resolve()))
        if ch in ("4", "5") and "ROS_DISTRO" not in os.environ:
            setup = Path("/opt/ros/jazzy/setup.bash")
            if setup.is_file():
                os.execvp("bash", ["bash", "-c", 'source "$1" && exec bash "$2"', "_", setup, target])
        os.chdir(HOME if ch == "7" else target.parent)
        os.execvp("bash", ["bash", target, *args])
    if key == "cae":
        if a.headless:
            parser.error("Kit-CAE는 GUI 실습입니다.")
        print(target.read_text(), flush=True)
        exe = Path(os.environ.get("KIT_CAE_SH", HOME / "kit-cae/_build/linux-x86_64/release/omni.cae.kit.sh"))
        os.execlp("bash", "bash", exe)
    if a.headless and key in ("06", "13", "14", "17", "convert"):
        parser.error("이 실습은 GUI에서 실행하세요.")
    stage = a.stage.resolve() if a.stage else target
    os.environ.update(LAB_KEY=key, LAB_STAGE=str(stage or ""), LAB_SCRIPT=str(script or ""),
                      LAB_DEMO=str(not a.stage), LAB_HEADLESS=str(a.headless))
    print(f"Isaac Sim {SIM} / Ch.{ch} {key}", flush=True)
    if not os.access(SIM / "python.sh", os.X_OK):
        parser.error(f"{SIM}/python.sh 실행 불가. ISAAC_SIM_PATH를 확인하세요.")
    os.chdir(SIM)
    os.execv("./python.sh", ["./python.sh", ROOT / "launch/isaac.py"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
