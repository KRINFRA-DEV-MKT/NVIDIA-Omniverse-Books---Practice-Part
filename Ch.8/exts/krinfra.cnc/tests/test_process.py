import unittest
from pathlib import Path
from krinfra.cnc.process import ProcessExecutor
from krinfra.cnc.nc_parser import build_execution_queue

DATA = Path(__file__).resolve().parents[1] / "data"


def cycle(program="Contour", scenario="Normal"):
    return ProcessExecutor((DATA / (program+".nc")).read_text(), DATA / (scenario+".csv"))


class TestProcess(unittest.TestCase):
    def test_normal(self):
        for name in ("Contour", "Circle"):
            p = cycle(name)
            p.update(60)
            self.assertEqual((p.state,p.rpm,p.feed), ("DONE",0,0))
        arcs = [m for m in p.moves if m.arc]
        self.assertEqual(len(arcs),2)
        self.assertAlmostEqual(arcs[-1].point(1)[0],-115)

    def test_mode(self):
        moves = build_execution_queue("G21 G90 G00 X30\nG91 X-15\nM30")
        self.assertAlmostEqual(moves[-1].point(1)[0],15)

    def test_reject(self):
        for code in ("G00 X500", "G54", "G01 X1 F-10"):
            with self.assertRaises(ValueError):
                build_execution_queue(code+"\nM30")

    def test_latch(self):
        p = cycle(scenario="Fault")
        p.update(7)
        self.assertEqual((p.state,p.feed),("WARNING",2400))
        p.update(3)
        p.acknowledge()
        self.assertEqual(p.alarm,"TEMP")
        stopped = p.pos
        p.update(9)
        self.assertEqual((p.pos,p.state),(stopped,"ALARM"))
        p.acknowledge()
        p.update(60)
        self.assertEqual(p.state,"DONE")

    def test_hold_and_door(self):
        p = cycle()
        p.update(3)
        p.hold = True
        stopped = p.pos
        p.update(1)
        self.assertEqual((p.state,p.pos),("HOLD",stopped))
        p.hold = False
        p.samples[p.index] = (4,1,0,30,0)
        p.update(0)
        self.assertEqual(p.alarm,"DOOR")
