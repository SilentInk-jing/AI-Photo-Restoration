"""Optional local model adapters. Install and verify trusted weights before enabling."""
import os, threading, subprocess, tempfile, logging, importlib.util
from pathlib import Path
import cv2
import numpy as np

LOG=logging.getLogger(__name__)
LOCK=threading.RLock()
CACHE={}
MAX_MODEL_SIDE=1024

def local_file(key):
    value=os.getenv(key,'')
    return Path(value).expanduser().absolute() if value and Path(value).expanduser().is_file() else None

def load_cached(key,path,factory):
    stat=path.stat()
    signature=(str(path),stat.st_size,stat.st_mtime_ns,os.getenv('MODEL_DEVICE','cpu'))
    cached=CACHE.get(key)
    if cached is None or cached[0]!=signature:
        CACHE.pop(key,None)
        cached=(signature,factory(str(path)))
        CACHE[key]=cached
    return cached[1]

def yolo_boxes(image):
    """Return normalized editable rectangles, or None on unavailable/error."""
    path=local_file('YOLO_WEIGHTS')
    if path is None: return None
    try:
        with LOCK:
            from ultralytics import YOLO
            model=load_cached('yolo',path,lambda p: YOLO(p,task='detect'))
            result=model.predict(source=image,imgsz=640,conf=.45,max_det=20,verbose=False,device=os.getenv('MODEL_DEVICE','cpu'))[0]
            if result.boxes is None: return []
            rows=result.boxes.xyxy.detach().cpu().numpy()
            classes=result.boxes.cls.detach().cpu().numpy()
            scores=result.boxes.conf.detach().cpu().numpy()
            h,w=image.shape[:2]; out=[]
            # Never use arbitrary pretrained COCO classes as watermark classes.
            accepted={'watermark','date_stamp','scratch','stain','defect'}
            for coords,cls,confidence in zip(rows,classes,scores):
                name=str(result.names[int(cls)]).lower().strip().replace(' ','_')
                if name not in accepted or not np.isfinite(coords).all(): continue
                x1,y1,x2,y2=np.clip(coords/np.array([w,h,w,h]),0,1)
                if x2<=x1 or y2<=y1 or (x2-x1)*(y2-y1)>.25: continue
                out.append({'kind':'box','width':.01,'points':[[float(x1),float(y1)],[float(x2),float(y2)]],'label':name,'confidence':float(confidence)})
            return out
    except Exception as exc:
        LOG.warning('YOLO unavailable: %s',type(exc).__name__)
        return None

def lama_ready():
    root=os.getenv('LAMA_ROOT',''); model=os.getenv('LAMA_MODEL_DIR',''); py=local_file('LAMA_PYTHON')
    return bool(root and model and py and (Path(root)/'bin/predict.py').is_file() and (Path(model)/'config.yaml').is_file() and (Path(model)/'models/best.ckpt').is_file())

