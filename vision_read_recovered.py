import base64, os, json
from pathlib import Path
import requests

files=[
 Path('/home/ubuntu/video_frames_check/segmentation/text_crop_zoom.png'),
 Path('/home/ubuntu/video_frames_check/recovery_pair/window_0080_0124/r00_speed1p95_score45p26_plus_blur8.png'),
 Path('/home/ubuntu/video_frames_check/recovery_pair/window_0080_0124/r00_speed1p95_score45p26_minus_blur8.png'),
]
content=[{'type':'text','text':('Các ảnh dưới đây là kết quả phơi sáng/chồng nhiều khung hình liên tiếp của một video nhiễu. '
'Bên trong có thể có chữ được tạo bởi các hạt chuyển động theo hướng đối nghịch. Hãy dùng các ảnh như các phiên bản bổ sung, tập trung vào dải ký tự ở giữa. '
'Đọc nguyên văn tất cả chữ nhìn thấy, theo từng dòng. Không dựa vào câu trả lời trước đó và không đoán; nếu một phần không chắc, đánh dấu [không rõ].')}]
for p in files:
    b64=base64.b64encode(p.read_bytes()).decode()
    content.append({'type':'image_url','image_url':{'url':'data:image/png;base64,'+b64,'detail':'high'}})
payload={'model':'gemini-3.1-pro-preview','messages':[{'role':'user','content':content}], 'max_tokens':2000, 'temperature':0, 'reasoning_effort':'low'}
r=requests.post(os.environ['OPENAI_API_BASE'].rstrip('/')+'/chat/completions',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'},json=payload,timeout=180)
print('status',r.status_code); print(r.text)
Path('/home/ubuntu/video_frames_check/vision_read_recovered.json').write_text(r.text,encoding='utf8')
