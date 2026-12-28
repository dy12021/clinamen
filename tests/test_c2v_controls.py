"""Small checks for the optional numeric output and transfer projection."""
from pathlib import Path
import sys,unittest,json,tempfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'skills/clinamen'),str(ROOT/'skills/clinamen/scripts')]
from clinamen_runtime.c2v_curve import parse_curve,curve_value
from clinamen_runtime.c2v_flow import bind,finish
from clinamen_runtime.c2v_api import request
from clinamen_runtime.c2v_fields import record
from clinamen_runtime.c2v_transfer import scores,read_projection
import clinamen
EXAMPLE='驱动=裙摆角速度｜属性=纱线间距｜强度=5,20,60,90,100'

class NumericControl(unittest.TestCase):
    def test_parse(self):
        for s in (EXAMPLE,EXAMPLE.replace('｜','|').replace('=', '：').replace(',','%，')+'%',EXAMPLE+'\n'):
            with self.subTest(v=s):
                out=parse_curve(s)
                self.assertEqual(out['percent'],[5,20,60,90,100])
                self.assertEqual(out['parameter'],'纱线间距')
    def test_bad(self):
        for s in ('','驱动=转速｜属性=线宽｜强度=10,100',
                  '驱动=转速｜属性=转速｜强度=0,10,45,65,87',
                  '驱动=转速｜属性=线宽｜强度=0,10,45,65,101',
                  '驱动=转速｜属性=线宽｜强度=0,0,0,0,0',
                  EXAMPLE.replace('20','-5'),EXAMPLE+'\n补一段',EXAMPLE.replace('角速度','(1+1)')):
            self.assertIsNone(parse_curve(s))
    def test_curve(self):
        d=parse_curve(EXAMPLE)
        self.assertEqual(curve_value(d,0),.05)
        self.assertEqual(curve_value(d,12),1.)
        self.assertEqual(curve_value(d,-2),.05)
        self.assertAlmostEqual(curve_value(d,.625,1,21),16.)
        self.assertAlmostEqual(clinamen.control_value(d,.75),.9)
        for v in [None,False,'1',float('inf'),float('nan')]:
            with self.assertRaises(ValueError):curve_value(d,v)
        for arg in [None,{},dict(percent=[1]*6),dict(percent=[True]*5),dict(percent=[123]*5)]:
            with self.assertRaises(ValueError):curve_value(arg,1)
    def test_missing_control_keeps_plan(self):
        class Engine:
            def complete(self,requests,name,*args,**kw):
                assert name=='bind' and all(r['task']=='bind' for r in requests)
                return [EXAMPLE,'格式不合格',EXAMPLE.replace('纱线','白线')]
        p=request('舞者旋转',style='丝网套印',controls=True,shots=['舞者提裙','舞者暂停'],avoid='白线')
        it=dict(index=2,style=p['style'],shots=[dict(scene=v,drawing='裙摆为红色线团',
               motion='转得越快红线缝隙就越大',end='红线贴回裙摆边缘') for v in p['scenes']])
        out=bind(Engine(),p,finish(p,[it],{},dict(routing={}),{}),'v')
        self.assertEqual(out['selected'],2)
        shots=out['directions'][0]['shots']
        self.assertEqual(shots[0]['control'],parse_curve(EXAMPLE))
        self.assertIsNone(shots[1]['control'])
        self.assertIsNone(shots[2]['control'])
        self.assertNotIn('control',out['_trace']['before_judge'][0]['shots'][0])
        self.assertEqual(out['status']['controls']['valid'],1)
        self.assertEqual(out['_trace']['curves'][-1]['error'],'avoid')
    def test_api_optional(self):
        with self.assertRaises(ValueError):request('云',controls=1)
        self.assertFalse(request('云')['controls'])
        with self.assertRaises(ValueError):clinamen.generate('云',medium='image',controls=True)
        with patch('clinamen_runtime.c2v_api.run',return_value={'directions':[]}) as worker:
            clinamen.generate('云',medium='code2video',controls=True)
            self.assertTrue(worker.call_args.kwargs['controls'])
    def test_empty_not_filled(self):
        out=bind(None,request('场景',controls=True),
            dict(_trace={},directions=[],status=dict(routing={})), 'hash')
        self.assertEqual(out['directions'],[])
        self.assertEqual(out['status']['controls']['requested'],0)
    def test_direct_constraints(self):
        from clinamen_runtime.c2v_api import bind_request
        from clinamen_runtime.c2v_curve import follows
        shot=dict(scene='花瓣开合',style='金线',drawing='边缘金线',motion='展开时金线变细')
        for fields in [dict(driver='张角'),dict(parameter='线宽'),dict(trend='bad'),
                       dict(driver='张角',parameter='张角'),dict(driver='张角',parameter='线宽｜额外'),
                       dict(driver='张角',parameter=' ') ]:
            with self.assertRaises(ValueError):bind_request([{**shot,**fields}])
        for invalid in ([],shot,['invalid'],[shot]*49):
            with self.assertRaises(ValueError):bind_request(invalid)
        with self.assertRaises(ValueError):bind_request([shot],style='指定不一致')
        with self.assertRaises(ValueError):bind_request([shot],sampling_scope='cue')
        p=bind_request([shot],top_p=.9)
        self.assertEqual(p['policy']['sampling_scope'],'output')
        self.assertIsNone(p['policy']['rank_max'])
        self.assertTrue(follows(parse_curve(EXAMPLE),'up'))
        self.assertFalse(follows(parse_curve(EXAMPLE),'down'))
        with patch('clinamen_runtime.c2v_api.execute',return_value={'controls':[]}) as execute:
            clinamen.bind_controls([shot])
            self.assertEqual(execute.call_args.args[0]['direct'],[shot])
    def test_explicit_prefixes(self):
        from clinamen_runtime.c2v_api import bind_request
        s=dict(scene='花瓣开合',style='金线',drawing='边缘金线',motion='展开时金线变细')
        k=dict(s,driver='花瓣张角',parameter='金线宽度')
        rows=[s,dict(k,trend='down'),dict(k,trend='up'),k]
        class Run:
            def complete(self,reqs,key,seed,policy,**options):
                assert options['prompt'](**reqs[1]).endswith('驱动=花瓣张角｜属性=金线宽度｜强度=')
                return [EXAMPLE,'90,80,60,50,10','90,80,60,50,10','0,0,0,0,0']
        result=dict(_trace={},status=dict(routing={}),directions=[
            dict(index=i,style=r['style'],shots=[dict(s)]) for i,r in enumerate(rows)])
        out=bind(Run(),bind_request(rows),result,'identifier')
        self.assertEqual(out['status']['controls']['errors'],[None,None,'trend','format'])
        self.assertEqual(out['directions'][1]['shots'][0]['control']['parameter'],'金线宽度')
    def test_notice_never_changes_eligibility(self):
        import numpy as np
        from clinamen_runtime.c2v_notice import mark
        checks={k:dict(score=.6,veto=k==4) for k in (3,4,5)}
        h=dict(w=[1.]+[0.]*4095,b=0.,threshold=.55,sha256='demo')
        rows=[dict(index=i) for i in checks]
        x=np.zeros((3,4096));x[:2,0]=4
        out=mark(rows,checks,h,x)
        self.assertEqual(out['inspect_indices'],[3])
        self.assertEqual([v['veto'] for v in checks.values()],[False,True,False])
        self.assertEqual([v['score'] for v in checks.values()],[.6,.6,.6])
    def test_transfer_projection(self):
        import numpy as np
        w=dict(w=[1.,-1.]+[0.]*4094,b=0.)
        self.assertAlmostEqual(float(scores(w,np.zeros((1,4096)))[0]),.5)
        with self.assertRaises(ValueError):scores(w,np.full((1,4096),np.nan))
        with self.assertRaises(ValueError):scores(w,np.zeros((1,2048)))
        with tempfile.TemporaryDirectory() as td:
            self.assertIsNone(read_projection(Path(td),'unused','x'))
if __name__=='__main__':unittest.main()
