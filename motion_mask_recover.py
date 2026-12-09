#!/usr/bin/env python3
"""Recover a small oppositely-moving text layer while preserving the original background.

The method follows the proposed visual decoding strategy:
1) align a frame stack at candidate vertical velocities;
2) compute temporal stability (low variance = layer moving at that velocity);
3) keep only the compact low-variance pixel mask for the small text layer;
4) replace those pixels with the long-exposure text reconstruction, leaving all
   other pixels from a reference frame unchanged.
"""
import argparse
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from motion_text_recover import read_video, robust_u8


def align_stack(frames, vy, blur_sigma=1.3):
    n=len(frames); h,w=frames[0].shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); c=(n-1)/2
    out=[]
    for j,f in enumerate(frames):
        src=cv2.GaussianBlur(f,(0,0),blur_sigma) if blur_sigma else f
        dy=-vy*(j-c)
        out.append(cv2.remap(src,xx,yy-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    return np.stack(out)


def stability_for(frames, vy):
    st=align_stack(frames,vy,1.3)
    # std after temporal alignment; smooth to suppress isolated dots.
    s=st.std(axis=0).astype(np.float32)
    s=cv2.GaussianBlur(s,(0,0),2.0)
    return s,st


def scan(frames, speeds):
    rows=[]
    for v in speeds:
        s,_=stability_for(frames,float(v))
        roi=s[int(.12*s.shape[0]):int(.88*s.shape[0])]
        # Low-tail stability identifies a layer that has become stationary.
        q=np.percentile(roi,[5,10,15,20,30,50])
        rows.append((float(q[2]),float(v),q,s))
    return sorted(rows,key=lambda x:x[0])


def make_mask(stability, percentile=16, min_y=0.08, max_y=0.92):
    h,w=stability.shape; cut=np.percentile(stability[int(min_y*h):int(max_y*h)],percentile)
    m=(stability<=cut).astype(np.uint8)*255
    # Join neighboring dot islands but preserve pixel-level boundary afterwards.
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,kernel,iterations=2)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
    # Keep components in the central text band; discard tiny isolated islands.
    n,lab,stats,_=cv2.connectedComponentsWithStats(m,8)
    keep=np.zeros_like(m)
    for i in range(1,n):
        x,y,w,h,area=stats[i]
        if area>=20 and h>=5 and y+h>0.15*m.shape[0] and y<0.85*m.shape[0]: keep[lab==i]=255
    # Slightly expand only the detected pixels to avoid clipping dot edges.
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
    return keep,cut


def save(path,a): cv2.imwrite(str(path),a)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('-o','--out',default='mask_recovery')
    ap.add_argument('--width',type=int,default=640); ap.add_argument('--start',type=int,default=60)
    ap.add_argument('--frames',type=int,default=60); ap.add_argument('--vmin',type=float,default=-4)
    ap.add_argument('--vmax',type=float,default=4); ap.add_argument('--vstep',type=float,default=.25)
    ap.add_argument('--mask-percentile',type=float,default=16)
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    allframes,fps=read_video(args.video,args.width); frames=allframes[args.start:args.start+args.frames]
    if len(frames)<8: raise RuntimeError('not enough frames')
    speeds=np.arange(args.vmin,args.vmax+args.vstep/2,args.vstep)
    ranked=scan(frames,speeds)
    print('fps',fps,'frames',len(frames),'range',args.start,'to',args.start+len(frames)-1)
    print('most stable velocities:')
    for r in ranked[:16]: print('v=%+.2f q15=%.3f q10=%.3f q5=%.3f'%(r[1],r[0],r[2][1],r[2][0]))
    # Choose strongest positive and negative stable velocities; user-described two opposite layers.
    pos=next((r for r in ranked if r[1]>0), ranked[0]); neg=next((r for r in ranked if r[1]<0), ranked[1])
    print('selected positive',pos[1],'negative',neg[1])
    # Build masks for each direction and use the smaller connected stable layer as text.
    candidates=[]
    for tag,r in [('pos',pos),('neg',neg)]:
        v=r[1]; s,st=stability_for(frames,v); mask,cut=make_mask(s,args.mask_percentile)
        area=(mask>0).mean();
        # aligned reconstruction: median is robust, mean preserves weak dot density.
        med=np.median(st,axis=0); mean=st.mean(axis=0)
        save(out/f'{tag}_stability.png',robust_u8(255-s)); save(out/f'{tag}_mask.png',mask)
        save(out/f'{tag}_median.png',robust_u8(med)); save(out/f'{tag}_mean.png',robust_u8(mean))
        candidates.append((area,tag,v,s,mask,med,mean))
        print(tag,'velocity',v,'mask_area',area,'threshold',cut)
    # The smaller valid mask is the text candidate; retain both for diagnostics.
    candidates.sort(key=lambda z:z[0])
    area,tag,v,s,mask,text_med,text_mean=candidates[0]
    ref=frames[len(frames)//2]
    # Composite exactly at mask pixels; all outside remains pixel-for-pixel from reference.
    comp=ref.copy(); chosen=(mask>0); comp[chosen]=text_med[chosen]
    comp_mean=ref.copy(); comp_mean[chosen]=text_mean[chosen]
    save(out/'selected_mask.png',mask); save(out/'text_layer_median.png',robust_u8(text_med)); save(out/'text_layer_mean.png',robust_u8(text_mean))
    save(out/'reference_frame.png',robust_u8(ref)); save(out/'composite_median.png',robust_u8(comp)); save(out/'composite_mean.png',robust_u8(comp_mean))
    overlay=cv2.cvtColor(robust_u8(ref),cv2.COLOR_GRAY2BGR); overlay[chosen]=(0,0,255); save(out/'mask_overlay.png',overlay)
    print('selected text candidate',tag,'velocity',v,'area',area,'output',out)

if __name__=='__main__': main()
