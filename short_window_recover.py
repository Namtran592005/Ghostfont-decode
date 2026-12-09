#!/usr/bin/env python3
"""Short-window motion-mask decoder for oppositely moving text/noise.

Only a handful of frames are used per exposure, spaced by --stride source
frames, so the non-text layer does not smear across a long time interval.
"""
import argparse, csv
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
from motion_text_recover import read_video, robust_u8


def align(frames, vy):
    n=len(frames); h,w=frames[0].shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); c=(n-1)/2
    out=[]
    for j,f in enumerate(frames):
        dy=-vy*(j-c)
        out.append(cv2.remap(f,xx,yy-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    return np.stack(out)


def stable_mask(st, q=10):
    s=cv2.GaussianBlur(st.std(axis=0).astype(np.float32),(0,0),1.2)
    h,w=s.shape; cut=np.percentile(s[int(.08*h):int(.92*h)],q)
    m=(s<=cut).astype(np.uint8)*255
    # Join the dot cloud but retain separated glyphs.
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
    n,lab,stats,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros_like(m)
    for i in range(1,n):
        x,y,ww,hh,a=stats[i]
        if a>=10 and hh>=4 and y<.9*h and y+hh>.1*h: keep[lab==i]=255
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
    return s,keep,cut


def textness(mask):
    h,w=mask.shape; a=(mask>0); area=a.mean()
    n,lab,stats,_=cv2.connectedComponentsWithStats(mask,8)
    comps=[]
    for x,y,ww,hh,aa in stats[1:]:
        if aa>10: comps.append((x,y,ww,hh,aa))
    if not comps: return -999,area,0
    xs=np.array([x+ww/2 for x,y,ww,hh,aa in comps]); ys=np.array([y+hh/2 for x,y,ww,hh,aa in comps])
    spread=(xs.max()-xs.min())/w if len(xs)>1 else 0
    # Two-line text creates components spread across x and two y clusters.
    ymed=np.median(ys); two=(np.sum(ys<ymed-0.08*h)>0 and np.sum(ys>ymed+0.08*h)>0)
    score=3.0*(0.02<area<0.25)+1.5*(len(comps)>=5)+1.2*spread+1.5*two-2*abs(area-0.10)
    return score,area,len(comps)


def save(p,x): cv2.imwrite(str(p),x)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('-o','--out',default='short_recovery')
    ap.add_argument('--width',type=int,default=640); ap.add_argument('--stride',type=int,default=2)
    ap.add_argument('--count',type=int,default=7); ap.add_argument('--start-step',type=int,default=3)
    ap.add_argument('--vmax',type=float,default=8); ap.add_argument('--vstep',type=float,default=.25)
    ap.add_argument('--q',type=float,default=10)
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    allframes,fps=read_video(args.video,args.width); last=len(allframes)-(args.count-1)*args.stride
    vals=np.arange(-args.vmax,args.vmax+args.vstep/2,args.vstep)
    rows=[]; best=[]
    for start in range(0,max(1,last),args.start_step):
        ids=[start+j*args.stride for j in range(args.count)]
        if ids[-1]>=len(allframes): break
        win=[allframes[i] for i in ids]; ref=win[len(win)//2]
        local=[]
        for v in vals:
            if abs(v)<.01: continue
            st=align(win,float(v)); s,m,cut=stable_mask(st,args.q)
            ts,area,ncomp=textness(m)
            # Low variance is primary; compact text-like geometry breaks ties.
            central=s[int(.1*s.shape[0]):int(.9*s.shape[0])]
            stability=float(np.percentile(central,12))
            score=ts - 0.015*stability
            med=np.median(st,axis=0)
            local.append((score,float(v),area,ncomp,s,m,med,stability))
        local.sort(reverse=True,key=lambda z:z[0])
        for rank,(sc,v,area,ncomp,s,m,med,stab) in enumerate(local[:2]):
            best.append((sc,start,v,area,ncomp,m,med,ref,stab))
        rows.extend({'start_frame':start,'start_sec':start/fps,'stride':args.stride,'count':args.count,'velocity_per_sample':v,'score':sc,'mask_area':area,'components':ncomp,'stability':stab} for sc,v,area,ncomp,s,m,med,stab in local)
    best.sort(reverse=True,key=lambda z:z[0])
    # Keep only diverse windows among top candidates.
    chosen=[]
    for item in best:
        if all(abs(item[1]-x[1])>=args.count*args.stride//2 or abs(item[2]-x[2])>.5 for x in chosen): chosen.append(item)
        if len(chosen)>=24: break
    for rank,(sc,start,v,area,ncomp,m,med,ref,stab) in enumerate(chosen):
        d=out/f'rank_{rank:02d}_start_{start:03d}_v_{v:+.2f}'.replace('+','p').replace('-','m'); d.mkdir(exist_ok=True)
        save(d/'mask.png',m)
        save(d/'reference.png',robust_u8(ref)); save(d/'text_median.png',robust_u8(med))
        comp=ref.copy(); comp[m>0]=med[m>0]; save(d/'composite.png',robust_u8(comp))
        ov=cv2.cvtColor(robust_u8(ref),cv2.COLOR_GRAY2BGR); ov[m>0]=(0,0,255); save(d/'overlay.png',ov)
    with (out/'scores.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['start_frame','start_sec','stride','count','velocity_per_sample','score','mask_area','components','stability']);w.writeheader();w.writerows(rows)
    ims=[]
    for rank,start,v,area,ncomp,m,med,ref,stab in chosen:
        u=robust_u8(med); u=cv2.resize(u,(240,135),interpolation=cv2.INTER_AREA); can=np.full((158,240),15,np.uint8);can[:135]=u
        im=Image.fromarray(can).convert('RGB');ImageDraw.Draw(im).text((2,139),f'#{chosen.index((rank,start,v,area,ncomp,m,med,ref,stab)) if False else ""} t={start/fps:.2f}s v={v:+.2f}',fill='white');ims.append(im)
    cols=4; rowsn=(len(ims)+cols-1)//cols; sheet=Image.new('RGB',(cols*240,rowsn*158),'black')
    for i,im in enumerate(ims):sheet.paste(im,((i%cols)*240,(i//cols)*158))
    sheet.save(out/'top_medians.png')
    print('fps',fps,'source_frames',len(allframes),'stride',args.stride,'count',args.count,'windows',len(range(0,max(1,last),args.start_step)))
    for rank,start,v,area,ncomp,m,med,ref,stab in chosen[:15]: print(f'start={start} t={start/fps:.2f}s v={v:+.2f} score={rank:.2f} area={area:.3f} components={ncomp}')
    print('output',out)

if __name__=='__main__':main()
