"""Route a short request to the idea, prompt and text preference adapters."""
import argparse,json
from clinamen_runtime.vibe import production

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--domain',required=True,choices=['video','coding','code2video'])
    p.add_argument('--topic',required=True)
    p.add_argument('--out',required=True)
    p.add_argument('--seed',type=int)
    p.add_argument('-n',type=int,default=4)
    args=p.parse_args()
    output=production(args.domain,args.topic,args.out,args.seed,args.n)
    print(json.dumps(output,ensure_ascii=False))

if __name__=='__main__':main()
