"""CPU-only validation of portable paths, CLI stubs, direct API calls and trace handling."""

from pathlib import Path
from importlib.util import find_spec
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "skills" / "clinamen"
sys.path.insert(0, str(ROOT))
import clinamen
from clinamen_runtime import keywords as api
from clinamen_runtime import paths
from clinamen_runtime.judge import accepted

TOPIC = "雨后校园，路灯初亮"
LINE = "冷灰薄罩，暖色点染，湿纸洇边，反光疏密，暗部纸纹"


class Runtime(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.base = Path(self.tmp) / "model space 测试"
        self.adapter = Path(self.tmp) / "adapter 测试"
        self.base.mkdir()
        self.adapter.mkdir()
        (self.base / "config.json").write_text("{}", encoding="utf8")
        (self.adapter / "adapter_model.safetensors").write_bytes(b"not a real model")
        (self.adapter / "adapter_config.json").write_text("{}", encoding="utf8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLINAMEN_")}
        env.update(
            CLINAMEN_BASE=str(self.base),
            CLINAMEN_ADAPTER=str(self.adapter),
            CLINAMEN_DEVICE="cpu",
            CLINAMEN_JUDGE_BASE=str(self.base / "missing"),
            CUDA_VISIBLE_DEVICES="",
        )
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.row = dict(word="影子", bridge="在纸面留一条浅色痕迹", source="斜阳")
        self.reply = dict(words=["斜阳"], items=[self.row], cue_sampling={"method": "top-p"})
        self.visual = dict(words=["斜阳"], attributes=["渐亮"], candidates=[LINE])
        self.trace = Path(self.tmp) / "临时 记录" / "trace.json"

    @patch.object(api, "worker")
    def test_pure_p(self, worker):
        worker.return_value = self.reply
        result = clinamen.generate(TOPIC, n=1, seed=3, top_p=0.91)
        module, payload, *args = worker.call_args.args
        payload = payload[0]
        self.assertEqual(
            (
                module,
                payload["words"],
                payload["top_p"],
                payload["sampling"],
                payload["rank_max"],
                payload["temperature"],
                payload["randomness"],
            ),
            ("associate", None, 0.91, "weighted", None, 1, 0),
        )
        self.assertIn("--adapter", args)
        self.assertEqual(result["items"][0], self.row)
        self.assertEqual(result["status"]["judge_skipped"], "not-installed")
        self.assertEqual(result["status"]["ASSOC"], "qwen-9b-base+lora")

    @patch.object(api, "worker")
    def test_manual_with_output_scope(self, worker):
        worker.return_value = self.reply
        data = clinamen.generate(
            TOPIC, n=1, cue="斜阳", top_p=0.7, sampling_scope="output", judge="off"
        )
        self.assertEqual(data["status"]["cue_source"], "manual")
        self.assertEqual(worker.call_args.args[1][0]["words"], ["斜阳"])
        self.assertEqual(data["status"]["sampling_scope"], "output")

    @patch.object(api, "worker")
    def test_base_override(self, worker):
        worker.return_value = self.visual
        os.environ["CLINAMEN_ADAPTER"] = str(self.adapter / "missing")
        data = clinamen.generate(TOPIC, n=1, medium="image", adapter="base", judge="off")
        self.assertNotIn("--adapter", worker.call_args.args)
        self.assertEqual(data["keywords"], LINE.split("，"))
        self.assertEqual(data["status"]["ASSOC"], "qwen-9b-base")
        with self.assertRaisesRegex(FileNotFoundError, "CLINAMEN_ADAPTER"):
            clinamen.generate(TOPIC)

    @patch.object(api, "worker")
    def test_visual_cli(self, worker):
        worker.return_value = self.visual
        args = [
            "cli",
            "--topic",
            TOPIC,
            "--medium",
            "video",
            "--seed",
            "97",
            "-n",
            "1",
            "--sampling",
            "uniform",
            "--rank-min",
            "5",
            "--rank-max",
            "20",
            "--sampling-scope",
            "cue_start",
            "--trace",
            str(self.trace),
            "--no-judge",
            "--diagnostics",
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        stdout.reconfigure = lambda **kw: None
        with patch.multiple(sys, argv=args, stdout=stdout, stderr=stderr):
            api.main()
        self.assertEqual(stdout.getvalue().strip(), LINE)
        audit = json.loads(self.trace.read_text("utf8"))
        self.assertEqual(audit["status"], json.loads(stderr.getvalue()))
        req = worker.call_args.args[1][0]
        self.assertEqual(
            (req["mode"], req["rank_min"], req["rank_max"], req["sampling"], req["sampling_scope"]),
            ("coding2video", 5, 20, "uniform", "cue_start"),
        )
        with self.assertRaises(FileExistsError):
            clinamen.generate(TOPIC, trace=self.trace)
        worker.assert_called_once()

    @patch.object(api, "worker")
    def test_judge(self, worker):
        os.environ["CLINAMEN_JUDGE_BASE"] = str(self.base)
        worker.side_effect = [self.visual, [0.01, 0.98]]
        data = clinamen.generate(TOPIC, medium="image", n=1, judge="text", trace=self.trace)
        self.assertFalse(data["keywords"])
        self.assertEqual(data["status"]["vetoes"], 1)
        self.assertEqual(data["status"]["JUDGE"], "qwen-9b-text")
        self.assertEqual(worker.call_args.args[0], "judge")
        self.assertEqual(len(worker.call_args.args[1]), 2)
        self.assertEqual(accepted([0.19, 0.81, 0.11, 0.8, 0.2, 0.82, 0.98, 0.99], 4), [1, 2, 3])
        with self.assertRaises(ValueError):
            accepted([float("nan"), 0.1], 1)

    @patch.object(api, "worker")
    def test_judge_missing(self, worker):
        worker.return_value = self.reply
        with self.assertRaisesRegex(FileNotFoundError, "CLINAMEN_JUDGE_BASE"):
            clinamen.generate(TOPIC, n=1, judge="text", trace=self.trace)
        self.assertEqual(
            json.loads(self.trace.read_text("utf8"))["status"]["judge_error"], "FileNotFoundError"
        )
        worker.assert_called_once()

    @patch.object(api, "worker")
    def test_reject_invalid(self, worker):
        for kw in (
            dict(n=False),
            dict(n=13),
            dict(seed="a"),
            dict(cue="斜阳", top_p=0.9),
            dict(cue_source="bank"),
            dict(transfer="table"),
            dict(sampling_scope="all", memory_strength=0.4),
            dict(judge="http"),
            dict(top_p=0),
            dict(rank_min=5, rank_max=4),
            dict(sampling="greedy"),
            dict(temperature=-1),
            dict(randomness=2),
        ):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                clinamen.generate(TOPIC, **kw)
        worker.assert_not_called()

    @patch.object(api, "worker")
    def test_model_failure(self, worker):
        worker.side_effect = RuntimeError("no usable cue")
        with self.assertRaisesRegex(RuntimeError, "no usable cue"):
            clinamen.generate(TOPIC, trace=self.trace)
        audit = json.loads(self.trace.read_text("utf8"))
        self.assertEqual(audit["selected"], [])
        self.assertEqual(audit["status"]["output"], "empty")
        worker.assert_called_once()

    @patch.object(api.subprocess, "run")
    def test_worker_failure_messages(self, run):
        run.side_effect = [
            subprocess.TimeoutExpired("worker", 300, stderr=b"loading"),
            subprocess.CalledProcessError(3221225477, "worker", stderr=b"pagefile"),
        ]
        for detail in ("timed out after 300s.*loading", "0xC0000005.*pagefile"):
            with self.assertRaisesRegex(RuntimeError, detail):
                clinamen.generate(TOPIC, judge="off")
        self.assertEqual(run.call_args.kwargs["cwd"], ROOT / "scripts")

    def test_paths(self):
        os.environ.pop("CLINAMEN_MODELS", None)
        for k in ("CLINAMEN_BASE", "CLINAMEN_ADAPTER", "CLINAMEN_DEVICE", "CLINAMEN_JUDGE_BASE"):
            del os.environ[k]
        for key in ("base", "adapter", "judge"):
            self.assertEqual(paths.model_dir(key), (ROOT / "models" / key).resolve())
        self.assertEqual(paths.device(), "cuda:0")

    def test_windows_checkout_and_model_identity(self):
        source = ROOT / "scripts" / "clinamen_runtime" / "templates.py"
        text = source.read_text("utf8")
        self.assertEqual(hashlib.sha256(text.encode("utf8")).hexdigest(), paths.TEMPLATE_SHA256)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            paths.verify_adapter(self.adapter)

    def test_adapter_config_after_checksum(self):
        fixture = (self.adapter / "adapter_model.safetensors").read_bytes()
        config = {
            "peft_type": "LORA",
            "task_type": "CAUSAL_LM",
            "r": 8,
            "lora_alpha": 16,
            "bias": "none",
        }
        config_path = self.adapter / "adapter_config.json"
        with patch.object(paths, "ADAPTER_SHA256", hashlib.sha256(fixture).hexdigest()):
            config_path.write_text(json.dumps(config), encoding="utf-8")
            paths.verify_adapter(self.adapter)
            config_path.write_text(json.dumps({**config, "lora_alpha": 2}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "configuration"):
                paths.verify_adapter(self.adapter)

    def test_cli_from_other_directory(self):
        for file in [ROOT / "clinamen.py", ROOT / "scripts" / "keywords.py"]:
            command = [sys.executable, "-B", "-X", "utf8", str(file)]
            result = subprocess.run(
                command + ["--help"], capture_output=True, encoding="utf8", cwd=self.tmp
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--top-p", result.stdout)
            result = subprocess.run(
                command + ["--topic", TOPIC, "--top-p", "0"],
                capture_output=True,
                encoding="utf8",
                cwd=self.tmp,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("must be in", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    @unittest.skipUnless(
        find_spec("torch") and find_spec("transformers"), "Worker import needs PyTorch and transformers"
    )
    def test_real_worker_bad_sha(self):
        # Real subprocess import graph, fake adapter rejected before loading any model.
        with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
            clinamen.generate(TOPIC, n=1, judge="off")


if __name__ == "__main__":
    unittest.main()
