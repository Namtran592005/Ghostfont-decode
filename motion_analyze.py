import csv
from pathlib import Path
import cv2
import numpy as np

video = '/home/ubuntu/upload/video.mp4'
out = Path('/home/ubuntu/video_frames_check/motion')
out.mkdir(parents=True, exist_ok=True)
cap = cv2.VideoCapture(video)
if not cap.isOpened():
    raise RuntimeError('cannot open video')
prev = None
rows = []
flows = []
idx = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Use a small working image for robust optical-flow statistics.
    gray = cv2.resize(gray, (320, 180), interpolation=cv2.INTER_AREA)
    if prev is not None:
        flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        u = flow[...,0]
        v = flow[...,1]
        mag, ang = cv2.cartToPolar(u, v, angleInDegrees=True)
        valid = mag > 0.15
        if valid.any():
            # Circular mean and dominant signed horizontal/vertical directions.
            uu, vv = u[valid], v[valid]
            mm = mag[valid]
            rows.append({
                'frame': idx,
                'valid_fraction': float(valid.mean()),
                'mean_u': float(uu.mean()),
                'mean_v': float(vv.mean()),
                'mean_mag': float(mm.mean()),
                'median_mag': float(np.median(mm)),
                'p90_mag': float(np.percentile(mm, 90)),
                'right_fraction': float((uu > 0.25).mean()),
                'left_fraction': float((uu < -0.25).mean()),
                'down_fraction': float((vv > 0.25).mean()),
                'up_fraction': float((vv < -0.25).mean()),
            })
            flows.append(flow)
        else:
            rows.append({'frame':idx, 'valid_fraction':0})
    prev = gray
    idx += 1
cap.release()
with (out/'flow_stats.csv').open('w', newline='') as f:
    fields = ['frame','valid_fraction','mean_u','mean_v','mean_mag','median_mag','p90_mag','right_fraction','left_fraction','down_fraction','up_fraction']
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
# Aggregate robustly across time.
if flows:
    A = np.concatenate([f.reshape(-1,2) for f in flows], axis=0)
    mag = np.linalg.norm(A, axis=1)
    keep = mag > 0.15
    A, mag = A[keep], mag[keep]
    print('frames', idx, 'flow_pairs', len(flows), 'vectors', len(A))
    print('u percentiles', np.percentile(A[:,0], [1,10,25,50,75,90,99]))
    print('v percentiles', np.percentile(A[:,1], [1,10,25,50,75,90,99]))
    print('mag percentiles', np.percentile(mag, [1,25,50,75,90,99]))
    # Direction counts for horizontal-dominant motion.
    horiz = np.abs(A[:,0]) > np.abs(A[:,1])
    print('horizontal dominant', horiz.mean(), 'right', (A[horiz,0]>0.25).mean(), 'left', (A[horiz,0]<-0.25).mean())
print('saved', out/'flow_stats.csv')
