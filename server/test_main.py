import base64, io, json, unittest
import cv2
import numpy as np
from PIL import Image, ImageDraw
from main import process
from fastapi import HTTPException

class TestRepair(unittest.TestCase):
    def setUp(self):
        im=Image.new('RGB',(320,200),(110,140,160)); ImageDraw.Draw(im).rectangle((100,90,150,105),fill=(245,245,245)); b=io.BytesIO(); im.save(b,'PNG'); self.raw=b.getvalue()
    def test_repair(self):
        s=[{'width':.08,'points':[[100/319,98/199],[150/319,98/199]]}]
        d=process(self.raw,json.dumps(s),False)
        a=cv2.imdecode(np.frombuffer(base64.b64decode(d['image']),np.uint8),1)
        self.assertEqual(a.shape,(200,320,3)); self.assertLess(int(a[98,125,0]),190)
    def test_enhance(self):
        self.assertEqual(process(self.raw,'[]',True)['width'],320)
    def test_invalid(self):
        with self.assertRaises(HTTPException): process(self.raw,'[{"width":1,"points":[[2,0]]}]',False)
    def test_bad_image(self):
        with self.assertRaises(HTTPException): process(b'bad','[]',True)
