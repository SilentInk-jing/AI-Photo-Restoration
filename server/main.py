import base64, io, json, math
import cv2
from neural import restore, get_model
from detect import suggest
from advanced import restore_onnx, get_session
import multimodel
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

app = FastAPI(title='Photo Restoration API', version='3.0.0-alpha.2')
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 24_000_000
MAX_SIDE = 2000

@app.get('/health')
def health():
    return {'ok': True, 'neural_ready': get_model() is not None, 'advanced_available': get_session() is not None, 'version':'3.0.0-alpha.2','models_configured':multimodel.configured(),'model_diagnostics':multimodel.model_diagnostics()}

def decode_image(raw):
    if len(raw)>MAX_BYTES: raise HTTPException(413,'照片不能超过 8 MB')
    try:
        with Image.open(io.BytesIO(raw)) as original:
            if original.format not in ('JPEG','PNG','WEBP'): raise HTTPException(415,'仅支持 JPG、PNG、WEBP')
            if original.width*original.height > MAX_PIXELS: raise HTTPException(413,'图片像素过大')
            im = ImageOps.exif_transpose(original).convert('RGB')
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
            image = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):
        raise HTTPException(400, '无法读取图片')
    return image

@app.post('/detect')
async def detect(image: UploadFile=File(...)):
    try:
        raw=await image.read(MAX_BYTES+1)
    finally:
        await image.close()
    def run():
        im=decode_image(raw)
        boxes=multimodel.yolo_boxes(im)
        if boxes is not None: return {'strokes':boxes,'detector':'yolo','review_required':True}
        return {'strokes':suggest(im),'detector':'opencv_heuristic','review_required':True}
    return await run_in_threadpool(run)

def process(raw: bytes, strokes_json: str, enhance: bool, engine: str = 'auto', face_restore: bool = False, upscale: int = 1):
    if engine not in ('auto','classic','advanced','lama'): raise HTTPException(400, '无效修复模式')
    if upscale not in (1,2): raise HTTPException(400,'无效放大倍数')
    if len(raw) > MAX_BYTES: raise HTTPException(413, '照片不能超过 8 MB')
    if len(strokes_json) > 1_000_000: raise HTTPException(413, '笔画数据过大')
    try:
        strokes = json.loads(strokes_json)
        if not isinstance(strokes, list) or len(strokes)>120: raise ValueError()
        if not strokes and not enhance and not face_restore and upscale==1: raise ValueError()
        point_count = 0
        for s in strokes:
            if not isinstance(s,dict): raise ValueError()
            width = float(s['width'])
            points = s['points']
            if not math.isfinite(width) or not 0 < width <= 1 or not isinstance(points,list) or not 1 <= len(points) <= 1500: raise ValueError()
            kind=s.get('kind','brush')
            if kind not in ('brush','box'): raise ValueError()
            if kind=='box' and len(points)!=2: raise ValueError()
            point_count += len(points)
            if point_count > 20000: raise ValueError()
            for p in points:
                if not isinstance(p,list) or len(p)!=2 or not all(isinstance(v,(int,float)) and math.isfinite(v) and 0<=v<=1 for v in p): raise ValueError()
            if kind=='box' and not (points[0][0]<points[1][0] and points[0][1]<points[1][1]): raise ValueError()
    except (ValueError, TypeError, KeyError, OverflowError):
        raise HTTPException(400,'无效的涂抹区域')
    image=decode_image(raw)
    h,w=image.shape[:2]
    mask=np.zeros((h,w), np.uint8)
    for s in strokes:
        thickness=max(1,round(float(s['width'])*w))
        pts=[(round(p[0]*(w-1)),round(p[1]*(h-1))) for p in s['points']]
        if s.get('kind')=='box':
            cv2.rectangle(mask,pts[0],pts[1],255,-1); continue
        for p in pts: cv2.circle(mask,p,max(1,thickness//2),255,-1)
        for a,b in zip(pts,pts[1:]): cv2.line(mask,a,b,255,thickness)
    if np.count_nonzero(mask)>mask.size*0.45: raise HTTPException(400,'涂抹范围过大，请缩小区域')
    used='enhance_only'; stages=[]; warnings=[]
    if np.any(mask):
        advanced=multimodel.lama_restore(image,mask) if engine=='lama' else None
        if advanced is not None: image,used=advanced,'lama'
        else:
            if engine=='lama': warnings.append('lama_unavailable')
            advanced=restore_onnx(image,mask) if engine in ('advanced','lama') else None
            if advanced is not None: image,used=advanced,'onnx'
            else:
                if engine=='advanced': warnings.append('onnx_unavailable')
                image,used=restore(image,mask,'classic' if engine=='classic' else 'auto')
        stages.append(used)
    if enhance:
        image=cv2.fastNlMeansDenoisingColored(image,None,3,3,7,21)
        lab=cv2.cvtColor(image,cv2.COLOR_BGR2LAB)
        l,a,b=cv2.split(lab)
        boosted=cv2.createCLAHE(clipLimit=1.5,tileGridSize=(8,8)).apply(l)
        l=cv2.addWeighted(l,.65,boosted,.35,0)
        image=cv2.cvtColor(cv2.merge((l,a,b)),cv2.COLOR_LAB2BGR)
        stages.append('enhancement')
    if face_restore:
        out=multimodel.face_restore(image)
        if out is None: warnings.append('gfpgan_unavailable_or_no_face')
        else: image=out; stages.append('gfpgan')
    if upscale==2:
        out=multimodel.super_resolution(image,2)
        if out is None: warnings.append('realesrgan_unavailable')
        else: image=out; stages.append('realesrgan_x2')
    if not stages: raise HTTPException(503, '所选模型不可用，或未检测到可修复人脸')
    h,w=image.shape[:2]
    ok,out=cv2.imencode('.jpg',image,[cv2.IMWRITE_JPEG_QUALITY,92])
    if not ok: raise HTTPException(500,'图片编码失败')
    return {'image':base64.b64encode(out.tobytes()).decode('ascii'),'width':w,'height':h,'engine':used if np.any(mask) or stages[0]=='enhancement' else stages[0],'stages':stages,'warnings':warnings}

@app.post('/repair')
async def repair(image: UploadFile=File(...), strokes: str=Form('[]'), enhance: bool=Form(False), engine: str=Form('auto'), face_restore: bool=Form(False), upscale: int=Form(1)):
    try:
        raw=await image.read(MAX_BYTES+1)
    finally:
        await image.close()
    return await run_in_threadpool(process,raw,strokes,enhance,engine,face_restore,upscale)
