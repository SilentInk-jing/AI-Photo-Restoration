import io, unittest
from unittest.mock import patch
import cv2
import numpy as np
from PIL import Image
from detect import suggest
from main import process, decode_image
from advanced import restore_onnx

class TestV3(unittest.TestCase):
    def test_blank(self):
        self.assertEqual(suggest(np.full((200,300,3),128,np.uint8)),[])
    def test_scratch_proposals(self):
        im=np.full((200,300,3),110,np.uint8)
        cv2.line(im,(30,70),(220,70),(255,255,255),2)
        strokes=suggest(im)
        self.assertGreater(len(strokes),0)
        self.assertLessEqual(len(strokes),20)
        self.assertTrue(all(0<=v<=1 for s in strokes for p in s['points'] for v in p))
    def test_advanced_fallback(self):
        im=Image.new('RGB',(120,120),(110,110,110)); b=io.BytesIO(); im.save(b,'PNG')
        with patch('main.restore_onnx',return_value=None),patch('neural.get_model',return_value=None):
            r=process(b.getvalue(),'[{"width":0.05,"points":[[0.3,0.3]]}]',False,'advanced')
        self.assertEqual(r['engine'],'opencv')
    def test_no_session(self):
        with patch('advanced.get_session',return_value=None):
            self.assertIsNone(restore_onnx(np.zeros((40,40,3),np.uint8),np.zeros((40,40),np.uint8)))
    def test_onnx_preserves_unmasked(self):
        class Session:
            def run(self,_,inputs):
                return [np.ones_like(inputs['image'])]
        im=np.zeros((41,43,3),np.uint8); mask=np.zeros((41,43),np.uint8); mask[4:10,4:10]=255
        with patch('advanced.get_session',return_value=Session()):
            out=restore_onnx(im,mask)
        self.assertTrue(np.array_equal(out[mask==0],im[mask==0]))
        self.assertTrue(np.all(out[mask>0]==255))
