"""Command line entry for local creators and coding agents."""
import argparse
import json
import sys
from pathlib import Path
from .job import start,choose,handoff,dump,load_job

def arguments():
    parser=argparse.ArgumentParser(description='Clinamen · 从一句文案、已选画风或分镜到可核验的代码动画')
    sub=parser.add_subparsers(dest='command',required=True)
    a=sub.add_parser('start',help='创建工程，默认让本地模型抽画风和配色')
    a.add_argument('job')
    g=a.add_mutually_exclusive_group(required=True)
    g.add_argument('--brief',help='短文案')
    g.add_argument('--brief-file',type=Path,help='UTF-8 原文')
    a.add_argument('--beat',dest='beats',action='append',help='按顺序重复，首项就是第一镜')
    g=a.add_mutually_exclusive_group()
    g.add_argument('--plan',help='已有的 Clinamen JSON，不再抽取')
    g.add_argument('--provided-style',help='用户已指定或已选定的画风，直接交给创作端')
    a.add_argument('--choose',dest='choice',type=int,help='原始 index，不是排名')
    for key in ('fps','width','height'):
        a.add_argument('--'+key,type=int,default=argparse.SUPPRESS)
    a.add_argument('--seconds',type=float)
    a.add_argument('-n',type=int,default=argparse.SUPPRESS)
    a.add_argument('--staging',action='store_true',default=argparse.SUPPRESS,help='draw staging and camera motion')
    a.add_argument('--frame-mode',default=argparse.SUPPRESS,choices=['auto','off','required'])
    a.add_argument('--abstraction',default=argparse.SUPPRESS,choices=['auto','impression02','structure01','original'])
    for key in ('style','avoid','cue','seed','rank_min','rank_max','temperature','randomness','top_p','sampling','sampling_scope','adapter','judge'):
        ty=int if key in ('rank_min','rank_max','seed') else float if key in ('temperature','randomness','top_p') else str
        a.add_argument('--'+key.replace('_','-'),type=ty,default=argparse.SUPPRESS)
    a=sub.add_parser('choose',help='编辑前按 index 选择另一方向')
    a.add_argument('job');a.add_argument('index',type=int)
    for key,help_ in {'handoff':'给 API 的纯数据制作说明','lint':'检查参数和原始曲线','proof':'检查实拍像素和可重放性',
                      'still':'导出单帧','render':'检查并输出 MP4，无音频时为无声'}.items():
        a=sub.add_parser(key,help=help_)
        a.add_argument('job')
        if key=='still':a.add_argument('--frame',type=int,required=True)
        if key in ('proof','render'):a.add_argument('--sample-width',type=int,default=864)
        if key=='render':
            a.add_argument('--audio',type=Path,help='可选，已授权的本地完整混音')
            a.add_argument('--name',default='film.mp4',help='工程内输出的 MP4 文件名')
    a=sub.add_parser('material',help='导出分片表面的配色、形状、动作和已确认的检查条件')
    a.add_argument('job')
    a.add_argument('--out',type=Path,help='另存为新 JSON 文件，默认输出到标准输出')
    a=sub.add_parser('packet',help='准备文本接口的任务，或包含本机对照图的返修请求。不联网')
    a.add_argument('job')
    a.add_argument('--provider',choices=('neutral','responses','messages'),default='neutral')
    a.add_argument('--model',default='')
    a.add_argument('--phase',choices=('motion','plan','draw','critic','sheet','full'),default='full')
    a.add_argument('--study',type=Path,help='已复核的主体运动和空间约束')
    a.add_argument('--geometry',choices=('sheets','bones','native'),action='append',help='绘制阶段按需传面、关节路径或只用原生 Canvas')
    a.add_argument('--layout',type=Path,help='绘制阶段读取上一步的方案回复')
    a.add_argument('--limit',type=int,default=12288)
    a.add_argument('--review',action='store_true',help='附本版绘制代码与检查结果')
    a.add_argument('--text-only',action='store_true',help='不嵌入图片，仅将数值送入返修请求')
    a.add_argument('--feedback',default='',help='具体可见的偏差，作为资料给创作模型')
    a.add_argument('--out',type=Path,help='写入一个新的本地 JSON，不带此参数则输出到标准输出')
    a=sub.add_parser('stage',help='读取模型回答到独立目录，校验结构，不执行代码')
    a.add_argument('job');a.add_argument('response',type=Path)
    a.add_argument('--layout',type=Path)
    a.add_argument('--draw-only',action='store_true',help='只接纳绘制代码并保留已有分镜')
    a.add_argument('--sheet',action='store_true',help='用纯数据方案制作活动的分片表面，不向源码插入文本')
    a=sub.add_parser('accept',help='采用已审阅代码，备份上一版，不执行代码')
    a.add_argument('job');a.add_argument('candidate')
    return parser

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
    args=vars(arguments().parse_args())
    job=Path(args.pop('job')).expanduser().resolve()
    command=args.pop('command')
    try:
        if command=='start':
            file=args.pop('brief_file')
            if file:args['brief']=file.read_text('utf-8-sig')
            if args['plan'] is None and args['provided_style'] is None:
                args.setdefault('n',4)
            out=start(job,**args)
        elif command=='choose':out=choose(job,args['index'])
        elif command=='handoff':out=handoff(job)
        elif command in ('packet','material'):
            from .bridge import packet
            from .sheet import material
            dest=args.pop('out')
            out=material(job) if command=='material' else packet(job,**args)
            if dest:
                with dest.open('x',encoding='utf-8') as fp:fp.write(dump(out)+'\n')
                out=dict(saved=str(dest.resolve()),sent=False)
        elif command=='stage':
            from .bridge import stage
            out=stage(job,**args)
        elif command=='accept':
            from .bridge import accept
            out=accept(job,**args)
        elif command=='lint':
            spec=load_job(job)
            out=dict(ok=True,shots=len(spec['shots']),frames=spec['frames'])
        else:
            from .render import run
            out=run(job,command,**args)
        print(dump(out))
    except (KeyError,TypeError,ValueError,RuntimeError,OSError,ImportError,AttributeError,OverflowError) as err:
        print(dump(dict(ok=False,error=str(err),job=str(job))),file=sys.stderr)
        sys.exit(2)
