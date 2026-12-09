from pathlib import Path
import cv2, numpy as np
from motion_mask_recover import align_stack, robust_u8
from motion_text_recover import read_video

out=Path('/home/ubuntu/video_frames_check/ocr_variants');out.mkdir(parents=True,exist_ok=True)
frames,fps=read_video('/home/ubuntu/upload/video.mp4',960); start=60; win=frames[start:start+60]
st=align_stack(win,-2.0,1.0)
med=np.median(st,axis=0).astype(np.float32)
# Stable text pixels have lower variance under the text velocity.
var=st.std(axis=0); var=cv2.GaussianBlur(var,(0,0),1.5)
# Use a central region, but retain full width and enough vertical context.
h,w=var.shape; yy0,yy1=int(.12*h),int(.88*h)
for q in [3,5,7,9,11,13,16,19,22,26,30]:
    cut=np.percentile(var[yy0:yy1],q)
    m=(var<=cut).astype(np.uint8)*255
    for close_w in [3,5,7,9,13]:
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close_w,close_w))
        z=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k,iterations=1)
        z=cv2.morphologyEx(z,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
        # Keep medium/large components; text components are in the central 80%.
        n,lab,stats,_=cv2.connectedComponentsWithStats(z,8); keep=np.zeros_like(z)
        for i in range(1,n):
            x,y,ww,hh,a=stats[i]
            if a>=25 and 0.08*w<x<0.92*w and y<.9*h and y+hh>.1*h: keep[lab==i]=255
        keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
        name=f'mask_q{q:02d}_close{close_w:02d}.png'; cv2.imwrite(str(out/name),keep)
# Different reconstructions, local contrast, and masks.
lo,hi=np.percentile(med,[1,99]); recon=np.clip((med-lo)*255/max(hi-lo,1e-6),0,255).astype(np.uint8)
for sig in [0,1,2,3,5,8]:
    if sig:
        x=cv2.GaussianBlur(recon,(0,0),sig)
    else:x=recon
    cv2.imwrite(str(out/f'recon_blur{sig}.png'),x)
    cv2.imwrite(str(out/f'recon_blur{sig}_inv.png'),255-x)
print('generated masks',len(list(out.glob('mask_*.png'))),'and reconstructions')
