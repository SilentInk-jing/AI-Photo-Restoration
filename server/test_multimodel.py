import io, json, unittest, os, tempfile
from unittest.mock import patch
import numpy as np
from PIL import Image
from fastapi import HTTPException
from main import process
import multimodel

class TestMultiModel(unittest.TestCase):
    def setUp(self):
        b=io.BytesIO(); Image.new('RGB',(100,80),(120,120,120)).save(b,'PNG'); self.raw=b.getvalue()
        self.box=json.dumps([{'kind':'box','width':.01,'points':[[.1,.1],[.2,.2]]}])
    def test_lama_and_pipeline(self):
        def upscale(im,scale): return np.repeat(np.repeat(im,scale,0),scale,1)
        with patch('multimodel.lama_restore',side_effect=lambda im,mask:im.copy()) as lama,patch('multimodel.face_restore',side_effect=lambda im:im.copy()),patch('multimodel.super_resolution',side_effect=upscale):
            r=process(self.raw,self.box,False,'lama',True,2)
        self.assertEqual(r['stages'],['lama','gfpgan','realesrgan_x2'])
        self.assertEqual((r['width'],r['height']),(200,160))
        mask=lama.call_args.args[1]
        self.assertEqual(int(mask[10,15]),255)
        self.assertEqual(int(mask[60,70]),0)
    def test_unavailable_explicit(self):
        with patch('multimodel.super_resolution',return_value=None):
            with self.assertRaises(HTTPException) as ctx: process(self.raw,'[]',False,'auto',False,2)
        self.assertEqual(ctx.exception.status_code,503)
    def test_partial_fallback(self):
        with patch('multimodel.lama_restore',return_value=None),patch('main.restore_onnx',return_value=None),patch('neural.get_model',return_value=None),patch('multimodel.face_restore',return_value=None):
            r=process(self.raw,self.box,False,'lama',True,1)
        self.assertEqual(r['stages'],['opencv'])
        self.assertIn('lama_unavailable',r['warnings'])
        self.assertIn('gfpgan_unavailable_or_no_face',r['warnings'])
    def test_bad_box(self):
        with self.assertRaises(HTTPException): process(self.raw,'[{"kind":"box","width":0.01,"points":[[0.5,0.5],[0.2,0.2]]}]',False)
    def test_no_config(self):
        with patch('multimodel.local_file',return_value=None):
            self.assertIsNone(multimodel.yolo_boxes(np.zeros((30,30,3),np.uint8)))
            self.assertIsNone(multimodel.face_restore(np.zeros((30,30,3),np.uint8)))


    def test_diagnostics_unconfigured(self):
        with patch.dict(os.environ, {}, clear=True):
            report=multimodel.model_diagnostics()
        self.assertEqual(report['models']['yolo']['status'],'not_configured')
        self.assertEqual(report['models']['lama']['status'],'not_configured')
        self.assertIn('not been verified',report['note'])

    def test_diagnostics_distinguishes_missing_dependencies(self):
        with tempfile.NamedTemporaryFile(suffix='.pt') as weights:
            with patch.dict(os.environ, {'YOLO_WEIGHTS':weights.name}, clear=True), patch('multimodel._module_available',return_value=False):
                report=multimodel.model_diagnostics()
        self.assertEqual(report['models']['yolo']['status'],'missing_dependencies')
        self.assertEqual(report['models']['yolo']['missing_dependencies'],['ultralytics'])

    def test_diagnostics_never_claims_verified(self):
        with tempfile.NamedTemporaryFile(suffix='.pt') as weights:
            with patch.dict(os.environ, {'YOLO_WEIGHTS':weights.name}, clear=True), patch('multimodel._module_available',return_value=True):
                report=multimodel.model_diagnostics()
        self.assertEqual(report['models']['yolo']['status'],'configured_unverified')
