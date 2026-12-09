# Giải mã Ghostfont

[English](README.md)

Repository này chứa video Ghost Font gốc, các công cụ giải mã dựa trên chuyển động và kết quả phục hồi: **HELLO HUMAN**.

## Video gốc

Bấm vào ảnh bên dưới để mở hoặc tải video Ghost Font gốc:

[![Mở video Ghost Font gốc](top_medians.png)](ghostfont.mp4)

[Open hoặc tải video gốc](ghostfont.mp4)

## Kết quả giải mã

Kết quả rõ nhất dùng 7 frame, cách nhau 2 frame nguồn. Cửa sổ bắt đầu tại frame 132, khoảng 4,41 giây. Lớp chữ được căn chỉnh với vận tốc +4,00 pixel cho mỗi bước lấy mẫu.

![Chữ phục hồi: HELLO HUMAN](text_median.png)

Các ảnh dùng trong quá trình phục hồi:

![Mặt nạ chuyển động của lớp chữ](mask.png)

![Chữ phục hồi ghép lên frame tham chiếu](composite.png)

## Chạy công cụ giải mã

Cài dependency:

```bash
pip install -r requirements.txt
```

Chạy công cụ phục hồi cửa sổ ngắn:

```bash
python short_window_recover.py ghostfont.mp4 \
  --stride 2 --count 7 --out recovered
```

Công cụ căn chỉnh các cửa sổ frame ngắn theo nhiều vận tốc ứng viên. Sau đó, công cụ dùng độ ổn định theo thời gian để tách lớp chữ chuyển động trên vùng nhỏ hơn và ghép trung vị để phục hồi chữ.

## Các tệp chính

- `ghostfont.mp4`: video Ghost Font gốc.
- `short_window_recover.py`: công cụ giải mã tối ưu.
- `text_median.png`: ảnh chữ phục hồi rõ nhất.
- `mask.png`: mặt nạ chuyển động của lớp chữ.
- `composite.png`: chữ phục hồi trên frame tham chiếu.
- `analysis-findings.md`: nhật ký phân tích.
- `README.md`: README tiếng Anh.
