"""Conservative scratch proposals, not a trained watermark detector."""
import cv2
import numpy as np

def suggest(image):
    h,w=image.shape[:2]
    if min(h,w)<32: return []
    scale=min(1,900/max(h,w))
    gray=cv2.cvtColor(cv2.resize(image,(max(1,round(w*scale)),max(1,round(h*scale))),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    hh,ww=gray.shape
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    residual=cv2.max(cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,kernel),cv2.morphologyEx(gray,cv2.MORPH_BLACKHAT,kernel))
    edges=cv2.threshold(residual,34,255,cv2.THRESH_BINARY)[1]
    lines=cv2.HoughLinesP(edges,1,np.pi/180,threshold=24,minLineLength=max(18,min(hh,ww)//12),maxLineGap=4)
    if lines is None: return []
    candidates=[]
    for x1,y1,x2,y2 in lines[:,0]:
        length=float(np.hypot(x2-x1,y2-y1))
        if length<=0 or length>max(ww,hh)*.85: continue
        candidates.append((length,(int(x1),int(y1),int(x2),int(y2))))
    proposals=[]; centers=[]
    for length,(x1,y1,x2,y2) in sorted(candidates,reverse=True):
        center=((x1+x2)/2,(y1+y2)/2)
        if any(np.hypot(center[0]-a,center[1]-b)<12 for a,b in centers): continue
        # Keep proposed strokes thin; all proposals require manual review.
        proposals.append({'width':min(.03,7/ww),'points':[[x1/max(1,ww-1),y1/max(1,hh-1)],[x2/max(1,ww-1),y2/max(1,hh-1)]]})
        centers.append(center)
        if len(proposals)>=20: break
    return proposals