def lama_restore(image,mask):
    """Invoke official LaMa predictor in a separate, locally configured Python environment."""
    if not lama_ready() or max(mask.shape)>MAX_MODEL_SIDE: return None
    try:
        with LOCK,tempfile.TemporaryDirectory(prefix='restore-lama-') as tmp:
            root=Path(os.environ['LAMA_ROOT']).resolve(); model=Path(os.environ['LAMA_MODEL_DIR']).resolve()
            base=Path(tmp); inp=base/'input'; out=base/'output'; inp.mkdir(); out.mkdir()
            if not cv2.imwrite(str(inp/'photo.png'),image) or not cv2.imwrite(str(inp/'photo_mask000.png'),mask): return None
            env=os.environ.copy(); env['PYTHONPATH']=str(root); env['OMP_NUM_THREADS']='2'
            cmd=[str(local_file('LAMA_PYTHON')),str(root/'bin/predict.py'),f'model.path={model}',f'indir={inp}',f'outdir={out}','dataset.img_suffix=.png','dataset.pad_out_to_modulo=8']
            subprocess.run(cmd,cwd=base,env=env,check=True,timeout=120,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            result=cv2.imread(str(out/'photo_mask000.png'),cv2.IMREAD_COLOR)
            if result is None or result.shape!=image.shape: return None
            repaired=image.copy(); repaired[mask>0]=result[mask>0]
            return repaired
    except Exception as exc:
        LOG.warning('LaMa unavailable: %s',type(exc).__name__)
        return None

def face_restore(image):
    path=local_file('GFPGAN_WEIGHTS')
    if path is None or max(image.shape[:2])>MAX_MODEL_SIDE: return None
    try:
        with LOCK:
            from gfpgan import GFPGANer
            import torch
            model=load_cached('gfpgan',path,lambda p:GFPGANer(model_path=p,upscale=1,arch='clean',channel_multiplier=2,bg_upsampler=None,device=torch.device(os.getenv('MODEL_DEVICE','cpu'))))
            _,faces,output=model.enhance(image,has_aligned=False,only_center_face=False,paste_back=True,weight=.5)
            if not faces or output is None or output.shape!=image.shape or output.dtype!=np.uint8: return None
            return output
    except Exception as exc:
        LOG.warning('GFPGAN unavailable: %s',type(exc).__name__)
        return None

def super_resolution(image,scale=2):
    path=local_file('REALESRGAN_WEIGHTS')
    if path is None or scale!=2 or max(image.shape[:2])>MAX_MODEL_SIDE: return None
    try:
        with LOCK:
            import torch
            from basicsr.archs.rrdbnet_arch import RRDBNet
            from realesrgan import RealESRGANer
            def factory(p):
                net=RRDBNet(num_in_ch=3,num_out_ch=3,num_feat=64,num_block=23,num_grow_ch=32,scale=4)
                return RealESRGANer(scale=4,model_path=p,model=net,tile=128,tile_pad=10,pre_pad=10,half=False,device=torch.device(os.getenv('MODEL_DEVICE','cpu')))
            model=load_cached('realesrgan',path,factory)
            output,_=model.enhance(image,outscale=scale)
            h,w=image.shape[:2]
            if output.shape!=(h*scale,w*scale,3) or output.dtype!=np.uint8: return None
            return output
    except Exception as exc:
        LOG.warning('Real-ESRGAN unavailable: %s',type(exc).__name__)
        return None

def configured():
    return {'yolo':local_file('YOLO_WEIGHTS') is not None,'lama':lama_ready(),'gfpgan':local_file('GFPGAN_WEIGHTS') is not None,'realesrgan':local_file('REALESRGAN_WEIGHTS') is not None}


def _module_available(name):
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError, ModuleNotFoundError):
        return False

def model_diagnostics():
    """Report configuration state without loading weights or claiming inference is verified."""
    report = {}
    checks = {
        'yolo': ('YOLO_WEIGHTS', ('ultralytics',)),
        'gfpgan': ('GFPGAN_WEIGHTS', ('gfpgan', 'torch')),
        'realesrgan': ('REALESRGAN_WEIGHTS', ('realesrgan', 'basicsr', 'torch')),
    }
    for name, (env_key, modules) in checks.items():
        path = local_file(env_key)
        if path is None:
            report[name] = {'status': 'not_configured', 'weights_present': False, 'missing_dependencies': []}
            continue
        missing = [module for module in modules if not _module_available(module)]
        report[name] = {
            'status': 'missing_dependencies' if missing else 'configured_unverified',
            'weights_present': True,
            'missing_dependencies': missing,
        }
    lama_paths = {
        'repository': os.getenv('LAMA_ROOT', ''),
        'model_directory': os.getenv('LAMA_MODEL_DIR', ''),
        'python': os.getenv('LAMA_PYTHON', ''),
    }
    if not any(lama_paths.values()):
        report['lama'] = {'status': 'not_configured', 'weights_present': False, 'missing_dependencies': []}
    elif lama_ready():
        report['lama'] = {'status': 'configured_unverified', 'weights_present': True, 'missing_dependencies': []}
    else:
        report['lama'] = {'status': 'incomplete_configuration', 'weights_present': False, 'missing_dependencies': []}
    return {'device': os.getenv('MODEL_DEVICE', 'cpu'), 'models': report,
            'note': 'File and dependency checks only; real checkpoint inference has not been verified.'}
