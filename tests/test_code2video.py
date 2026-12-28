"""CPU contract checks; the end-to-end GPU checks are kept in work/code2video."""
import unittest
import sys
import json
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'skills/clinamen'),str(ROOT/'skills/clinamen/scripts')]
import clinamen
from clinamen_runtime.c2v_api import request
from clinamen_runtime.c2v_fields import record
from clinamen_runtime.c2v_flow import apply,design,finish
from clinamen_runtime.c2v_select import order
from clinamen_runtime.sampling import SamplingPolicy

class Contract(unittest.TestCase):
    def test_limits(self):
        for params in [dict(style='墨色',cue='雨'),dict(style='墨色',avoid='墨'),dict(cue='竹',avoid='竹'),
                       dict(shots='abc'),dict(shots=['']*2),dict(n=True),dict(n=13),dict(next_scene='中'*221),
                       dict(judge_mode='jev'),dict(cue='沙',policy=SamplingPolicy(top_p=.6))]:
            with self.subTest(params=params),self.assertRaises(ValueError):
                request('主题',**params)
    def test_sampling(self):
        a=request('体操',policy=SamplingPolicy(top_p=.9))
        self.assertEqual(a['policy']['sampling_scope'],'cue')
        self.assertIsNone(a['policy']['rank_max'])
        b=request('体操',style='泥塑',policy=SamplingPolicy(top_p=.82))
        self.assertEqual(b['policy']['sampling_scope'],'output')
        self.assertEqual(b['policy']['top_p'],.82)
    def test_legacy_misuse(self):
        with self.assertRaises(ValueError):
            clinamen.generate('字',medium='image',shots=['画'])
        with self.assertRaises(ValueError):
            clinamen.generate('字',medium='code2video',memory_strength=.2)
    def test_route(self):
        with patch('clinamen_runtime.c2v_api.run',return_value={'medium':'code2video'}) as worker:
            resp=clinamen.generate('一',shots=['二'],next_scene='三',medium='code2video',top_p=.8,n=4)
        self.assertEqual(resp['medium'],'code2video')
        self.assertEqual(worker.call_args.kwargs['shots'],['二'])
        self.assertEqual(worker.call_args.kwargs['next_scene'],'三')
        self.assertEqual(worker.call_args.kwargs['policy'].top_p,.8)
    def test_parser(self):
        req=dict(task='design',cue='地板',avoid='灯笼')
        ok='技法=漆面拓印｜配色=焦黑涂在外侧｜规律=表面隆起时乳色窄带一段段挤紧'
        self.assertTrue(record(ok,req)['strict'])
        self.assertFalse(record(ok,req)['issues'])
        for text,issue in [(ok.replace('漆面','地板'),'literal-cue'),('技法=漆面','format'),
                           (ok.replace('规律','配色'),'format'),(ok.replace('表面','灯笼'),'avoid')]:
            self.assertIn(issue,record(text,req)['issues'])
    def test_shot_continuity(self):
        class Model:
            def __init__(self):self.inps=[]
            def complete(self,rows,*args,**kwargs):
                self.inps+=rows
                return ['造型=纸带弧线用淡褐色勾出｜联动=每次折叠就把纸带亮边压窄一点｜收尾=留下最后一段硬边的折痕']*len(rows)
        p=request('纸带上扬',n=1,style='墨染',shots=['纸带折叠'],next_scene='盒盖')
        model=Model()
        stock=design(model,'art',p,[],{}, {})
        value=apply(model,'art',p,stock,{}, {})
        self.assertEqual(len(value[0]['shots']),2)
        self.assertEqual([r['style'] for r in model.inps],['墨染']*2)
        self.assertEqual([r['next_scene'] for r in model.inps],['纸带折叠','盒盖'])
        result=finish(p,value,{0:{'score':.05,'veto':True}},{},{})
        self.assertEqual(result['directions'],[])
        self.assertEqual(result['status']['reason'],'all-vetoed')
    def test_drop_incomplete(self):
        class Model:
            def complete(self,rows,*args,**kwargs):return ['只有一行坏答案']*len(rows)
        p=request('翻页',n=1)
        trace={}
        self.assertEqual(design(Model(),'x',p,['鱼'],{},trace),[])
        self.assertEqual(len(trace['passes']),2)
        p=request('翻页',n=1,style='剪纸')
        self.assertEqual(apply(Model(),'x',p,design(Model(),'x',p,[],{},{}),{},{}),[])
