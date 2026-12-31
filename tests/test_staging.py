"""Opt-in scene and camera sampler contract. No GPU or reference movie here."""
from pathlib import Path
import json,sys,tempfile,unittest
from unittest.mock import Mock,patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'skills/clinamen'),str(ROOT/'skills/clinamen/scripts')]
import clinamen
from clinamen_runtime.c2v_api import request
from clinamen_runtime.c2v_staging import stage,parse,prompt,frame_topic,sample_cues,review_fragments
from clinamen_film import job,bridge
from clinamen_runtime.sampling import SamplingPolicy

LINE='场景=山谷间的果园刚刚下过雨｜构图=仰视树梢，左边的山占画面一半｜调度=雨滴从树叶滑到枝丫下方｜运镜=镜头向上升过叶片，远山相对下移｜落幅=雨滴在画面左下方落进草地'
def record(i=0,n=1):
    return dict(index=i,style='线描',shots=[dict(scene='落雨',motion='叶尖摇曳',end='落下') for j in range(n)])
def packet(*rows):
    return dict(directions=list(rows),status={'routing':{}},_trace={})

class Staging(unittest.TestCase):
    def test_routing(self):
        self.assertFalse(request('落雨')['staging'])
        for kwargs in [dict(adapter='c2v-base',staging=True),dict(staging='no')]:
            with self.assertRaises(ValueError):request('落雨',**kwargs)
        with self.assertRaises(ValueError):clinamen.generate('落雨',medium='idea',staging=True)
        with patch('clinamen_runtime.c2v_api.run',return_value={}) as model:
            clinamen.generate('落雨',medium='code2video',staging=True,top_p=.91)
        self.assertTrue(model.call_args.kwargs['staging'])
    def test_independent_draw(self):
        source=Mock()
        source.info={'v1':{'sha256':'v1'}}
        source.cues.return_value=(['书签'],dict(method='top-p'),[1])
        trace={};state={}
        req=request('落雨',staging=True,seed=101,n=1,policy=SamplingPolicy(top_p=.93))
        self.assertEqual(sample_cues(source,req,['别针'],state,trace),['书签'])
        _,seed,pol,exclusions,_=source.cues.call_args.args
        self.assertNotEqual(seed,101)
        self.assertEqual(pol.top_p,.93)
        self.assertIn('别针',exclusions)
        self.assertEqual(trace['staging_cues'],['书签'])
        self.assertEqual(sample_cues(None,request('落雨',staging=True,n=2,cue='窗'),[],{},{}),['窗','窗'])
    def test_filter(self):
        q=dict(task='staging',topic='落雨',style='线描',avoid='狂风',cue='书签')
        self.assertIn('落雨',prompt(**q))
        self.assertIn('树梢',parse(LINE,q)['composition'])
        for x in (LINE.replace('运镜=','构图='),LINE.replace('树梢','书签'),LINE.replace('树梢','狂风'),LINE[:-17],LINE+'｜错误',LINE.replace('叶片','<|')):
            with self.assertRaises(ValueError):parse(x,q)
    def test_continuity(self):
        m=Mock()
        m.complete.side_effect=[['bad',LINE],['bad'],[LINE]]
        req=request('落雨',shots=['雨滴落进草地'],staging=True,n=2,policy=SamplingPolicy(sampling_scope='all',top_p=.84))
        a,b=record(1,2),record(0,2)
        b['shots'][1]['scene']='雨滴落进草地'
        out=stage(m,req,packet(a,b),['书签','别针'])
        self.assertEqual([d['index'] for d in out['directions']],[0])
        self.assertEqual(out['status']['staging']['dropped'],[1])
        self.assertEqual(m.complete.call_args.args[3].top_p,.84)
        self.assertIn('草地',m.complete.call_args.args[0][0]['previous'])
        self.assertNotIn('staging',b['shots'][0])
        self.assertIn('果园',frame_topic(out['directions'][0]['shots'][0]))
        self.assertEqual(frame_topic({'scene':'景'*220,'staging':out['directions'][0]['shots'][0]['staging']}),'景'*220)
    def test_no_substitution(self):
        m=Mock()
        m.complete.return_value=['?']
        out=stage(m,request('落雨',staging=True),packet(record()),['别针'])
        self.assertEqual(out['directions'],[])
        self.assertEqual(out['status']['reason'],'no-complete-staging')
        self.assertEqual(len(out['_trace']['staging']),2)
    def test_partial_cue_review_is_advisory(self):
        m=Mock()
        m.complete.return_value=[LINE.replace('树梢','果园树梢')]
        req=request('落雨',staging=True,n=1)
        result=stage(m,req,packet(record()),['露天果园'])
        self.assertEqual(result['selected'],0)
        self.assertEqual(job.advisory(result),[0])
        self.assertEqual(result['status']['staging']['review'][0]['check_repeated_cue_fragments'],['果园'])
        q=dict(cue='露天果园',topic='果园落雨',style='线描')
        self.assertFalse(review_fragments(result['directions'][0]['shots'][0]['staging'],q))
    def test_handoff(self):
        m=Mock()
        m.complete.return_value=[LINE]
        out=stage(m,request('落雨',n=1,staging=True),packet(record()),['别针'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'job'
            job.start(path,'落雨',plan=out)
            spec=job.read(path/'film.json')['shots'][0]
            self.assertIn('雨滴',spec['action'])
            self.assertIn('向上升',spec['camera'])
            self.assertIn('果园',spec['construction'])
            self.assertIn('草地',spec['carry'])
            self.assertEqual(spec['scene'],'落雨')
            for k in ('full','plan','motion'):
                data=json.loads(bridge.packet(path,phase=k)['text'])
                self.assertIn('向上升',data['staging'][0]['camera'])
                self.assertNotIn('别针',str(data))
        del out['directions'][0]['shots'][0]['staging']['camera']
        with self.assertRaises(ValueError):job.raw_plan(out)

if __name__=='__main__':unittest.main()
