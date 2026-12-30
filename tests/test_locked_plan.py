"""A selected shot must reach planning, drawing and visual review unchanged."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from test_film import bridge, direction, edit, job


class LockedPlan(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "film"
        self.plan = direction()
        self.plan.update(cue="unused-cue", staging_cue="unused-staging", design={"palette":"ink"})
        self.shot = self.plan["shots"][0]
        self.shot.update(staging=dict(setting="alley", composition="left", blocking="passes",
                                      camera="low arc", ending="shadow"),
                         frame_direction=dict(layout="low", shape="wedge", color="blue",
                                              motion="turn", implementation="hatching"))
        job.start(self.home, "user words", plan=self.plan)
        self.spec = edit(self.home)

    def test_original_controls_cannot_be_dropped_or_overridden(self):
        job.load_job(self.home)
        for change in [None, {"origin":"agent", "reason":"try different"},
                       {"driver":"time"}, {"parameter":"other"}, {"percent":[0,1,2,3,4]}]:
            spec = deepcopy(self.spec)
            q = spec["shots"][0]
            if change is None:
                q.update(control=None, unbound="dropped")
            else:
                q["control"].update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,"已锁定"):
                job.load_job(self.home, spec)

    def test_plan_stays_out_of_system_and_reaches_critic(self):
        root = self.home / "review"
        root.mkdir()
        (self.home/"index.html").write_bytes(b"x")
        job.save(root/"checks.json",dict(hash=job.digest(b"x"),project_key=bridge.project_key(self.home)))
        for phase in ("full","sheet","plan","draw","critic"):
            answer = bridge.packet(self.home, phase=phase, text_only=True)
            self.assertIn("完全照着执行",answer["instructions"])
            self.assertNotIn("raw style",answer["instructions"])
            self.assertNotIn("unused-",answer["text"])
            data = json.loads(answer["text"])
            current = data.get("locked_plan",data.get("selection"))
            self.assertEqual(current["shots"],[self.shot])
            self.assertEqual(current["design"],self.plan["design"])
        self.assertNotIn("raw style",bridge.packet(self.home,phase="motion")["text"])
        self.assertIn("完全照着方案执行",(self.home/"HANDOFF.md").read_text("utf8"))
