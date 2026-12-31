"""CPU contracts for opt-in and auto visual direction. No checkpoint needed."""
import json,sys,tempfile,unittest
from unittest.mock import Mock,patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'skills/clinamen'),str(ROOT/'skills/clinamen/scripts')]
from clinamen_runtime.c2v_frame import parse,brief
from clinamen_runtime.c2v_direction import resolve,inspect,direct
from clinamen_runtime.c2v_api import request
from clinamen_runtime.sampling import SamplingPolicy
from clinamen_film import job,bridge

TEXT='构图=水滴从左侧落向右下｜造型=折面拼出水滴和背景｜色层=蓝底白边突出水滴｜动势=水滴落下撑开折面｜实现=沿滴边取24段错位绘制'
def choices():
    return [dict(index=i,style='折面拼贴',shots=[dict(scene='水滴落下',motion='轮廓变宽',end='落入水中')]) for i in [3,2,9]]
class FrameContracts(unittest.TestCase):
    def test_format(self):
        self.assertEqual(parse(TEXT)['layout'],'水滴从左侧落向右下')
        for t in (TEXT[:-12],TEXT+'｜',TEXT.replace('色层','造型'),TEXT.replace('蓝底','<|')):
            with self.assertRaises(ValueError):parse(t)
        with self.assertRaises(ValueError):brief('direct','',style='折面')
        self.assertIn('飞鸟',brief('direct','飞鸟',style='剪影'))
        self.assertEqual(inspect(TEXT,dict(avoid='水滴',style='折面',topic='水滴'),None)[1],'avoid')
    def test_selection_and_sampling(self):
        req=request('水滴落下',policy=SamplingPolicy(top_p=.89,sampling_scope='all'))
        engine=Mock()
        engine.complete.return_value=['? ',TEXT,TEXT.replace('从左侧落向右下','沿右边飞入画心')]
        originals=choices()
        result=dict(directions=originals,status=dict(routing={}),_trace={})
        direct(engine,req,result,'demo')
        self.assertEqual(result['selected'],2)
        self.assertEqual(result['status']['frame_direction']['missing'],1)
        self.assertEqual(engine.complete.call_args.args[3].top_p,.89)
        self.assertEqual(engine.complete.call_args.args[3].sampling_scope,'all')
        self.assertNotIn('frame_direction',originals[0]['shots'][0])
        req['rank']=False
        self.assertEqual([s['index'] for s in direct(engine,req,dict(directions=originals,status=dict(routing={}),_trace={}), 'demo')['directions']],[3,2,9])
        req['frame_mode']='required'
        with self.assertRaises(ValueError):direct(engine,req,dict(directions=originals,status=dict(routing={}),_trace={}), 'demo')
    def test_absent(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'CLINAMEN_FRAME':tmp}):
            for mode in ['off','auto']:
                self.assertIsNone(resolve(Path(tmp),request('水滴',frame_mode=mode),'x',{}))
            with self.assertRaises(FileNotFoundError):resolve(Path(tmp),request('水滴',frame_mode='required'),'x',{})
            with self.assertRaises(ValueError):request('水滴',frame_mode='force')
            with self.assertRaises(ValueError):request('水滴',frame_mode='required',adapter='c2v-base')
    def test_proof(self):
        from clinamen_film import render
        import numpy as np
        a=np.full((256,384,3),40,np.uint8)
        self.assertEqual(render.frame_change(a,a+42)['tiles'],0)
        b=a.copy();b[:,::12]=255
        self.assertGreater(render.frame_change(b,a)['tiles'],10)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'frame-test'
            item=choices()[0]
            item['shots'][0]['frame_direction']=parse(TEXT)
            job.start(path,'水滴落下',plan=item,seconds=1,fps=12,width=480,height=270)
            spec=job.read(path/'film.json')
            spec['look'].update(palette={'ink':'#223344'},signature='亮边',surface='折面')
            spec['shots'][0]['unbound']='按轨迹平移'
            self.assertEqual(spec['shots'][0]['camera'],parse(TEXT)['layout'])
            job.save(path/'film.json',spec)
            draw="""function draw(g,f){g.fillStyle='#aaddff';g.fillRect(0,0,480,270);
              if(!f.plain){g.fillStyle='#6a7182';for(let x=0;x<480;x+=22)g.fillRect(x,0,6,270);}
              g.fillStyle='#0d3380';g.fillRect(200,40+100*f.u,70,60);
              f.signature(()=>{g.fillStyle='#ffffff';g.fillRect(207,49+100*f.u,48,20)})}"""
            scene=path/'scene.js'
            scene.write_text(draw.replace('!f.plain','true'),encoding='utf8')
            with self.assertRaisesRegex(RuntimeError,'开关无差异'):render.run(path,'proof',sample_width=320)
            scene.write_text(draw,encoding='utf8')
            self.assertTrue(render.run(path,'proof',sample_width=320)['checks'])
            self.assertEqual(len(bridge.packet(path,phase='critic')['images']),3)
            self.assertIn('frame_directions',bridge.packet(path,phase='draw')['text'])
            self.assertEqual(len(job.read(path/'review/checks.json')['shots'][0]['whole_frame']),3)

if __name__=='__main__':unittest.main()
