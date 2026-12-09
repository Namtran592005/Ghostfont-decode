#!/usr/bin/env python3
from pathlib import Path
import argparse, csv
import cv2
import numpy as np
from PIL import Image, ImageDraw
from motion_text_recover import read_video, exposure, robust_u8


def normalize_pair(a, b):
    both = np.concatenate([a.ravel(), b.ravel()])
    lo, hi = np.percentile(both, [1, 99])
    scale = max(hi-lo, 1e-6)
    return (a-lo)*255/scale, (b-lo)*255/scale


def enhance(x):
    x = x.astype(np.float32)
    base = cv2.GaussianBlur(x, (0,0), 2.0)
    hi = x - base
    # Make broad text strokes visible while suppressing isolated dots.
    sm = cv2.GaussianBlur(hi, (0,0), 1.0)
    return sm


def score(x):
    x = cv2.GaussianBlur(x.astype(np.float32), (0,0), 1.0)
    gx = cv2.Sobel(x, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(x, cv2.CV_32F, 0, 1, ksize=3)
    e = np.sqrt(gx*gx+gy*gy)
    # Text generally occupies a compact band; score mid-scale energy.
    return float(np.percentile(e, 97) + 0.5*np.std(x))


def save_scaled(x, path, invert=False):
    u = robust_u8(x)
    if invert: u = 255-u
    cv2.imwrite(str(path), u)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('-o','--out',default='pair_recovery')
    ap.add_argument('--width',type=int,default=640); ap.add_argument('--seconds',type=float,default=1.5)
    ap.add_argument('--step',type=int,default=3); ap.add_argument('--vmin',type=float,default=0.5)
    ap.add_argument('--vmax',type=float,default=3.0); ap.add_argument('--vstep',type=float,default=0.05)
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    frames,fps=read_video(args.video,args.width); nwin=max(8,round(args.seconds*fps))
    speeds=np.arange(args.vmin,args.vmax+args.vstep/2,args.vstep)
    records=[]; top=[]
    for start in range(0,len(frames)-nwin+1,args.step):
        win=frames[start:start+nwin]; cand=[]
        for v in speeds:
            plus=exposure(win,0,float(v)); minus=exposure(win,0,float(-v))
            p,m=normalize_pair(plus,minus)
            d=enhance(p-m); ad=np.abs(d)
            # Signed alternatives: one polarity may be text, the other background.
            sc=score(ad)
            cand.append((sc,float(v),d,p,m))
        cand.sort(key=lambda x:x[0],reverse=True)
        wdir=out/f'window_{start:04d}_{start+nwin-1:04d}'; wdir.mkdir(exist_ok=True)
        for rank,(sc,v,d,p,m) in enumerate(cand[:6]):
            stem=f'r{rank:02d}_speed{v:.2f}_score{sc:.2f}'.replace('.','p')
            save_scaled(d,wdir/(stem+'_diff.png')); save_scaled(-d,wdir/(stem+'_diff_inv.png'))
            save_scaled(p,wdir/(stem+'_plus.png')); save_scaled(m,wdir/(stem+'_minus.png'))
            top.append((sc,start,v,d))
        for sc,v,d,p,m in cand:
            records.append({'start_frame':start,'start_sec':start/fps,'speed':v,'score':sc})
    with (out/'scores.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['start_frame','start_sec','speed','score']); w.writeheader(); w.writerows(records)
    top.sort(key=lambda x:x[0],reverse=True)
    # Contact sheet of difference images and their inverse.
    ims=[]
    for sc,start,v,d in top[:40]:
        for label,x in [('diff',d),('inv',-d)]:
            u=robust_u8(x); u=cv2.resize(u,(320,180),interpolation=cv2.INTER_AREA)
            can=np.full((205,320),18,np.uint8); can[:180]=u
            im=Image.fromarray(can).convert('RGB'); ImageDraw.Draw(im).text((4,184),f't={start/fps:.2f}s speed={v:.2f} {label} s={sc:.1f}',fill='white'); ims.append(im)
    cols=4; rows=(len(ims)+cols-1)//cols; sheet=Image.new('RGB',(cols*320,rows*205),'black')
    for i,im in enumerate(ims): sheet.paste(im,((i%cols)*320,(i//cols)*205))
    sheet.save(out/'pair_diff_contact.png')
    print(f'frames={len(frames)} fps={fps:.3f} window={nwin} speeds={len(speeds)}')
    for sc,start,v,d in top[:15]: print(f't={start/fps:.2f}s speed={v:.2f} score={sc:.2f}')
    print('output=',out)

if __name__=='__main__': main()
