"""Deterministic, offline process replay. Signal time continues during a latched alarm."""
import csv
import math
from .nc_parser import HOME, build_execution_queue


class ProcessExecutor:
    def __init__(self, program, signals):
        self.moves = build_execution_queue(program)
        self.samples = []
        with signals.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                t, run, closed, temp, vib = (float(row[k]) for k in
                    ("time_s", "run", "door_closed", "temperature_c", "vibration_mm_s"))
                if (not all(map(math.isfinite,(t,temp,vib))) or vib < 0 or
                    run not in (0,1) or closed not in (0,1) or
                    (t <= self.samples[-1][0] if self.samples else t != 0)):
                    raise ValueError(f"Invalid signal: {row}")
                self.samples.append((t,run,closed,temp,vib))
        if not self.samples:
            raise ValueError("Empty signal file")
        self.t = self.elapsed = self.angle = self.feed = self.rpm = 0.
        self.step = self.index = 0
        self.pos = HOME
        self.alarm = ""
        self.hold = False
        self.state = "IDLE"
        self.update(0)

    @property
    def signal(self):
        return self.samples[self.index]

    @property
    def fault(self):
        _,run,closed,temp,vib = self.signal
        if run and not closed:
            return "DOOR"
        if temp >= 80:
            return "TEMP"
        if vib >= 7:
            return "VIB"
        return ""

    def acknowledge(self):
        if not self.fault:
            self.alarm = ""
        self.update(0)

    def _advance(self, dt):
        _,run,closed,temp,vib = self.signal
        self.alarm = self.alarm or self.fault
        self.rpm = self.feed = 0.
        if self.alarm:
            self.state = "ALARM"
        elif self.step == len(self.moves):
            self.state = "DONE"
        elif self.hold or not run or not closed:
            self.state = "HOLD" if self.step or self.elapsed else "IDLE"
        else:
            self.state = "WARNING" if temp >= 60 or vib >= 4 else "RUN"
            scale = .5 if self.state == "WARNING" else 1.
            while self.step < len(self.moves):
                move = self.moves[self.step]
                self.rpm, self.feed = move.rpm, move.feed*scale
                used = min(dt, (move.duration-self.elapsed)/scale)
                self.angle = (self.angle - self.rpm*6*used) % 360
                self.elapsed += used*scale
                self.pos = move.point(min(1.,self.elapsed/move.duration))
                if self.elapsed < move.duration-1e-9:
                    break
                self.elapsed = 0.
                self.step += 1
                dt -= used
            if self.step == len(self.moves):
                self.state = "DONE"
                self.rpm = self.feed = 0.

    def update(self, dt):
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("Invalid step")
        target = self.t + dt
        while self.index+1 < len(self.samples) and self.samples[self.index+1][0] <= target:
            t = self.samples[self.index+1][0]
            self._advance(t-self.t)
            self.index += 1
            self.t = t
        self._advance(target-self.t)
        self.t = target
