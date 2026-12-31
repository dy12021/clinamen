"""Compare multiscale edge placement, independent of absolute foreground colour or lighting."""
import torch
from torch.nn import functional as F
def structure(rgb):
    x=rgb.permute(0,3,1,2).float()/255.
    pieces=[]
    # Isotropic contour strength and two component magnitudes at multiple receptive fields.
    for scale in (2,4,8):
        b=F.avg_pool2d(x,scale,scale)
        dx=F.pad((b[:,:,:,2:]-b[:,:,:,:-2]).square().mean(1,keepdim=True).sqrt(),(1,1,0,0))
        dy=F.pad((b[:,:,2:]-b[:,:,:-2]).square().mean(1,keepdim=True).sqrt(),(0,0,1,1))
        grad=torch.cat([dx,dy],1)
        area=F.adaptive_avg_pool2d(grad,(14,24))
        # Reduce the influence of dense micro-textures and exposure differences.
        z=area.sqrt()
        z=z-z.mean((2,3),keepdim=True)
        pieces.append(F.normalize(z.flatten(1)))
    vec=F.normalize(torch.cat(pieces,dim=1))
    return F.normalize(torch.cat((vec.mean(0),vec.std(0,unbiased=False))),dim=0)
