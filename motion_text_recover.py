#!/usr/bin/env python3
"""Recover text encoded in oppositely moving dot/noise fields.

For each candidate velocity (vx, vy), every frame is translated by -t*(vx,vy)
so a layer moving at that velocity becomes stationary. Averaging then acts like
long exposure: the aligned layer sharpens while the other layer smears.
"""
import argparse
import csv
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def robust_u8(x):
    x = np.asarray(x, np.float32)
    lo, hi = np.percentile(x, [1, 99])
    if hi <= lo: hi = lo + 1
    return np.clip((x - lo) * 255.0 / (hi - lo), 0, 255).astype(np.uint8)


def exposure(frames, vx, vy):
    h, w = frames[0].shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32)
    acc2 = np.zeros((h, w), np.float32)
    n = len(frames)
    center = (n - 1) / 2.0
    for j, f in enumerate(frames):
        # Align a feature whose per-frame motion is (vx, vy).
        dx = -vx * (j - center)
        dy = -vy * (j - center)
        mapx, mapy = xx - dx, yy - dy
        a = cv2.remap(f, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        acc += a
        acc2 += a * a
    mean = acc / n
    # Slight local contrast enhancement helps binary-dot exposures.
    blur = cv2.GaussianBlur(mean, (0, 0), 1.2)
    detail = mean - blur
    result = mean + 2.0 * detail
    return result


def score(img):
    # Prefer sharp, text-like structure over featureless blurred exposure.
    z = cv2.GaussianBlur(img.astype(np.float32), (0, 0), 0.8)
    gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.sqrt(gx*gx + gy*gy)
    # Suppress isolated salt-and-pepper pixels and favor mid-scale edges.
    mid = z - cv2.GaussianBlur(z, (0, 0), 5)
    return float(np.percentile(grad, 90) + 0.35 * np.std(mid))


def make_contact(items, out_path, cols=5):
    thumbs = []
    font = None
    for label, im in items:
        u = robust_u8(im)
        u = cv2.resize(u, (320, 180), interpolation=cv2.INTER_AREA)
        canvas = np.full((210, 320), 18, np.uint8)
        canvas[:180] = u
        pil = Image.fromarray(canvas).convert('RGB')
        d = ImageDraw.Draw(pil)
        d.text((6, 185), label, fill=(255,255,255), font=font)
        thumbs.append(pil)
    if not thumbs: return
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols*320, rows*210), (0,0,0))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i%cols)*320, (i//cols)*210))
    sheet.save(out_path)


def read_video(path, width):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened(): raise RuntimeError(f'cannot open {path}')
    fps = cap.get(cv2.CAP_PROP_FPS) or 29.97
    frames = []
    while True:
        ok, bgr = cap.read()
        if not ok: break
        h, w = bgr.shape[:2]
        if w != width:
            bgr = cv2.resize(bgr, (width, round(h * width / w)), interpolation=cv2.INTER_AREA)
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32))
    cap.release()
    return frames, fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('-o', '--out', default='motion_recovery')
    ap.add_argument('--width', type=int, default=640)
    ap.add_argument('--seconds', type=float, default=1.5)
    ap.add_argument('--step', type=int, default=5)
    ap.add_argument('--vmax', type=float, default=3.0)
    ap.add_argument('--vstep', type=float, default=0.25)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    frames, fps = read_video(args.video, args.width)
    nwin = max(8, round(args.seconds * fps))
    # The video is primarily vertically moving; include a small horizontal sweep too.
    vals = np.arange(-args.vmax, args.vmax + args.vstep/2, args.vstep)
    velocities = [(0.0, float(v)) for v in vals]
    velocities += [(float(v), 0.0) for v in vals if abs(v) > 1e-9]
    rows = []
    best_items = []
    for start in range(0, max(1, len(frames)-nwin+1), args.step):
        win = frames[start:start+nwin]
        if len(win) < nwin: break
        cand = []
        for vx, vy in velocities:
            img = exposure(win, vx, vy)
            sc = score(img)
            cand.append((sc, vx, vy, img))
        cand.sort(key=lambda x: x[0], reverse=True)
        # Save top candidates for this window, including both polarity views.
        win_dir = out / f'window_{start:04d}_{start+nwin-1:04d}'
        win_dir.mkdir(exist_ok=True)
        for rank, (sc, vx, vy, img) in enumerate(cand[:8]):
            name = f'r{rank:02d}_vx{vx:+.2f}_vy{vy:+.2f}_s{sc:.3f}.png'.replace('+','p').replace('-','m')
            cv2.imwrite(str(win_dir/name), robust_u8(img))
            cv2.imwrite(str(win_dir/(name[:-4]+'_inv.png')), 255-robust_u8(img))
        for sc, vx, vy, img in cand[:3]:
            best_items.append((f't={start/fps:.2f}s v=({vx:+.2f},{vy:+.2f}) score={sc:.2f}', img))
        rows.extend({'start_frame':start, 'start_sec':start/fps, 'vx':vx, 'vy':vy, 'score':sc} for sc,vx,vy,img in cand)
    with (out/'scores.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['start_frame','start_sec','vx','vy','score'])
        w.writeheader(); w.writerows(rows)
    best_items.sort(key=lambda x: float(x[0].split('score=')[-1]), reverse=True)
    make_contact(best_items[:40], out/'top_exposures_contact.png')
    print(f'frames={len(frames)} fps={fps:.3f} window={nwin} candidates={len(velocities)}')
    print('top results:')
    for x in best_items[:12]: print(x[0])
    print('output=', out)

if __name__ == '__main__': main()
