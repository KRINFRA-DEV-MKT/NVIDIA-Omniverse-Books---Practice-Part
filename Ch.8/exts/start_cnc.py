"""Run through ../RUN_CNC.sh."""
import sys
import traceback
from pathlib import Path
from isaacsim import SimulationApp

EXTS = Path(__file__).resolve().parent
check = sys.argv.pop() == "--check"
app = SimulationApp({"headless": check, "extra_args": ["--ext-folder", str(EXTS), "--enable", "krinfra.cnc"]})
status = 0
try:
    import omni.usd
    from krinfra.cnc import extension

    ctx = omni.usd.get_context()
    ctx.open_stage(str(EXTS/"krinfra.cnc"/"CNC_Cell.usda"))
    for _ in range(12):
        app.update()
    ui = extension.instance
    if not ui or not ctx.get_stage().GetPrimAtPath("/World/CNC/Head/X/Z"):
        raise RuntimeError("CNC Lab initialization failed")
    from omni.kit.viewport.utility import get_active_viewport
    viewport = get_active_viewport()
    if viewport:
        viewport.camera_path = "/World/CellView"
    print("CNC READY", flush=True)
    if check:
        ui.scenario.model.get_item_value_model().set_value(1)
        ui.start()
        for i in range(1200):
            app.update()
            if not ui.process:
                raise RuntimeError(ui.message.text)
            if ui.process.t >= 2.5:
                break
        if ui.process.state != "RUN":
            raise RuntimeError(ui.status.text)
        ui.hold()
        assert ui.process.state == "HOLD"
        ui.hold()
        for seconds, state in [(8,"WARNING"),(11,"ALARM"),(19,"ALARM")]:
            ui.process.update(seconds-ui.process.t)
            ui.draw()
            print("CNC CHECK", ui.status.text, ui.process.pos, flush=True)
            assert ui.process.state == state
            if seconds == 11:
                frozen = ui.process.pos
                ui.ack()
                assert ui.process.alarm
        assert ui.process.pos == frozen
        ui.ack()
        ui.process.update(60)
        ui.draw()
        assert ui.process.state == "DONE"
        assert ctx.get_stage().GetPrimAtPath("/World/CNC/Toolpath/Line_2")
        ui.export()
        ui.reset()
        app.update()
        assert not ctx.get_stage().GetPrimAtPath("/World/CNC/Toolpath")
        print("CNC PASS", flush=True)
    else:
        while app.is_running():
            app.update()
except Exception:
    traceback.print_exc()
    status = 1
finally:
    app.close(exit_code=status)
