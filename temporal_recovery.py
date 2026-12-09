from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

src = Path('/home/ubuntu/video_frames_check/all')
paths = sorted(src.glob('f_*.png'))
frames = []
for p in paths:
    im = Image.open(p).convert('L')
    frames.append(np.asarray(im, dtype=np.float32))
arr = np.stack(frames, axis=0)
mean = arr.mean(axis=0)
median = np.median(arr, axis=0)
std = arr.std(axis=0)
# A persistent overlay is emphasized by temporal averaging; temporal variation can expose flicker.
diff = np.abs(arr[1:] - arr[:-1]).mean(axis=0)
for name, data in [('mean', mean), ('median', median), ('std', std), ('diff', diff)]:
    lo, hi = np.percentile(data, [0.5, 99.5])
    out = np.clip((data - lo) * 255.0 / max(hi-lo, 1e-6), 0, 255).astype(np.uint8)
    Image.fromarray(out).save(src / f'{name}_enhanced.png')
    Image.fromarray(255-out).save(src / f'{name}_inverse.png')
print(f'frames={len(paths)} shape={arr.shape[1:]}')
print(f'mean range={mean.min():.2f},{mean.max():.2f} std range={std.min():.2f},{std.max():.2f}')
print('saved mean/median/std/diff enhanced and inverse images')
