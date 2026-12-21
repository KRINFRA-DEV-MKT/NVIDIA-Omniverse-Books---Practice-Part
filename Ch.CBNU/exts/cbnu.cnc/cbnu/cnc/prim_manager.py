"""Signal bindings scoped to one USD stage and a removable session sublayer."""
from pxr import Gf, Sdf, Usd, UsdGeom

ROOT = "/World/CNC"
LIGHTS = {"IDLE": "Amber", "HOLD": "Amber", "RUN": "Green",
          "DONE": "Green", "WARNING": "Amber", "ALARM": "Red"}
RGB = {"Green": (.03, 1., .25), "Amber": (1., .52, .01), "Red": (1., .018, .008)}


class PrimManager:
    def __init__(self, stage):
        self.stage = stage
        self.cell = stage.GetPrimAtPath(ROOT)
        if not self.cell or self.cell.GetAttribute("lab:cell").Get() != "CNC03":
            raise ValueError("Open CNC_Cell.usda first")
        self.bindings = {}
        for signal, path in [("X","Head/X"), ("Y","Head"), ("Z","Head/X/Z"),
                             ("left","Door"), ("right","RightDoor")]:
            self.bind_signal_to_prim(signal, path, "xformOp:translate")
        self.bind_signal_to_prim("rpm", "Head/X/Z/Spindle", "xformOp:rotateZ")
        for axis in "XYZ":
            self.bind_signal_to_prim("bar"+axis, "Panel/Bar"+axis, "xformOp:scale")
        for name in RGB:
            self.bind_signal_to_prim(name, "Beacon/"+name, "primvars:displayColor")
        self.bind_signal_to_prim("panel", "Panel/Indicator", "primvars:displayColor")
        self.layer = Sdf.Layer.CreateAnonymous("cnc_replay.usda")
        stage.GetSessionLayer().subLayerPaths.insert(0, self.layer.identifier)
        self.last = {}

    def bind_signal_to_prim(self, signal, path, name):
        prim = self.stage.GetPrimAtPath(ROOT+"/"+path)
        if not prim or not prim.HasAttribute(name):
            raise RuntimeError(f"Missing {path}.{name}")
        self.bindings[signal] = prim.GetAttribute(name)

    def _set_attr_if_changed(self, key, attr, value):
        if self.last.get(key) != value:
            attr.Set(value)
            self.last[key] = value

    def reset(self):
        self.layer.Clear()
        self.last.clear()

    def close(self):
        session = self.stage.GetSessionLayer()
        if self.layer.identifier in session.subLayerPaths:
            session.subLayerPaths.remove(self.layer.identifier)

    def draw(self, process):
        x, y, z = process.pos
        _, run, closed, temp, vib = process.signal
        light = LIGHTS[process.state]
        gap = .57 if closed else 1.14
        line = process.moves[process.step].line if process.step < len(process.moves) else 0
        attrs = dict(state=process.state, alarm=process.alarm, run=bool(run),
                     doorClosed=bool(closed), temperature=temp, vibration=vib,
                     rpm=process.rpm, feed=process.feed, line=line)
        values = {"X":(x/1000,0,0), "Y":(0,y/1000,1.025), "Z":(0,0,z/1000),
                  "left":(-gap,0,0), "right":(gap,0,0), "rpm":process.angle,
                  "panel":[RGB[light]]}
        for axis,level in zip("XYZ", ((x+260)/520,(y+145)/290,z/140)):
            values["bar"+axis] = (.025+.218*level,.012,.021)
        for name, color in RGB.items():
            values[name] = [color if name == light else (.045,.055,.068)]
        with Usd.EditContext(self.stage, self.layer):
            for key, value in values.items():
                self._set_attr_if_changed(key, self.bindings[key], value)
            for key,value in attrs.items():
                self._set_attr_if_changed("lab:"+key, self.cell.GetAttribute("lab:"+key), value)
            # Sample the active segment from its NC geometry, including any skipped display frames.
            progress = process.step, process.elapsed
            if self.last.get("trace") == progress:
                return
            self.last["trace"] = progress
            for i, seg in enumerate(process.moves[:process.step+1]):
                if seg.start[2] != 0 or seg.end[2] != 0 or i in self.last:
                    continue
                fraction = 1 if i < process.step else process.elapsed / seg.duration
                if fraction <= 0:
                    continue
                count = 72 if seg.arc else 1
                points = []
                for j in range(count+1):
                    a,b,_ = seg.point(fraction*j/count)
                    points.append(Gf.Vec3f(a/1000,b/1000,1.028))
                # Lay a 12 mm wide display ribbon on top of the stock.
                strip = []
                for j, point in enumerate(points):
                    direction = points[min(count,j+1)] - points[max(0,j-1)]
                    normal = Gf.Vec3f(-direction[1], direction[0], 0).GetNormalized() * .006
                    strip.extend((point-normal,point+normal))
                mesh = UsdGeom.Mesh.Define(self.stage, ROOT+f"/Toolpath/Line_{i}")
                mesh.CreateSubdivisionSchemeAttr("none")
                mesh.CreateDoubleSidedAttr(True)
                mesh.CreateFaceVertexCountsAttr([4]*count)
                mesh.CreateFaceVertexIndicesAttr([2*j+k for j in range(count) for k in (0,2,3,1)])
                mesh.CreatePointsAttr().Set(strip)
                mesh.CreateDisplayColorAttr([(.97,.105,.005)])
                if fraction == 1:
                    self.last[i] = True
