"""Compare same-prompt stills and clips locally."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clinamen import review_renders

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='+')
    p.add_argument('--recent',action='append',default=[])
    p.add_argument('--head',choices=('auto','eye02','eye01','eye02-r8'),default='auto')
    p.add_argument('--device',default='cpu')
    p.add_argument('--take',type=int,default=1)
    p.add_argument('--diversity',type=float,default=.5)
    p.add_argument('--layout-limit',type=float,default=.80)
    p.add_argument('--fixed-layout',action='store_true')
    p.add_argument('--trace')
    result=review_renders(**vars(p.parse_args()))
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))

if __name__=='__main__':main()
