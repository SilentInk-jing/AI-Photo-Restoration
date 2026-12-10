"""Optional local ONNX masked inpainting adapter. No automatic downloads."""
import os, threading
from pathlib import Path
import cv2
import numpy as np

_lock=threading.Lock()
_session=None
_key=None

def get_session():
    global _session,_key
    path=os.getenv('INPAINT_ONNX','')
    if not path: return None
    try:
        p=Path(path); stat=p.stat(); key=(str(p),stat.st_mtime_ns,stat.st_size)
        with _lock:
            if key!=_key:
                import onnxruntime as ort
                options=ort.SessionOptions(); options.intra_op_num_threads=2
                session=ort.InferenceSession(str(p),sess_options=options,providers=['CPUExecutionProvider'])
                inputs={i.name:i for i in session.get_inputs()}
                if set(inputs)!={'image','mask'} or any(i.type!='tensor(float)' for i in inputs.values()): return None
                _session=session; _key=key
            return _session
    except Exception:
        return None

def restore_onnx(image,mask):
    session=get_session()
    if session is None: return None
    try:
        h,w=mask.shape
        if max(h,w)>1024: return None
        # Contract: dynamic NCHW float32 RGB [0,1], binary mask [0,1],
        # output RGB NCHW [0,1]. Spatial dimensions padded to multiples of 8.
        ph=(-h)%8; pw=(-w)%8
        rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB).astype(np.float32)/255
        x=np.pad(rgb,((0,ph),(0,pw),(0,0)),mode='edge')
        m=np.pad((mask>0).astype(np.float32),((0,ph),(0,pw)))
        x=x*(1-m[...,None])
        y=session.run(None,{'image':np.ascontiguousarray(x.transpose(2,0,1)[None]),'mask':np.ascontiguousarray(m[None,None])})[0]
        if y.shape!=(1,3,h+ph,w+pw) or not np.isfinite(y).all(): return None
        repaired=cv2.cvtColor(np.rint(np.clip(y[0,:,:h,:w].transpose(1,2,0),0,1)*255).astype(np.uint8),cv2.COLOR_RGB2BGR)
        out=image.copy(); out[mask>0]=repaired[mask>0]
        return out
    except Exception:
        return None
