from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
from motion_text_recover import read_video

VIDEO='/home/ubuntu/upload/video.mp4'
OUT=Path('/home/ubuntu/video_frames_check/segmentation'); OUT.mkdir(parents=True,exist_ok=True)
frames,fps=read_video(VIDEO,960)
start=80; n=60; win=frames[start:start+n]

def align_stack(v,sigma):
    h,w=win[0].shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); center=(n-1)/2
    out=[]
    for j,f in enumerate(win):
        src=cv2.GaussianBlur(f,(0,0),sigma) if sigma else f
        dx=0; dy=-v*(j-center)
        out.append(cv2.remap(src,xx-dx,yy-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    return np.stack(out)

def norm(x):
    lo,hi=np.percentile(x,[1,99]); return np.clip((x-lo)*255/max(hi-lo,1e-6),0,255).astype(np.uint8)

items=[]
for v in [1.85,1.95,2.00,2.05,2.15]:
  for sig in [0,1,2,3,4,6]:
    for sign in [1,-1]:
      st=align_stack(sign*v,sig)
      # median is robust to random dot noise; mean preserves weak density structure.
      med=np.median(st,axis=0); mean=st.mean(axis=0)
      # temporal low/high persistence masks: local density after alignment.
      for typ,img in [('median',med),('mean',mean)]:
        u=norm(img); p=OUT/f'v{sign*v:+.2f}_sig{sig}_{typ}.png'; cv2.imwrite(str(p),u); items.append((p.name,u))
      # variation: aligned layer has lower temporal variance than opposing layer.
      var=st.std(axis=0); p=OUT/f'v{sign*v:+.2f}_sig{sig}_std.png'; cv2.imwrite(str(p),norm(-var)); items.append((p.name,norm(-var)))
# panel only broad blur versions for visual reading
sel=[x for x in items if ('sig2_' in x[0] or 'sig4_' in x[0]) and ('median' in x[0] or 'std' in x[0])]
thumb=[]
for label,u in sel:
    t=cv2.resize(u,(240,144),interpolation=cv2.INTER_AREA); can=np.full((164,240),20,np.uint8);can[:144]=t
    im=Image.fromarray(can).convert('RGB'); ImageDraw.Draw(im).text((2,147),label,fill='white');thumb.append(im)
cols=4; rows=(len(thumb)+cols-1)//cols; sheet=Image.new('RGB',(cols*240,rows*164),'black')
for i,im in enumerate(thumb):sheet.paste(im,((i%cols)*240,(i//cols)*164))
sheet.save(OUT/'panel.png')
print('fps',fps,'frames',len(frames),'window',n,'saved',len(items))
