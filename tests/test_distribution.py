"""Verify public release contents and path resolution. CPU only. No network."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "clinamen"
sys.path.insert(0, str(SKILL / "scripts"))
from clinamen_runtime import c2v_api as api
from clinamen_runtime.c2v_paths import CHECKS, check_local, verify_template
from clinamen_runtime.c2v_notice import read_notice
from clinamen_runtime.c2v_transfer import read_projection
from clinamen_runtime.paths import model_dir
import fetch_models


class Distribution(unittest.TestCase):
    def test_installer_role_selection(self):
        self.assertEqual(fetch_models.roles_for(), ("base", "adapter"))
        self.assertEqual(fetch_models.roles_for(True, True), ("adapter", "art", "bind", "frame", "impression02"))
        self.assertEqual(fetch_models.roles_for(True, False, True), ("base", "judge"))
        for role in fetch_models.roles_for(True):
            for name, size, sha in fetch_models.FILES[role]:
                self.assertRegex(sha, "^[0-9a-f]{64}$")
                self.assertGreater(size, 0)
                self.assertEqual(Path(name).name, name)
                for src in ("hf", "ms"):
                    url = fetch_models.source_url(role, name, src)
                    self.assertTrue(url.startswith("https://"))
                    self.assertTrue(url.endswith(name))
                    if role in ("art", "bind", "impression02", "frame"):
                        self.assertIn("/adapters/" + role + "/", url)
                        self.assertIn("huggingface.co" if src=="hf" else "modelscope.cn", url)
                    if role == "judge":
                        self.assertIn(CHECKS[role][src], url)

    def test_packaged_readouts(self):
        learned = read_projection(CHECKS, None, CHECKS["art"]["sha256"])
        self.assertEqual(learned["sha256"], CHECKS["projection"]["sha256"])
        advisory = read_notice(CHECKS, learned)
        self.assertEqual(advisory["parent"], learned["sha256"])
        self.assertEqual(read_projection(CHECKS, None, "unrelated"), None)
        for role in ("art", "bind"):
            verify_template(CHECKS[role]["template"])

    def test_missing_models(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {"CLINAMEN_JUDGE_BASE": td}):
            self.assertEqual(model_dir("judge"), Path(td).resolve())
            with self.assertRaisesRegex(FileNotFoundError, "--code2video"):
                check_local(draw=False)

    def test_launch_packaged_worker(self):
        request = api.request("打开一本书", n=2, controls=True)
        with patch.object(api.subprocess, "run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = b'{"directions":[],"status":{}}'
            api.execute(request)
        args, kw = run.call_args
        self.assertEqual(args[0][-2:], ["-m", "clinamen_runtime.c2v_worker"])
        self.assertEqual(kw["cwd"], SKILL / "scripts")
        self.assertEqual(json.loads(kw["input"]), request)
        self.assertEqual(kw["env"]["HF_HUB_OFFLINE"], "1")

    def test_cli_dispatch(self):
        from clinamen_runtime import keywords
        args = ["keywords.py", "--medium", "code2video", "--topic", "风起", "--shot", "叶落", "--controls"]
        with patch.object(sys, "argv", args), patch.object(api, "run", return_value={"status":{}}) as gen, patch("builtins.print"):
            keywords.main()
        self.assertEqual(gen.call_args.kwargs["shots"], ["叶落"])
        self.assertTrue(gen.call_args.kwargs["controls"])


if __name__ == "__main__":
    unittest.main()
