import base64, json
from pathlib import Path
import requests

root = Path('/home/ubuntu/video_frames_check/all')
paths = [root / f'f_{i:03d}.png' for i in [1, 6, 11, 16, 21, 26, 31, 36, 41, 46, 51, 56, 62]]
content = [{
    'type': 'text',
    'text': ('Đây là các khung hình liên tiếp được lấy từ cùng một video. Hãy kiểm tra thật kỹ xem có một dòng chữ nào được mã hóa hoặc ẩn trong hình ảnh nhiễu không. '
             'Không được suy đoán hay dựa vào câu trả lời trước đó. Nếu không thể đọc chắc chắn, hãy nói rõ là không xác định được; nếu đọc được, chỉ trả về nguyên văn dòng chữ.')
}]
for p in paths:
    b64 = base64.b64encode(p.read_bytes()).decode('ascii')
    content.append({'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{b64}'}})
payload = {'model':'gpt-5-mini','messages':[{'role':'user','content':content}], 'max_completion_tokens':500, 'temperature':0, 'reasoning':{'effort':'minimal'}}
r = requests.post(
    __import__('os').environ['OPENAI_API_BASE'].rstrip('/') + '/chat/completions',
    headers={'Authorization': 'Bearer ' + __import__('os').environ['OPENAI_API_KEY'], 'Content-Type':'application/json'},
    json=payload, timeout=120)
print('status', r.status_code)
print(r.text)
(root / 'vision_review_result.json').write_text(r.text, encoding='utf-8')
