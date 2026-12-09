from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

root=Path('/home/ubuntu/video_frames_check/recovery_pair/window_0080_0124')
files=[root/'r00_speed1p95_score45p26_plus.png',root/'r00_speed1p95_score45p26_minus.png',root/'r00_speed1p95_score45p26_diff.png',root/'r00_speed1p95_score45p26_diff_inv.png']
items=[]
for p in files:
    im=cv2.imread(str(p),cv2.IMREAD_GRAYSCALE).astype(np.float32)
    for sigma in [1.5,3,5,8,12]:
        z=cv2.GaussianBlur(im,(0,0),sigma)
        # Remove broad illumination, then stretch local contrast.
        for mode,x in [('blur',z),('local',z-cv2.GaussianBlur(z,(0,0),20))]:
            lo,hi=np.percentile(x,[1,99]); u=np.clip((x-lo)*255/max(hi-lo,1e-6),0,255).astype(np.uint8)
            out=root/f'{p.stem}_{mode}{sigma:g}.png'; cv2.imwrite(str(out),u)
            items.append((f'{p.stem[:4]} {mode} sig={sigma:g}',u))
thumbs=[]
for label,u in items:
    t=cv2.resize(u,(256,144),interpolation=cv2.INTER_AREA)
    can=np.full((164,256),20,np.uint8); can[:144]=t
    pil=Image.fromarray(can).convert('RGB'); ImageDraw.Draw(pil).text((3,147),label,fill='white'); thumbs.append(pil)
cols=4; rows=(len(thumbs)+cols-1)//cols; sheet=Image.new('RGB',(cols*256,rows*164),'black')
for i,t in enumerate(thumbs): sheet.paste(t,((i%cols)*256,(i//cols)*164))
sheet.save(root/'enhanced_panel.png')
print('saved',len(items),'enhanced images')
