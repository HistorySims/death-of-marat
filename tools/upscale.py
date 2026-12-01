#!/usr/bin/env python3
"""Upscales a painting with Real-ESRGAN (4x), then resizes it to a target height (default 1302 px).

Setup (once, CPU only):
    python3 -m venv upenv
    upenv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision
    upenv/bin/pip install spandrel pillow numpy
    curl -L -o RealESRGAN_x4plus.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth

Run:
    upenv/bin/python tools/upscale.py gemini_output.jpg art/scene_name.jpg RealESRGAN_x4plus.pth 1302

A 1024-wide image takes about a minute on a 4-core CPU.
"""
import sys, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
src, dst, model_path = sys.argv[1], sys.argv[2], sys.argv[3]
target_h = int(sys.argv[4]) if len(sys.argv) > 4 else 1302
torch.set_num_threads(4)
model = ModelLoader().load_from_file(model_path).eval()
s = model.scale
img = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255.0
x = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0)
_, _, H, W = x.shape
tile, pad = 192, 16
out = torch.zeros(1, 3, H * s, W * s)
with torch.no_grad():
    for y0 in range(0, H, tile):
        for x0 in range(0, W, tile):
            y1, x1 = min(y0 + tile, H), min(x0 + tile, W)
            ya, xa, yb, xb = max(y0 - pad, 0), max(x0 - pad, 0), min(y1 + pad, H), min(x1 + pad, W)
            o = model(x[:, :, ya:yb, xa:xb])
            out[:, :, y0*s:y1*s, x0*s:x1*s] = o[:, :, (y0-ya)*s:(y0-ya)*s + (y1-y0)*s, (x0-xa)*s:(x0-xa)*s + (x1-x0)*s]
res = Image.fromarray((out.squeeze(0).permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8))
w = round(res.width * target_h / res.height)
res.resize((w, target_h), Image.LANCZOS).save(dst, quality=90)
print('saved', dst, w, target_h)
