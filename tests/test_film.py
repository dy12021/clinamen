"""Contracts for the optional director workflow. No GPU, credentials, or network required."""
from pathlib import Path
import unittest, tempfile, json, sys, shutil, base64
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/clinamen/scripts'))
from clinamen_film import job,bridge,translation
sys.path.pop(0)

def direction(index=8,scenes=('A',)):
    return dict(index=index,style='raw style',shots=[
        dict(scene=x,drawing='part',motion='change',end='end',
             control=dict(driver='motion',parameter='depth',percent=[0,0,33,67,100]))
        for x in scenes])

def edit(folder):
    spec=job.read(folder/'film.json')
    spec['title']='Study'
    spec['look'].update(surface='paper',signature='short strokes',palette={'test':'#223344'})
    for q in spec['shots']:
        q.update(camera='a',construction='b',action='c',carry='d')
        if q['control']:q['control'].update(range=[3,42],unit='px',trend='up')
        else:q.update(unbound='physical hinge')
    job.save(folder/'film.json',spec)
    return spec

class Director(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'临时 测绘'
    def new(self,**kw):
        return job.start(self.path,'short brief',plan=direction(),width=480,height=270,**kw)
    def test_short(self):
        with patch.object(job,'backend') as back:
            back.return_value.generate.return_value=direction()
            r=job.start(self.path,'user words',beats=['A','B'],n=4,top_p=.91)
            req=back.return_value.generate.call_args
            self.assertEqual(req.args,('A',))
            self.assertEqual(req.kwargs['shots'],['B'])
            self.assertTrue(req.kwargs['controls'])
            self.assertNotIn('cue',req.kwargs)
            self.assertEqual(req.kwargs['top_p'],.91)
            self.assertEqual(r['chosen'],8)
        self.assertEqual(job.read(self.path/'brief.json')['brief'],'user words')
    def test_no_gpu(self):
        with patch.object(job,'backend',side_effect=AssertionError):
            job.start(self.path,'short',provided_style='specified',beats=['A','B'])
            self.assertIsNone(edit(self.path)['shots'][0]['control'])
            self.assertEqual(job.load_job(self.path)['shots'][1]['scene'],'B')
    def test_choose(self):
        job.start(self.path,'word',plan={'directions':[direction(2),direction(5)]})
        self.assertEqual(job.choose(self.path,5)['chosen'],5)
        edit(self.path)
        with self.assertRaises(ValueError):job.choose(self.path,2)
        with self.assertRaises(ValueError):self.new()
    def test_source(self):
        self.new()
        edit(self.path)
        (self.path/'selected.json').write_text('{}',encoding='utf8')
        with self.assertRaises(ValueError):job.load_job(self.path)
        with self.assertRaises(ValueError):bridge.packet(self.path)
    def test_inputs(self):
        for kw in ({'width':91},{'fps':0},{'seconds':-1},{'seconds':.001},{'top_p':.7},{'beats':['X']},{'provided_style':'x'}):
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                job.start(self.path,'word',plan=direction(),**kw)
        for row in ([direction(9),direction(9)],[],[{'index':6,'style':'x','shots':[{}]}]):
            with self.assertRaises(ValueError):job.raw_plan({'directions':row})
    def test_no_direction(self):
        with patch.object(job,'backend') as back:
            back.return_value.generate.return_value={'directions':[]}
            with self.assertRaisesRegex(ValueError,'默认画风'):job.start(self.path,'only text')
        self.assertFalse((self.path/'scene.js').exists())
    def test_lock_and_probe(self):
        self.new(seconds=7)
        spec=edit(self.path)
        self.assertEqual(job.load_job(self.path)['frames'],210)
        for path,value in [
            ('frames',211),('width',512),('shots.0.scene','else'),
            ('shots.0.probe.box',[.9,.9,.2,.2]),('shots.0.probe.metric','color'),
            ('shots.0.control.range',[3,3]),('shots.0.control.percent',[10,20,30,40,50]),
            ('shots.0.control.trend','down'),('shots.0.milestones',[{'expect':'x'}])]:
            try_spec=json.loads(json.dumps(spec))
            parts=path.split('.');d=try_spec
            for k in parts[:-1]:d=d[int(k) if k.isdigit() else k]
            d[parts[-1]]=value
            with self.subTest(k=path),self.assertRaises(ValueError):job.load_job(self.path,try_spec)
    def test_custom_control(self):
        self.new()
        s=edit(self.path)
        c=s['shots'][0]['control']
        c.update(origin='agent',percent=[100,90,50,0,0],trend='down')
        with self.assertRaises(ValueError):job.load_job(self.path,s)
        c['reason']='reversed physical quantity'
        self.assertEqual(job.load_job(self.path,s)['shots'][0]['control'],c)
    def test_unsafe_paths(self):
        self.path.mkdir()
        with self.assertRaises(ValueError):job.safe_file(self.path,'../external')
        with self.assertRaises(ValueError):job.safe_file(self.path,'..')
        dest=self.path/'file';dest.write_bytes(b'abc')
        try:(self.path/'hardlink').hardlink_to(dest)
        except OSError:return
        with self.assertRaises(ValueError):job.safe_file(self.path,'hardlink')
    def test_neutral_packet(self):
        self.new()
        raw=bridge.packet(self.path)
        self.assertNotIn('short brief',raw['instructions'])
        self.assertIn('short brief',raw['text'])
        self.assertNotIn('model-trace',raw['text'])
        self.assertFalse(raw['images'])
        for k in ['motion','plan','full']:
            msg=bridge.packet(self.path,phase=k)
            if k=='motion':self.assertNotIn('raw style',msg['text'])
        with self.assertRaises(ValueError):bridge.packet(self.path,provider='messages')
        with self.assertRaises(ValueError):bridge.packet(self.path,phase='draw')
    def test_story_guard(self):
        selected=direction(1,['桌面上只留一封信','玻璃被风吹开，信被吹走'])
        selected['shots'][0]['motion']='玻璃被风吹开'
        r=translation.build_notes(selected)
        self.assertEqual(r[0]['review'][0]['shared_with_later'],['玻璃被风吹开'])
        self.assertEqual(len(r[1]['review']),1)
        hints=translation.source_hints('const x=f.bind(0); C.hinges(a,b,z); C.hinges(a,b,z); x();')
        self.assertGreaterEqual(len(hints),4)
    def test_packet_scope(self):
        self.new()
        spec=edit(self.path)
        self.assertIn('driver',bridge.packet(self.path,phase='draw')['text'])
        v=bridge.packet(self.path,provider='responses',model='local-1')
        self.assertIn('instructions',v);self.assertFalse(v['store'])
        self.assertEqual(v['input'][0]['content'][0]['type'],'input_text')
        v=bridge.packet(self.path,provider='messages',model='local-2',limit=1660)
        self.assertIn('system',v);self.assertEqual(v['max_tokens'],1660)
        p=self.path/'layout.json';job.save(p,spec)
        self.assertNotIn('C.hinges(',bridge.packet(self.path,phase='draw',layout=p,geometry=['native'])['instructions'])
    def test_network_payloads_and_stage(self):
        self.new()
        original=(self.path/'scene.js').read_bytes()
        draft=dict(title='Valid',look=dict(signature='ink',surface='wet',palette=dict(k='#000088')),
            shots=[dict(camera='fixed',construction='fixed',action='act',carry='out',
                        control=dict(unit='px',range=[2,30]))])
        value='<<<FILM.JSON>>>\n'+job.dump(draft)+'\n<<<SCENE.JS>>>\nfunction draw(g,f){ throw Error("must not run") }\n<<<END>>>'
        for obj in [dict(output_text=value),dict(output=[dict(type='message',content=[dict(type='output_text',text=value)])]),
                    dict(content=[dict(type='text',text=value)])]:
            reply=self.path/'reply.json'
            job.save(reply,obj)
            result=bridge.stage(self.path,reply)
            self.assertEqual((self.path/'scene.js').read_bytes(),original)
        token=result['candidate']
        accepted=bridge.accept(self.path,token)
        self.assertEqual((Path(accepted['previous'])/'scene.js').read_bytes(),original)
        self.assertIn('must not run',(self.path/'scene.js').read_text('utf8'))
        with self.assertRaises(ValueError):bridge.accept(self.path,token)
        for bad in [value[:-9],dict(status='incomplete',output_text=value),dict(stop_reason='max_tokens',content=[])]:
            with self.assertRaises(ValueError):bridge.receive(bad)
    def test_review_integrity(self):
        self.new()
        spec=edit(self.path)
        root=self.path/'review';root.mkdir()
        (self.path/'index.html').write_bytes(b'html')
        for k in ('frames.jpg','style.jpg'):(root/k).write_bytes(k.encode())
        checks=dict(pass_checks=False,errors=['bad link'],warnings=[],scale=1,shots=[],
            hash=job.digest(b'html'),project_key=bridge.project_key(self.path),
            images={k:job.digest(k) for k in ('frames.jpg','style.jpg')})
        job.save(root/'checks.json',checks)
        a=bridge.packet(self.path,phase='critic')
        self.assertNotIn('prior',json.loads(a['text']))
        self.assertEqual(len(a['images']),2)
        a=bridge.packet(self.path,review=True,provider='messages',model='x')
        self.assertEqual([c['type'] for c in a['messages'][0]['content']],['image','image','text'])
        b=bridge.packet(self.path,review=True,provider='responses',model='x')
        self.assertEqual([c['type'] for c in b['input'][0]['content']],['input_text','input_image','input_image'])
        self.assertFalse(bridge.packet(self.path,review=True,text_only=True)['images'])
        (root/'style.jpg').write_bytes(b'different')
        with self.assertRaises(ValueError):bridge.packet(self.path,review=True)
        (self.path/'scene.js').write_bytes(b'different')
        with self.assertRaises(ValueError):bridge.packet(self.path,review=True,text_only=True)
    def test_isolated_stage(self):
        self.new()
        spec=edit(self.path)
        reply=self.path/'code.txt'
        reply.write_text('function draw(g,f){}',encoding='utf8')
        out=bridge.stage(self.path,reply,draw_only=True)
        (Path(out['path'])/'scene.js').write_bytes(b'different code')
        with self.assertRaises(ValueError):bridge.accept(self.path,out['candidate'])
        reply.write_text('function draw(g,f){ /* </script> */ }',encoding='utf8')
        with self.assertRaises(ValueError):bridge.stage(self.path,reply,draw_only=True)

    def test_sheet_inputs(self):
        from clinamen_film.sheet import check_sheet
        p=dict(geometry='strip',count=8,start=0,end=1,support=False,effect='length',
               marks=[dict(kind='polygon',points=[[0,.75],[.41,.05],[1,.75]],color='accent',copies=3)])
        self.assertTrue(check_sheet(p))
        self.assertEqual(p['marks'][0]['kind'],'path')
        for k,v in [('count',-1),('start',True),('geometry','outside'),('support','yes'),('effect','eval'),
                ('marks',[dict(kind='path',d='M0 0 alert()',color='light')]),
                ('marks',[dict(kind='ellipse',color='ground',x=0,y=-.6,w=1,h=1)]),
                ('marks',[dict(kind='line',color='edge',copies=550,x=0,y=0,w=1,h=1)])]:
            with self.subTest(k=k),self.assertRaises(ValueError):check_sheet({**p,k:v})
    def test_sheet_propose(self):
        from clinamen_film import propose
        self.new()
        style={'title':'moving surface','surface':'paper','signature':'ink',
              'palette':{k:'#347162' for k in ('front','ground','accent','light','edge','reverse')},
              'shots':[dict(geometry='radial',count=11,support=True,start=0,end=1,effect='light',
                 action='open',carry='complete',marks=[dict(kind='ellipse',color='accent',x=.5,y=.5,w=.3,h=.3)],
                 verify={'kind':'islands','count':1,'at':.8})]}
        calls=[]
        def send(**request):
            calls.append(json.loads(request['text']))
            self.assertFalse(request['images'])
            return 'shared hinge' if len(calls)==1 else style
        result=propose(self.path,send,mode='sheet')
        self.assertEqual(calls[1]['geometry_review'],'shared hinge')
        self.assertNotIn('style',calls[0])
        self.assertEqual((Path(result['path'])/'scene.js').read_text('utf8'),(job.BASE/'sheet.js').read_text('utf8'))
        bridge.accept(self.path,result['candidate'])
        q=job.load_job(self.path)['shots'][0]
        self.assertEqual(q['probe']['pattern'],style['shots'][0]['verify'])
        self.assertTrue(q['probe']['contained'])
    def make_reviewed_surface(self):
        from clinamen_film.sheet import translate
        self.new()
        surface=dict(title='a',surface='b',signature='c',notes=['private-notes'],
            palette={k:'#347162' for k in ('front','ground','accent','light','edge','reverse')},
            shots=[dict(geometry='strip',count=9,support=False,start=0,end=1,effect='depth',
                action='open',carry='hold',marks=[dict(kind='polygon',color='accent',copies=3,points=[[0,1],[.5,0],[1,1]])],
                verify=dict(kind='crests',count=3,at=.8),
                milestones=[dict(at=.12,box=[.1,.1,.3,.4],metric='color',key='accent',max=.01,expect='hidden')])])
        spec,src=translate(self.path,surface)
        self.assertEqual(surface['shots'][0]['marks'][0]['kind'],'polygon')
        job.save(self.path/'film.json',spec)
        (self.path/'scene.js').write_text(src,encoding='utf8')
        return spec,surface
    def test_material_roundtrip(self):
        from clinamen_film import material
        from clinamen_film.sheet import translate
        spec,description=self.make_reviewed_surface()
        other=Path(self.temp.name)/'replay'
        job.start(other,'short brief',plan=direction(),width=480,height=270)
        self.assertEqual(translate(other,material(self.path))[0],spec)
        with self.assertRaises(ValueError):material(self.make_free_project())
    def make_free_project(self):
        target=Path(self.temp.name)/'free'
        job.start(target,'free',provided_style='paper')
        edit(target)
        return target
    def test_repaint_scope(self):
        from clinamen_film import material
        spec,_=self.make_reviewed_surface()
        with patch.object(bridge,'failed_draw',return_value='invalid path'):
            req=bridge.packet(self.path,phase='sheet',review=True)
        expected=material(self.path)
        expected.pop('notes')
        self.assertEqual(json.loads(req['text'])['prior'],expected)
        self.assertNotIn('private-notes',req['text'])
    def test_repaint_protects_checks(self):
        from clinamen_film.sheet import translate
        spec,description=self.make_reviewed_surface()
        shot=description['shots'][0]
        shot.pop('verify')
        shot.pop('milestones')
        description.pop('notes')
        self.assertEqual(translate(self.path,description)[0],spec)
        for key,v in [('verify',dict(kind='crests',count=6,at=.8)),('milestones',[])]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                translate(self.path,{**description,'shots':[{**shot,key:v}]})
    def test_free_repair_protects_checks(self):
        spec,_=self.make_reviewed_surface()
        q=spec['shots'][0]
        probe={k:q['probe'][k] for k in ('at','metric','box')}
        def attempt(changes):
            obj={'shots':[{'probe':dict(probe),**changes}]}
            return bridge.assemble(self.path,obj,'function draw(g,f){}')[0]
        self.assertEqual(attempt({}),spec)
        for change in [dict(milestones=[]),dict(probe={**probe,'contained':False}),
            dict(probe={**probe,'pattern':dict(kind='crests',count=6,at=.8)})]:
            with self.subTest(change=change),self.assertRaises(ValueError):attempt(change)
    def test_split_propose(self):
        from clinamen_film import propose
        self.new()
        src='function draw(g,f){/* no execution */}'
        replies=iter(['opening geometry',dict(title='x',look=dict(surface='s',signature='p',palette={'w':'#113344'}),
            shots=[dict(camera='a',construction='b',action='c',carry='d',control=dict(range=[2,5],unit='px'))]),src])
        result=propose(self.path,lambda **r:next(replies))
        self.assertEqual(result['steps'],['motion','plan','draw'])
        self.assertEqual((Path(result['path'])/'scene.js').read_text('utf8').strip(),src)
        self.assertNotEqual((self.path/'scene.js').read_text('utf8').strip(),src)
    def test_expected_frames(self):
        self.new()
        spec=edit(self.path)
        before=spec['shots'][0]
        before['milestones']=[dict(at=.3,box=[.1,0,.5,.6],expect='x',metric='color',key='test',min=.01)]
        self.assertTrue(job.load_job(self.path,spec))
        before['probe']['pattern']={'kind':'islands','count':0,'at':.5}
        with self.assertRaises(ValueError):job.load_job(self.path,spec)
    def test_concurrent_edit(self):
        from clinamen_film import propose
        self.new()
        def overwritten(**kw):
            (self.path/'scene.js').write_text('local change',encoding='utf8')
            return 'plan'
        with self.assertRaisesRegex(ValueError,'工程在等待回复时变更'):
            propose(self.path,overwritten)
        self.assertEqual((self.path/'scene.js').read_text('utf8'),'local change')

if __name__=='__main__':unittest.main()
