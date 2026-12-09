Kiểm tra video video.mp4:
- Video dài khoảng 5,5 giây, kích thước khung hình 1280x720.
- Đã trích xuất 12 khung hình ở tốc độ 2 fps.
- Các khung hình nhìn trực tiếp chủ yếu là nhiễu đen-trắng dạng hạt; ảnh ghép không cho thấy dòng chữ rõ ràng.
- Kết quả phân tích tự động trước đó trả về “ANH YÊU EM”, nhưng người dùng xác nhận là sai.
- Cần tiếp tục kiểm tra bằng xử lý tổng hợp theo thời gian/độ tương phản hoặc trích xuất các khung hình khác để tìm chữ ẩn.

Phân tích bổ sung: video có khoảng 6,22 giây ở 29,97 fps; đã lấy 62 khung hình ở 10 fps và kiểm tra ảnh ghép. Ảnh trung bình và độ biến thiên theo thời gian vẫn chỉ cho thấy mẫu nhiễu dạng hạt/dọc, chưa hiện ra chữ đọc được. Cần thử kiểm tra từng khung hình ở tốc độ đầy đủ hoặc dùng phương pháp giải mã mẫu tín hiệu thay vì OCR thông thường.

Kiểm tra ở 10 fps cho thấy cả khung đầu (f_001) và khung cuối (f_062) đều là nhiễu đen-trắng, không có chữ hiển thị trực tiếp. Dòng chữ có thể được mã hóa trong cấu trúc không gian-thời gian của mẫu nhiễu, không phải lớp chữ thông thường.

Giải mã bằng mật độ điểm ảnh theo ô 8x8, 16x16 và 32x32 không cho thấy nét chữ ổn định; ảnh chỉ là các mảng sáng tối ngẫu nhiên. Điều này xác nhận không thể đọc dòng chữ bằng một khung hình tĩnh hoặc phép trung bình đơn giản.

Đã xây dựng và chạy công cụ căn chỉnh phơi sáng theo vận tốc. Luồng quang học cho thấy chuyển động chủ yếu theo trục dọc, với vận tốc ứng viên nổi bật khoảng +2 pixel/khung; khi căn chỉnh theo +2 hoặc -2, các ảnh phơi sáng xuất hiện các dải cấu trúc dọc. Ảnh căn chỉnh theo hướng ngược (-2) có các vùng chấm tập trung tạo hình dạng lớn hơn, nhưng chưa đủ tương phản để đọc chắc chắn. Bước tiếp theo là lấy hiệu/độ tương phản giữa hai ảnh căn chỉnh cùng cửa sổ thời gian và quét vận tốc tinh hơn.

Bản giải mã lấy hiệu giữa hai hướng ở vận tốc khoảng 1,95–2,10 pixel/khung đã xác định đúng vận tốc chuyển động, nhưng ảnh hiệu hiện vẫn gần như nhiễu hạt, chưa lộ chữ rõ. Cần điều chỉnh cách tích lũy: giữ lại các hạt thuộc một hướng bằng phép cực đại/độ tương quan theo thời gian thay vì chỉ trừ hai ảnh trung bình, đồng thời thử cửa sổ ngắn hơn và tách nền theo mô hình chuyển động.

Sau khi làm mờ đa tỷ lệ, ảnh phơi sáng tại cửa sổ 2,68–4,18 giây với tốc độ khoảng 1,95 pixel/khung bắt đầu hiện một dải ký tự lớn ở vùng trung tâm; lớp căn chỉnh hướng dương và hướng âm cho hình dạng khác nhau. Tuy nhiên ký tự còn mờ, nên cần crop vùng trung tâm, tăng tương phản và đối chiếu bằng đọc thị giác độc lập thay vì đoán từ ảnh nhiễu gốc.

Ảnh crop phóng to cho thấy dải trung tâm có các cụm nét dọc liên tục sau phơi sáng; tuy nhiên ở vận tốc 1,95 pixel/khung các ký tự vẫn bị nhòe và chưa thể đọc chắc chắn. Cần thử vận tốc theo đơn vị thực tế ở độ phân giải gốc, vì việc giảm xuống 640 px có thể làm sai vận tốc và làm mất cấu trúc hạt.

Bản phơi sáng mới ở vận tốc dọc +2,00 pixel/khung, lọc Gaussian sigma 4 và lấy trung vị đã làm lộ rõ một dải gồm hai dòng ký tự ở trung tâm. Tuy vậy nền vẫn có các vệt chéo do hai trường hạt chuyển động, nên cần làm thẳng/triệt vệt chéo trước khi đọc chữ.

Bản đồ độ ổn định theo thời gian của hai hướng vẫn giữ nhiều vệt chéo; hướng dương cho dải trung tâm tương đối có cấu trúc hơn. Mô hình thị giác độc lập không đọc được ảnh hiện tại, vì vậy chưa nên kết luận chữ. Cần cải thiện bằng cách ước lượng và loại nền vệt chéo, rồi tạo ảnh tương phản cao hơn.

Công cụ mặt nạ đã xác nhận vận tốc dọc +2,00 pixel/khung là hướng ổn định nhất. Tuy nhiên mặt nạ theo percentile 16% đang bắt các mảng nền lớn cùng một số nét dọc, chưa đúng mục tiêu “vùng chuyển động nhỏ”; cần lọc theo connected components/diện tích và dùng sai khác giữa hai hướng để loại các vùng nền.

Mặt nạ hướng âm (v=-2,00 pixel/khung) đã lộ rõ hai dòng ký tự và đúng là lớp chữ nhỏ cần tách. OCR thô trên mặt nạ cho ứng viên dòng trên “TIRED” và dòng dưới “pilinaaty”, nhưng dòng dưới chưa đáng tin do mặt nạ còn bị đứt nét. Ảnh trung vị hướng âm cho thấy các ký tự được căn chỉnh thành các cột chấm, xác nhận hướng âm là lớp chữ; cần phục hồi nét bằng ảnh trung vị/mean chỉ trong mặt nạ rồi OCR lại.

Với đúng 7 frame cách nhau 2 frame, cửa sổ bắt đầu ở frame 132 (khoảng 4,41 giây), căn chỉnh lớp chữ tại vận tốc +4,00 pixel mỗi bước lấy mẫu đã cho ảnh phục hồi đọc rõ: “HELLO HUMAN”. Ảnh top_medians và text_median đều cho cùng kết quả; đây là cấu hình tốt nhất hiện tại và tránh được hiện tượng loè của cửa sổ dài.
