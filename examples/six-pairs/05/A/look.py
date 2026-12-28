import os,subprocess,sys,math
from pathlib import Path
from PIL import Image
from time import perf_counter
os.chdir(Path(__file__).resolve().parent)
args=list(map(int,sys.argv[1:]))
n=args.pop(0) if args else 720
frames=args or [0,60,120,180,240,299]
p=subprocess.Popen([str(Path('city.exe').resolve()),str(n),str(max(1536,int(n*1.55))),*map(str,frames)],stdout=subprocess.PIPE)
cols=3 if len(frames)%3==0 else 2
q=min(n,520)
out=Image.new('RGB',(cols*q,math.ceil(len(frames)/cols)*q))
for j,fr in enumerate(frames):
    data=p.stdout.read(n*n*3)
    img=Image.frombytes('RGB',(n,n),data)
    img.save(f'see_{fr:03d}.png')
    out.paste(img.resize((q,q),Image.Resampling.LANCZOS),(j%cols*q,j//cols*q))
p.wait()
out.save('sheet.jpg',quality=96,subsampling=0)
