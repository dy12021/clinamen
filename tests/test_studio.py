"""Offline release checks. No model download, network calls or GPU."""
from pathlib import Path
import json, os, sys, tempfile, unittest
from unittest.mock import patch

SKILL=Path(__file__).resolve().parents[1]/"skills/clinamen"
sys.path[:0]=[str(SKILL),str(SKILL/"scripts")]
import clinamen, fetch_models
from clinamen_runtime import paths, c2v_api as api, c2v_paths, render_review
from clinamen_runtime import vibe, vibe_format, c2v_frame

class PublishedHeads(unittest.TestCase):
    def test_selected_paths(self):
        self.assertEqual(len(paths.CATALOG),22)
        self.assertEqual(len(fetch_models.roles_for(all_adapters=True)),22)
        self.assertEqual(fetch_models.roles_for(vision=True),("judge","eye02"))
        self.assertIn("eye02", fetch_models.roles_for(selected=["eye01"]))
        self.assertEqual(fetch_models.roles_for(selected=["art","art"]),("art",))
        defaults=fetch_models.roles_for(studio=True)
        self.assertEqual(set(defaults),{"base","judge","art","bind","frame","adapter","impression02","eye02","prompt","review"})
        for role,spec in paths.CATALOG.items():
            self.assertFalse(Path(spec["path"]).is_absolute())
            self.assertNotIn("..",Path(spec["path"]).parts)
            self.assertNotIn(role if spec["group"]=="archive" else "_",defaults)
            for name,(size,sha) in spec["files"].items():
                self.assertEqual(Path(name).name,name)
                self.assertGreater(size,0)
                self.assertRegex(sha,r"^[a-f0-9]{64}$")
                for src in ("hf","ms"):
                    url=fetch_models.source_url(role,name,src)
                    self.assertIn("/"+paths.MANIFEST["repo"]+"/resolve/",url)
                    self.assertTrue(url.endswith("/"+(Path(spec["path"])/name).as_posix()))
        for role in ("frame","impression02","structure01"):
            self.assertEqual(paths.CATALOG[role]["parent"],c2v_paths.CHECKS["art"]["sha256"])
        for tag in (c2v_frame.VERSION,vibe_format.VERSION):
            c2v_paths.verify_template(tag)
    def test_corrupt_input(self):
        with tempfile.TemporaryDirectory() as t,patch.dict(os.environ,CLINAMEN_MODELS=str(Path.cwd()),CLINAMEN_IMPRESSION02=t):
            self.assertEqual(paths.model_dir("impression02"),Path(t).resolve())
            with self.assertRaises(FileNotFoundError):paths.check_role("impression02")
            for name in paths.CATALOG["impression02"]["files"]:
                (Path(t)/name).write_text("junk")
            with self.assertRaises(ValueError):paths.check_role("impression02")
    def test_controls_and_visibility(self):
        with self.assertRaises(ValueError):api.request("电车",abstraction="unreal")
        data=dict(directions=[dict(index=3,cue="胶片",staging_cue="纸船",style="柔和")],status={"abstraction":"impression02"},_trace={"secret":"trace-only"})
        with patch.object(api.subprocess,"run") as mock,tempfile.TemporaryDirectory() as t:
            mock.return_value.returncode=0
            mock.return_value.stdout=json.dumps(data).encode()
            trace=Path(t)/"log.json"
            result=clinamen.generate_distinct("电车",trace=trace,staging=True,top_p=.9,controls=True)
            payload=json.loads(mock.call_args.kwargs['input'])
            self.assertTrue(payload["controls"] and payload["staging"])
            self.assertEqual(payload["abstraction"],"impression02")
            self.assertEqual(payload["policy"]["top_p"],.9)
            self.assertEqual(result["directions"],[{"index":3,"style":"柔和"}])
            self.assertNotIn("_trace",result)
            self.assertEqual(json.loads(trace.read_text("utf8"))["directions"][0]["cue"],"胶片")
            with self.assertRaises(FileExistsError):clinamen.generate_distinct("电车",trace=trace)
    def test_review_boundary(self):
        with self.assertRaises(TypeError):clinamen.review_renders("movie.mp4")
        with self.assertRaises(ValueError):clinamen.review_renders([])
        with self.assertRaises(ValueError):clinamen.review_renders([__file__],take=2)
        with patch.object(render_review,"launch",return_value={}) as run:
            clinamen.review_renders([__file__],head="eye02-r8",fixed_layout=True,recent=[__file__])
            p=run.call_args.args[0]
            self.assertTrue(p['fixed_layout'])
            self.assertEqual(p['head'],'eye02-r8')
            self.assertEqual(p['recent'],p['files'])
    def test_vibe_separation(self):
        self.assertIn("impression02",fetch_models.roles_for(vibe=True))
        for text,valid in [("界面=橙色底，交互=点击站名，验收=时间更新",True),
                           ("界面=橙色底｜交互=点击站名",False),
                           ("界面=橙色底｜交互=点击站名｜验收=时间更新｜其他=未知",False)]:
            self.assertEqual(vibe.parse_fields(text,"coding")[1],valid)
        with tempfile.TemporaryDirectory() as d, patch("clinamen_runtime.vibe.check_role"), \
             patch("clinamen_runtime.c2v_api.execute") as execute,patch("clinamen_runtime.vibe.Engine") as engine:
            execute.return_value={"directions":[{"index":1,"cue":"水壶","style":"半透明橙面和细白线"}]}
            engine.return_value.generate.return_value=[{"structured":True,"truncated":False,"text":"sample"}]
            dest=Path(d)/"test"
            vibe._worker("coding","车站网页",dest,27,2)
            request=execute.call_args.args[0]
            self.assertTrue(request["design_only"])
            self.assertEqual(request["abstraction"],"impression02")
            prompt=engine.return_value.generate.call_args.args[0][0]
            self.assertEqual(prompt["style"],"半透明橙面和细白线")
            self.assertNotIn("水壶",str(prompt))
            self.assertEqual(json.loads((dest/"route.json").read_text("utf8"))["decision"],"single_no_vote")

    def test_vibe_arguments(self):
        with self.assertRaises(ValueError):clinamen.vibe("网页",domain="unknown",out="test")
        with self.assertRaises(FileExistsError):clinamen.vibe("网页",domain="coding",out=SKILL)
        self.assertIn("交互=",vibe_format.make_prompt("prompt","网页","coding"))
