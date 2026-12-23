"""Run Script Editor examples inside a single Isaac Sim event loop."""
import asyncio
import os
from pathlib import Path
import traceback

from isaacsim import SimulationApp

key = os.environ["LAB_KEY"]
scene = os.environ["LAB_STAGE"]
script = os.environ["LAB_SCRIPT"]
headless = os.environ["LAB_HEADLESS"] == "True"
scripts = Path(__file__).resolve().parents[1] / "Ch.8/scripts"
extra = []
if key in ("ros2", "turtlebot3") or scene.endswith("/Robot.usda"):
    extra = ["--enable", "isaacsim.ros2.bridge"]
app = SimulationApp({"headless": headless, "extra_args": extra})


def prepare(ctx):
    from pxr import UsdGeom

    if key == "camera" and os.environ["LAB_DEMO"] == "True":
        ctx.new_stage()
        stage = ctx.get_stage()
        stage.DefinePrim("/World/BX200L", "Xform").GetReferences().AddReference(scene, "/World")
        if not stage.GetPrimAtPath("/World/BX200L/link6"):
            raise RuntimeError("BX200L link6 없음")
        UsdGeom.Camera.Define(stage, "/World/BX200L/link6/camera_mount/camera_rgb")
        print("연습용 Camera를 메모리에 추가했습니다.")
    elif scene:
        if not ctx.open_stage(scene):
            raise RuntimeError(f"장면 열기 실패 {scene}")
    else:
        ctx.new_stage()
        if key == "telemetry":
            UsdGeom.Cylinder.Define(ctx.get_stage(), "/World/Equipment/Pump")
    for _ in range(12):
        app.update()
    if not ctx.get_stage():
        raise RuntimeError("USD Stage 없음")


async def execute(path):
    # The examples schedule work on Kit's event loop. Wait for their own
    # coroutines only, leaving Kit's background services running.
    filename = str(path)
    ns = {"__name__": "__main__", "__file__": filename}
    before = asyncio.all_tasks()
    exec(compile(Path(path).read_bytes(), filename, "exec"), ns)
    tasks = [t for t in asyncio.all_tasks() - before
             if getattr(getattr(t.get_coro(), "cr_code", None), "co_filename", "") == filename]
    if tasks:
        await asyncio.gather(*tasks)
    print("실행 완료", filename, flush=True)


def controls():
    import omni.ui as ui

    panel = ui.Window("Practice", width=350, height=210)
    with panel.frame:
        with ui.VStack(spacing=4):
            message = ui.Label("Ready", height=24)

            def button(label, name):
                def start():
                    async def action():
                        message.text = name
                        try:
                            await execute(scripts / name)
                            message.text = "Done " + name
                        except Exception:
                            traceback.print_exc()
                            message.text = "Error - see terminal"
                    asyncio.ensure_future(action())
                ui.Button(label, clicked_fn=start, height=28)

            if key in ("17", "fleet"):
                button("17  Snapshot after Play / Drive / Pause", "17_fleet_snapshot.py")
            if key in ("drop", "15", "16", "18"):
                button("15  Configure (Stop first)", "15_drop_setup.py")
                button("16  Measure", "16_drop_measure.py")
            if key == "06":
                button("04  Start simulation", "04_automate_simulation.py")
            button("06  Stop tasks", "06_stop_tasks.py")
            button("13  Save team01_result.usda", "13_save_result.py")
    return panel


status = 0
try:
    import omni.usd

    prepare(omni.usd.get_context())
    panel = None
    if not headless and (key.isdigit() or key in ("drop", "fleet") or "/Ch.8/checkpoints/" in scene):
        panel = controls()
    if script and key not in ("06", "13", "17"):
        task = asyncio.ensure_future(execute(script))
        while not task.done() and app.is_running():
            app.update()
        if not task.done():
            raise RuntimeError("실습 완료 전에 앱이 종료됐습니다.")
        if task.cancelled() and not headless:
            print("실습을 중단했습니다.", flush=True)
        else:
            task.result()
    print("장면 준비 완료", scene, flush=True)
    while not headless and app.is_running():
        app.update()
except Exception:
    traceback.print_exc()
    status = 1
finally:
    app.close(exit_code=status)
