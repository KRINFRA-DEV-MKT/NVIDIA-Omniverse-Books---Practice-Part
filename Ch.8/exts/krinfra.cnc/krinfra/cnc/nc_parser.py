"""NC block parser adapted for the virtual XYZ mill. No machine I/O."""
import math
import re
from dataclasses import dataclass

WORD = re.compile(r"([GMXYZIJFS])([+-]?(?:\d+(?:\.\d*)?|\.\d+))")
HOME = (0., 0., 110.)


def parse_gcode_block(block):
    text = re.sub(r"\([^()]*\)", "", block.split(";")[0]).upper()
    text = "".join(text.split())
    words = {}
    while text:
        match = WORD.match(text)
        if not match:
            raise ValueError(f"Unsupported word: {text}")
        key, value = match.groups()
        text = text[match.end():]
        if key in "GM":
            if not value.isdigit():
                raise ValueError("Expected integer code")
            code = int(value)
            if key == "G":
                key = {21: "units", 90: "mode", 91: "mode"}.get(code, "move")
                if code not in (0, 1, 2, 3, 21, 90, 91):
                    raise ValueError(f"Unsupported G{code}")
            elif code not in (3, 4, 5, 30):
                raise ValueError(f"Unsupported M{code}")
            value = code
        else:
            value = float(value)
            if not math.isfinite(value) or abs(value) > 100000:
                raise ValueError("Invalid numeric value")
        if key in words:
            raise ValueError(f"Duplicate word: {key}")
        words[key] = value
    return words


@dataclass(frozen=True)
class Segment:
    line: int
    start: tuple
    end: tuple
    feed: float
    rpm: float
    duration: float
    arc: tuple = ()

    def point(self, fraction):
        if not self.arc or fraction in (0, 1):
            return tuple(a+(b-a)*fraction for a,b in zip(self.start, self.end))
        x,y,r,a,sweep = self.arc
        return (x+r*math.cos(a+sweep*fraction), y+r*math.sin(a+sweep*fraction), self.start[2])


def build_execution_queue(text):
    """Modal settings → feed/spindle → motion. All coordinates are in mm."""
    segments = []
    pos, mode, move, feed, speed, spin = HOME, 90, None, 0, 0, 0
    ended = False
    for line, raw in enumerate(text.splitlines(), 1):
        try:
            w = parse_gcode_block(raw)
            if not w:
                continue
            if ended:
                raise ValueError("Unexpected block after M30")
            mode, move = w.get("mode", mode), w.get("move", move)
            feed, speed = w.get("F", feed), w.get("S", speed)
            if ("F" in w and not 1 <= feed <= 12000) or not 0 <= speed <= 12000:
                raise ValueError("F must be 1–12000 and S 0–12000")
            m = w.get("M")
            if m == 30:
                if len(w) != 1:
                    raise ValueError("Use M30 on its own line")
                ended = True
                continue
            if m is not None:
                spin = {3: 1, 4: -1, 5: 0}[m]
            if spin and not speed:
                raise ValueError("Specify spindle speed before M03/M04")
            if not set(w).intersection("XYZIJ"):
                continue
            if move is None:
                raise ValueError("Missing motion mode")
            end = tuple(w[k] + (pos[j] if mode == 91 else 0) if k in w else pos[j]
                        for j,k in enumerate("XYZ"))
            rate = 12000 if move == 0 else feed
            if not rate:
                raise ValueError("Missing F")
            arc = ()
            length = math.dist(pos, end)
            if move in (2, 3):
                cx, cy = pos[0]+w.get("I",0), pos[1]+w.get("J",0)
                r = math.hypot(pos[0]-cx, pos[1]-cy)
                if not r or abs(r-math.hypot(end[0]-cx, end[1]-cy)) > .001 or end[2] != pos[2]:
                    raise ValueError("Check XY arc center I/J, radius and Z")
                a = math.atan2(pos[1]-cy, pos[0]-cx)
                b = math.atan2(end[1]-cy, end[0]-cx)
                direction = 1 if move == 3 else -1
                sweep = direction * (((b-a)*direction) % math.tau or math.tau)
                arc = (cx,cy,r,a,sweep)
                length = abs(sweep)*r
            elif "I" in w or "J" in w:
                raise ValueError("I/J require G02 or G03")
            if length == 0:
                continue
            seg = Segment(line,pos,end,rate,spin*speed,60*length/rate,arc)
            samples = [pos,end]
            if arc:
                for angle in (0, math.pi/2, math.pi, 3*math.pi/2):
                    if ((angle-a)*direction) % math.tau <= abs(sweep):
                        samples.append((cx+r*math.cos(angle),cy+r*math.sin(angle),end[2]))
            if any(abs(x)>260 or abs(y)>145 or not 0<=z<=140 for x,y,z in samples):
                raise ValueError("Travel outside X ±260, Y ±145, Z 0–140 mm")
            if move == 0 and pos[2] == 0 and end[:2] != pos[:2]:
                raise ValueError("Raise Z before rapid traverse")
            if end[2] == 0 and (not spin or move == 0):
                raise ValueError("Surface motion requires feed and spindle")
            segments.append(seg)
            pos = end
        except ValueError as error:
            raise ValueError(f"NC line {line}: {error}") from error
    if not segments or not ended:
        raise ValueError("Program requires motion and M30")
    return segments
