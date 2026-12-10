"""Small residual U-Net for masked photo restoration; optional, CPU compatible."""
import os, threading
from pathlib import Path
import cv2
import numpy as np

MODEL_PATH = Path(os.environ.get('MODEL_PATH', str(Path(__file__).parent / 'models' / 'active.pt')))
_lock = threading.Lock()
_model = None
_version = None


def build_model():
    import torch
    from torch import nn
    def block(a,b):
        return nn.Sequential(nn.Conv2d(a,b,3,padding=1),nn.ReLU(),nn.Conv2d(b,b,3,padding=1),nn.ReLU())
    class Net(nn.Module):
        def __init__(self):
            super().__init__(); self.a=block(4,16); self.b=block(16,32); self.c=block(32,64); self.d=block(96,32); self.e=block(48,16); self.out=nn.Conv2d(16,3,1)
        def forward(self,x):
            import torch.nn.functional as F
            a=self.a(x); b=self.b(F.max_pool2d(a,2)); c=self.c(F.max_pool2d(b,2))
            d=self.d(torch.cat([F.interpolate(c,size=b.shape[-2:],mode='bilinear',align_corners=False),b],1))
            e=self.e(torch.cat([F.interpolate(d,size=a.shape[-2:],mode='bilinear',align_corners=False),a],1))
            return (x[:,:3]+0.5*torch.tanh(self.out(e))).clamp(0,1)
    return Net()


def load_model(path, device='cpu'):
    import torch
    model=build_model().to(device)
    model.load_state_dict(torch.load(path,map_location=device,weights_only=True)); return model.eval()


def predict_patch(model, rgb, mask, device='cpu'):
    import torch
    x=np.concatenate([rgb.astype(np.float32)/255,(mask>0).astype(np.float32)[...,None]],axis=2)
    with torch.inference_mode():
        y=model(torch.from_numpy(x.transpose(2,0,1).copy()).unsqueeze(0).to(device))[0].cpu().numpy().transpose(1,2,0)
    return np.clip(np.round(y*255),0,255).astype(np.uint8)


def get_model():
    global _model,_version
    with _lock:
        try:
            stat=MODEL_PATH.stat(); version=(stat.st_mtime_ns,stat.st_size,stat.st_ino)
            if version!=_version:
                import torch
                torch.set_num_threads(max(1,int(os.getenv('TORCH_THREADS','2'))))
                _model=load_model(MODEL_PATH); _version=version
            return _model
        except FileNotFoundError:
            _model=None; _version=None
            return None
        except Exception:
            return _model


def restore(image,mask,engine='auto'):
    baseline=cv2.inpaint(image,mask,3,cv2.INPAINT_TELEA)
    if engine=='classic': return baseline,'opencv'
    model=get_model()
    if model is None: return baseline,'opencv'
    try:
        # Match training patch scale; tile with context and average overlap.
        rgb=cv2.cvtColor(baseline,cv2.COLOR_BGR2RGB); h,w=mask.shape
        total=np.zeros((h,w,3),np.float32); count=np.zeros((h,w),np.float32)
        tile=128; step=96
        for y in range(0,h,step):
            for x in range(0,w,step):
                y0=max(0,y-16); x0=max(0,x-16); y1=min(h,y+step+16); x1=min(w,x+step+16)
                m=mask[y0:y1,x0:x1]; p=rgb[y0:y1,x0:x1]
                if not m.any(): continue
                ph,pw=m.shape; pad=((0,max(0,tile-ph)),(0,max(0,tile-pw)))
                pp=np.pad(p,(*pad,(0,0)),mode='edge'); mm=np.pad(m,pad,mode='constant')
                pred=predict_patch(model,pp,mm)[:ph,:pw]
                wy=np.minimum(np.arange(ph)+1,np.arange(ph,0,-1)).clip(1,16); wx=np.minimum(np.arange(pw)+1,np.arange(pw,0,-1)).clip(1,16)
                weight=(wy[:,None]*wx[None,:]).astype(np.float32)
                total[y0:y1,x0:x1]+=pred*weight[...,None]; count[y0:y1,x0:x1]+=weight
        select=(mask>0)&(count>0); rgb[select]=np.rint(total[select]/count[select,None]).clip(0,255).astype(np.uint8)
        return cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),'neural'
    except Exception:
        return baseline,'opencv'
