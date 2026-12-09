from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

src = Path('/home/ubuntu/video_frames_check/all')
paths = sorted(src.glob('f_*.png'))
raw = [np.asarray(Image.open(p).convert('L'), dtype=np.float32) for p in paths]
arr = np.stack(raw)
# Block-average each frame; block size is chosen to suppress individual noise dots.
for bs in (8, 16, 32):
    h, w = arr.shape[1:]
    hh, ww = h // bs, w // bs
    a = arr[:, :hh*bs, :ww*bs].reshape(len(arr), hh, bs, ww, bs).mean((2,4))
    # Normalize each output from robust global percentiles and enlarge for visual inspection.
    for label, data in [('first', a[0]), ('mid', a[len(a)//2]), ('last', a[-1]), ('temporal_mean', a.mean(0)), ('temporal_std', a.std(0))]:
        lo, hi = np.percentile(data, [1, 99])
        out = np.clip((data-lo)*255/max(hi-lo, 1e-6), 0, 255).astype(np.uint8)
        im = Image.fromarray(out).resize((ww*4, hh*4), Image.Resampling.NEAREST)
        im.save(src / f'block{bs}_{label}.png')
print('saved block-average decodes for block sizes 8, 16, 32')
