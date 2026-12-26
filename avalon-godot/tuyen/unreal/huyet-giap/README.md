# Huyết Giáp: xương, cánh và chuyển động làm lại (26/12)

Rồng ba sừng của chủ dự án ở `E:\AI\Rong-Huyet-Giap`. Lưới và texture 4K giữ nguyên từng điểm; chỉ thay xương, trọng số và chuyển động. Bản gốc không bị sửa; bản mới nằm ở `E:\AI\Avalon-Quai\Rong-Huyet-Giap-Moi`.

- **Lỗi cũ:** trọng số chia đều cho hai xương kề nhau suốt cả đoạn chi, xương ngón cánh bắt đầu từ 1/3 ngón. Cánh không gập được và kéo màng dính theo. Chuyển động là hàm sin, không giữ bàn chân.
- **Xương:** 215 (trước 159). Mỗi ngón cánh có 4 khớp tính từ cổ cánh, mỗi khoang màng có 6 xương riêng (`Mang…`). Cách chia ngón và thứ tự gập theo mẫu "Alastor" của Vasian-Digital3D (CC-BY 4.0); không chép xương, lưới hay chuyển động nào của file đó.
- **Chuyển động:** 28 động tác, tên, độ dài và khung ra đòn như cũ (`trang/Skills.csv`). Bàn chân được ghim, cổ, đuôi, cánh, màng có khối lượng, độ cứng và lực cản gió. Đi 1,29 m/s, chạy 6,08 m/s: game cho rồng tiến đúng tốc độ này thì chân không trượt.
- **Đã đo ở đây:** chân trụ trượt 0; động tác nối nhau khớp với thế nghỉ hoặc thế bay (hai chiêu cào lệch dưới 5 cm ở đuôi lúc mở đầu); điểm thấp nhất dưới đất 6 cm (móng, lúc cất cánh); điểm cánh nằm trong thân tối đa 0,2% (quanh gốc cánh); Godot 4.8 khớp từng xương, lệch tối đa 1,5 cm.
- **Tệp:** `xuong_moi.py` xương và trọng số, `vat_ly.py` vật lý, `chieu.py` 28 động tác, `giai.py` tính lại tất cả, `dong_bo.py` gói lại, `ghep.py` ghép vào .glb gốc, `lam_blend.py` ra .blend, `trang/` trang xem.
