from pathlib import Path
import csv
from datetime import datetime

import omni.ext
import omni.kit.app
import omni.timeline
import omni.ui as ui
import omni.usd
from omni.kit.menu.utils import MenuItemDescription, add_menu_items, remove_menu_items

from .prim_manager import PrimManager
from .process import ProcessExecutor

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
instance = None


class Extension(omni.ext.IExt):
    def on_startup(self, ext_id):
        global instance
        self.timeline = omni.timeline.get_timeline_interface()
        self.ctx = omni.usd.get_context()
        self.manager = self.process = None
        self.rows = []
        self.window = ui.Window("KRINFRA CNC Lab", width=385, height=410, visible=True)
        with self.window.frame:
            with ui.VStack(spacing=6, height=0):
                ui.Label("  CNC 03    /    VIRTUAL MILL", style={"font_size":19}, height=28)
                ui.Label("  Open CNC_Cell.usda   |   Simulated signals only", height=19)
                with ui.HStack(height=29):
                    self.program = ui.ComboBox(0, "Contour.nc", "Circle.nc")
                    self.scenario = ui.ComboBox(0, "Normal.csv", "Fault.csv")
                with ui.HStack(height=32):
                    ui.Button("Start / Reload", clicked_fn=self.start)
                    ui.Button("Hold / Resume", clicked_fn=self.hold)
                with ui.HStack(height=29):
                    ui.Button("Trip", clicked_fn=self.trip)
                    ui.Button("Acknowledge", clicked_fn=self.ack)
                    ui.Button("Reset", clicked_fn=self.reset)
                self.status = ui.Label("  READY", height=31, style={"font_size":20})
                self.readout = ui.Label("", height=118)
                ui.Button("Export CSV", height=27, clicked_fn=self.export)
                self.message = ui.Label("  Select program and press Start.", word_wrap=True, height=43)
        self.menu = [MenuItemDescription(name="KRINFRA CNC Lab", onclick_fn=self.show)]
        add_menu_items(self.menu, "Tools")
        self.subscription = omni.kit.app.get_app().get_update_event_stream().create_subscription_to_pop(
            self.update, name="KRINFRA CNC playback")
        instance = self

    def show(self):
        self.window.visible = True

    def release(self):
        if self.manager:
            self.manager.close()
        self.manager = self.process = None

    def start(self):
        try:
            program = ("Contour.nc","Circle.nc")[self.program.model.get_item_value_model().as_int]
            scenario = ("Normal.csv","Fault.csv")[self.scenario.model.get_item_value_model().as_int]
            proc = ProcessExecutor((DATA/program).read_text(encoding="utf-8-sig"), DATA/scenario)
            self.release()
            self.manager = PrimManager(self.ctx.get_stage())
            self.process = proc
            self.rows = []
            self.message.text = f"  {program}   /   {scenario}"
            self.timeline.set_current_time(0.)
            self.last_time = None
            self.draw()
            self.timeline.play()
        except Exception as exc:
            self.release()
            self.status.text = "  LOAD ERROR"
            self.message.text = str(exc)

    def reset(self):
        if self.manager and self.manager.stage == self.ctx.get_stage():
            self.timeline.stop()
        self.release()
        self.status.text, self.readout.text = "  READY", ""
        self.message.text = "  Last recording available until next Start."

    def hold(self):
        if self.process:
            self.process.hold = not self.process.hold
            self.process.update(0)
            self.draw()

    def trip(self):
        if self.process and self.process.state != "DONE":
            self.process.alarm = "MANUAL"
            self.process.update(0)
            self.draw()

    def ack(self):
        if self.process:
            self.process.acknowledge()
            self.draw()

    def draw(self):
        p = self.process
        self.manager.draw(p)
        _, run, closed, temp, vib = p.signal
        line = p.moves[p.step].line if p.step < len(p.moves) else 0
        self.status.text = f"  {p.state}   {p.alarm}    {p.t:5.1f} s"
        self.readout.text = (f"  NC line   {line}     |    Step {p.step}/{len(p.moves)}\n"
            f"  XYZ  mm     {p.pos[0]:.1f}     {p.pos[1]:.1f}     {p.pos[2]:.1f}\n"
            f"  Spindle    {p.rpm:.0f} rpm   /   Feed   {p.feed:.0f} mm/min\n"
            f"  Temp   {temp:.1f} °C    /    Vibration   {vib:.1f} mm/s\n"
            f"  Run   {int(run)}     Door closed   {int(closed)}     Count   {int(p.state=='DONE')}")
        if p.alarm:
            self.message.text = "  Signal still above limit." if p.fault else "  Cleared. Press Acknowledge."
        elif p.state == "DONE":
            self.message.text = "  Cycle complete. Export CSV or Reset."
        elif self.message.text.startswith(("  Signal", "  Cleared")):
            self.message.text = "  Alarm acknowledged."
        if not self.rows or p.t-self.rows[-1][0]>=.099 or p.state!=self.rows[-1][1]:
            self.rows.append((p.t,p.state,p.alarm,line,*p.pos,p.rpm,p.feed,temp,vib,int(run),int(closed)))

    def update(self, event):
        if self.process is None:
            return
        try:
            if self.manager.stage != self.ctx.get_stage() or self.timeline.is_stopped():
                self.release()
                self.status.text, self.readout.text = "  READY", ""
                return
            if not self.timeline.is_playing() or self.process.state == "DONE":
                return
            now = self.timeline.get_current_time()
            dt = 0 if self.last_time is None else now-self.last_time
            self.last_time = now
            if dt < 0:
                self.reset()
                return
            self.process.update(dt)
            self.draw()
        except Exception as exc:
            self.release()
            self.status.text = "  REPLAY ERROR"
            self.message.text = str(exc)

    def export(self):
        if not self.rows:
            self.message.text = "  Start a cycle first."
            return
        dest = ROOT.parents[1]/"outputs"/datetime.now().strftime("cnc_%Y%m%d_%H%M%S_%f.csv")
        try:
            dest.parent.mkdir(exist_ok=True)
            with dest.open("x", newline="") as f:
                writer = csv.writer(f)
                writer.writerow("time_s,state,alarm,line,x_mm,y_mm,z_mm,rpm,feed_mm_min,temp_c,vib_mm_s,run,door_closed".split(","))
                writer.writerows(self.rows)
            self.message.text = "  Saved to outputs/"+dest.name
            print(dest)
        except OSError as exc:
            self.message.text = str(exc)

    def on_shutdown(self):
        global instance
        self.subscription = None
        self.release()
        remove_menu_items(self.menu, "Tools")
        self.window.destroy()
        self.window = None
        instance = None
