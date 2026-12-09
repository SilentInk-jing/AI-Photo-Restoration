import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import cv2
import numpy as np
import torch
import neural
from train import Patches, masked_mae, scan
from PIL import Image

class TestNeural(unittest.TestCase):
    @classmethod
    def setUpClass(cls): torch.set_num_threads(2)
    def test_inference_and_preserve(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'active.pt'; torch.save(neural.build_model().state_dict(),p)
            image=np.full((135,200,3),120,np.uint8); mask=np.zeros(image.shape[:2],np.uint8); mask[55:80,85:120]=255
            with patch.object(neural,'get_model',return_value=neural.load_model(p)):
                out,engine=neural.restore(image,mask)
            self.assertEqual(engine,'neural'); self.assertTrue(np.array_equal(out[mask==0],image[mask==0]))
    def test_fallback(self):
        image=np.full((40,40,3),120,np.uint8); mask=np.zeros((40,40),np.uint8); mask[10:20,10:20]=255
        with patch.object(neural,'get_model',return_value=None): self.assertEqual(neural.restore(image,mask)[1],'opencv')
    def test_training_step(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.png'; Image.fromarray(np.random.default_rng(3).integers(0,256,(128,128,3),dtype=np.uint8)).save(p)
            x,y=Patches([p],1,12)[0]; model=neural.build_model(); opt=torch.optim.Adam(model.parameters()); x=x[None]; y=y[None]; loss=masked_mae(model(x),y,x[:,3:4]); loss.backward(); opt.step(); self.assertTrue(torch.isfinite(loss)); self.assertEqual(len(scan(d)),1)
