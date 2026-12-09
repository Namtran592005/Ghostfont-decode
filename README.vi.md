# Giải mã Ghostfont

[English](README.md)

Repository này chứa video Ghost Font gốc, các công cụ giải mã dựa trên chuyển động và kết quả phục hồi: **HELLO HUMAN**.

## Video gốc

[Open hoặc tải video Ghost Font](ghostfont.mp4)

## Kết quả giải mã

Kết quả rõ nhất dùng 7 frame, cách nhau 2 frame nguồn. Cửa sổ bắt đầu tại frame 132, khoảng 4,41 giây. Lớp chữ được căn chỉnh với vận tốc +4,00 pixel cho mỗi bước lấy mẫu.

<table>
<tr>
<td align="center"><img src="text_median.png" width="420" alt="Chữ phục hồi: HELLO HUMAN"></td>
<td align="center"><img src="top_medians.png" width="420" alt="Các ảnh phục hồi trung vị tốt nhất"></td>
</tr>
<tr>
<td align="center"><img src="mask.png" width="300" alt="Mặt nạ chuyển động của lớp chữ"></td>
<td align="center"><img src="composite.png" width="300" alt="Chữ phục hồi ghép lên frame tham chiếu"></td>
</tr>
</table>

Hàng đầu hiển thị ảnh chữ rõ nhất và các ứng viên phục hồi trung vị. Hàng dưới hiển thị mặt nạ chuyển động nhỏ của lớp chữ và ảnh ghép kết quả.

## Chạy công cụ giải mã

Cài dependency:

```bash
pip install -r requirements.txt
```

Chạy công cụ phục hồi cửa sổ ngắn:

```bash
python short_window_recover.py ghostfont.mp4 \\
  --stride 2 --count 7 --out recovered
```

Công cụ căn chỉnh các cửa sổ frame ngắn theo nhiều vận tốc ứng viên. Sau đó, công cụ dùng độ ổn định theo thời gian để tách lớp chữ chuyển động trên vùng nhỏ hơn và ghép trung vị để phục hồi chữ.

## Các tệp chính

- `ghostfont.mp4`: video Ghost Font gốc.
- `short_window_recover.py`: công cụ giải mã tối ưu.
- `text_median.png`: ảnh chữ phục hồi rõ nhất.
- `top_medians.png`: các ảnh phục hồi trung vị tốt nhất.
- `mask.png`: mặt nạ chuyển động của lớp chữ.
- `composite.png`: chữ phục hồi trên frame tham chiếu.
- `analysis-findings.md`: nhật ký phân tích.
- `README.md`: README tiếng Anh.
