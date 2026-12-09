from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
from motion_text_recover import read_video, exposure, robust_u8

video='/home/ubuntu/upload/video.mp4'; out=Path('/home/ubuntu/video_frames_check/vector_scan'); out.mkdir(parents=True,exist_ok=True)
frames,fps=read_video(video,320); n=45; start=60; win=frames[start:start+n]

def score(img):
    # Text is expected in the central horizontal band; score mid-scale structure there.
    h,w=img.shape; roi=img[int(.25*h):int(.75*h),int(.05*w):int(.95*w)]
    z=cv2.GaussianBlur(roi.astype(np.float32),(0,0),1.2)
    hp=z-cv2.GaussianBlur(z,(0,0),6)
    gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)
    # Favor horizontal text strokes and penalize long diagonal streak energy.
    e=np.sqrt(gx*gx+gy*gy)
    return float(np.percentile(np.abs(hp),97)+0.35*np.std(hp)+0.1*np.percentile(e,90))

def save(img,p): cv2.imwrite(str(p),robust_u8(img))
vals=np.arange(-3,3.001,.25); results=[]
for vx in vals:
  for vy in vals:
    img=exposure(win,float(vx),float(vy)); results.append((score(img),float(vx),float(vy),img))
results.sort(reverse=True,key=lambda x:x[0]); print('top')
for i,(s,vx,vy,img) in enumerate(results[:30]):
  stem=f'r{i:02d}_vx{vx:+.2f}_vy{vy:+.2f}_s{s:.3f}'.replace('+','p').replace('-','m').replace('.','p')
  save(img,out/(stem+'.png')); save(255-img,out/(stem+'_inv.png')); print(i,s,vx,vy)
# contact sheet of top
ims=[]
for s,vx,vy,img in results[:30]:
 u=robust_u8(img);u=cv2.resize(u,(240,180),interpolation=cv2.INTER_AREA); can=np.full((200,240),18,np.uint8);can[:180]=u
 im=Image.fromarray(can).convert('RGB');ImageDraw.Draw(im).text((2,183),f'v=({vx:+.2f},{vy:+.2f}) s={s:.1f}',fill='white');ims.append(im)
cols=5;rows=(len(ims)+cols-1)//cols; sheet=Image.new('RGB',(cols*240,rows*200),'black')
for i,im in enumerate(ims):sheet.paste(im,((i%cols)*240,(i//cols)*200))
sheet.save(out/'top_contact.png')
