"""Offline training from authorized CLEAN originals. No production uploads are collected."""
import argparse, hashlib, json, os, random, tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps
import torch
from torch.utils.data import Dataset, DataLoader
from neural import build_model, load_model, MODEL_PATH

SIZE=128

def scan(root):
    unique={}
    for p in sorted(Path(root).rglob('*')):
        if not p.is_file() or p.suffix.lower() not in ('.jpg','.jpeg','.png','.webp'): continue
        try:
            with Image.open(p) as im:
                im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((256,256)); key=hashlib.sha256(im.tobytes()+str(im.size).encode()).hexdigest()
            unique.setdefault(key,p)
        except (OSError,ValueError): continue
    return unique

class Patches(Dataset):
    def __init__(self,files,repeats,seed): self.files=list(files); self.repeats=repeats; self.seed=seed
    def __len__(self): return len(self.files)*self.repeats
    def __getitem__(self,i):
        rng=random.Random(self.seed+i); p=self.files[i//self.repeats]
        with Image.open(p) as im:
            im=ImageOps.exif_transpose(im).convert('RGB'); w,h=im.size
            scale=max(SIZE/min(w,h),min(1,512/max(w,h))); im=im.resize((max(SIZE,round(w*scale)),max(SIZE,round(h*scale))),Image.Resampling.LANCZOS)
            x=rng.randint(0,im.width-SIZE); y=rng.randint(0,im.height-SIZE); clean=np.array(im.crop((x,y,x+SIZE,y+SIZE)))
        mask=np.zeros((SIZE,SIZE),np.uint8)
        for _ in range(rng.randint(1,4)):
            x,y=rng.randrange(SIZE),rng.randrange(SIZE); kind=rng.randrange(3)
            if kind==0: cv2.line(mask,(x,y),(rng.randrange(SIZE),rng.randrange(SIZE)),255,rng.randint(1,7))
            elif kind==1: cv2.ellipse(mask,(x,y),(rng.randint(2,12),rng.randint(2,8)),rng.randrange(180),0,360,255,-1)
            else: cv2.putText(mask,rng.choice(['1988','DATE','2001.05','1999']),(x,y),cv2.FONT_HERSHEY_SIMPLEX,rng.uniform(.3,.7),255,rng.randint(1,2),cv2.LINE_8)
        if not mask.any(): mask[60:65,60:65]=255
        damaged=clean.copy(); damaged[mask>0]=rng.randrange(256); base=cv2.inpaint(damaged,mask,3,cv2.INPAINT_TELEA)
        inp=np.concatenate([base.astype(np.float32)/255,(mask>0).astype(np.float32)[...,None]],axis=-1)
        return torch.from_numpy(inp.transpose(2,0,1).copy()),torch.from_numpy(clean.transpose(2,0,1).copy()).float()/255

def masked_mae(pred,target,mask): return ((pred-target).abs()*mask).sum()/(mask.sum()*3).clamp_min(1)

@torch.inference_mode()
def score(model,loader,device):
    if model is not None: model.eval()
    total=0.; pixels=0.
    for x,y in loader:
        x,y=x.to(device),y.to(device); mask=x[:,3:4]; pred=x[:,:3] if model is None else model(x)
        total+=float(((pred-y).abs()*mask).sum()); pixels+=float(mask.sum()*3)
    return total/max(1,pixels)

def main():
    a=argparse.ArgumentParser(); a.add_argument('--train',default='data/train'); a.add_argument('--val',default='data/val'); a.add_argument('--epochs',type=int,default=8); a.add_argument('--batch',type=int,default=8); a.add_argument('--device',default='cpu'); a.add_argument('--threads',type=int,default=2); a.add_argument('--min-improvement',type=float,default=.02); a.add_argument('--seed',type=int,default=42); args=a.parse_args()
    if args.epochs<1 or args.batch<1 or not 0<args.min_improvement<1: a.error('invalid settings')
    tr,va=scan(args.train),scan(args.val)
    if len(tr)<20 or len(va)<10: a.error('至少需要20张独立训练原图及10张验证原图；建议更多')
    if tr.keys() & va.keys(): a.error('训练与验证集存在重复照片')
    torch.manual_seed(args.seed); torch.set_num_threads(args.threads); device=args.device
    active=MODEL_PATH; active.parent.mkdir(parents=True,exist_ok=True)
    val=DataLoader(Patches(va.values(),4,123456),batch_size=args.batch,shuffle=False)
    old=load_model(active,device) if active.exists() else None
    baseline=score(None,val,device); previous=score(old,val,device) if old is not None else baseline
    model=load_model(active,device) if old is not None else build_model().to(device); opt=torch.optim.Adam(model.parameters(),lr=0.001)
    best=float('inf'); state=None
    for e in range(args.epochs):
        train=DataLoader(Patches(tr.values(),4,args.seed+e*100000),batch_size=args.batch,shuffle=True)
        model.train()
        for x,y in train:
            x,y=x.to(device),y.to(device); opt.zero_grad(); loss=masked_mae(model(x),y,x[:,3:4]); loss.backward(); opt.step()
        metric=score(model,val,device); print(f'epoch={e+1} val_mae={metric:.6f}',flush=True)
        if metric<best: best=metric; state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
    promoted=best < min(baseline,previous)*(1-args.min_improvement)
    report={'train_images':len(tr),'validation_images':len(va),'opencv_mae':baseline,'previous_mae':previous,'candidate_mae':best,'promoted':promoted}
    if promoted:
        with tempfile.NamedTemporaryFile(dir=active.parent,suffix='.pt',delete=False) as f: temp=Path(f.name)
        try:
            torch.save(state,temp)
            if active.exists():
                import shutil
                shutil.copy2(active,active.parent/'previous.pt')
            os.replace(temp,active)
        finally: temp.unlink(missing_ok=True)
    (active.parent/'last_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,ensure_ascii=False),flush=True)

if __name__=='__main__': main()
