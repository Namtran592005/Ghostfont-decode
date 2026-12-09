# Ghostfont decode

Repository lưu video Ghost Font, mã nguồn giải mã bằng chuyển động theo thời gian và các ảnh phục hồi cho kết quả **HELLO HUMAN**.

## Kết quả

Dùng 7 frame, cách nhau 2 frame, bắt đầu tại frame 132 (khoảng 4,41 giây). Lớp chữ được căn chỉnh với vận tốc `+4.00` pixel cho mỗi bước lấy mẫu. Ảnh rõ nhất nằm trong `assets/decoded/text_median.png`.

## Chạy công cụ

Cài dependency:

```bash
pip install -r requirements.txt
```

Chạy phục hồi:

```bash
python code/short_window_recover.py assets/source/ghostfont.mp4 \\
  --stride 2 --count 7 --out recovered
```

Công cụ quét các cửa sổ ngắn và các vận tốc chuyển động. Nó dùng độ ổn định theo thời gian để lấy vùng chuyển động nhỏ của chữ, rồi ghép trung vị các frame đã căn chỉnh.

## Tệp chính

- `assets/source/ghostfont.mp4`: video Ghost Font nguồn.
- `code/short_window_recover.py`: công cụ phục hồi tối ưu.
- `assets/decoded/text_median.png`: ảnh chữ đã phục hồi.
- `assets/decoded/composite.png`: ảnh ghép vùng chữ lên frame tham chiếu.
- `assets/decoded/mask.png`: mặt nạ vùng chuyển động chữ.
- `analysis-findings.md`: nhật ký phân tích.
