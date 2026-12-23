# Phiếu việc: nặn chi tiết cho trùm

Dành cho người mới người dùng tuyển thêm (24/12). Hình khối, xương và động tác của trùm 4 đến 9 đã có. Việc ở đây là **làm chi tiết**, không nặn lại từ đầu.

## Trước khi bắt đầu

1. Đọc `nan/DOC-TOI.md`, `nan/NHAN-VIEN-HOA-SI.md`, `BO-XUONG-NGUOI.md`, rồi `tuyen/BAI-HOC.md`.
2. Lấy `main` mới nhất, làm trên nhánh của mình.
3. Ghi tên mình vào cột "Ai" ở bảng dưới, đẩy lên, rồi mới làm. Mỗi trùm chỉ một người.

## Chia việc

| Nhóm | Trùm | Chương | Tệp | Chi tiết cần thêm | Ai |
|---|---|---|---|---|---|
| A, làm ngay | 4 Mãng Xà Hồ Sâu | 3 | `nan/boss_04.py` | vảy, răng, màng vây, rêu trên chuông ở cổ. Khi chết cổ chìm 0,1 m vào đất | |
| A, làm ngay | 9 Rồng Tro | 9 | `nan/boss_09.py` | vảy nứt có than hồng, sừng, màng cánh. Khi chết hàm chìm 0,1 m vào đất | |
| A, làm ngay | 1 Hươu Gác Mộ | 2 | `nan/boss_01.py` | lông, gạc, chữ và rêu trên bia | |
| B, chờ xương chung | 5 Viện Trưởng Đỏ | 5 | `nan/boss_05.py` | mặt, bàn tay, trang sách rách. Mũi tay áo phải văng giật ở giây 1,37 của `attack1` | |
| B, chờ xương chung | 6 Nữ Vương Sương | 8 | `nan/boss_06.py` | mặt, bàn tay, vân băng, tóc | |
| B, chờ xương chung | 2 Lão Lái Đò | 6 | `nan/boss_02.py` | bàn tay, gỗ mục, mặt nạ treo bên thắt lưng | |
| C, chờ xương chung | 7 Thợ Rèn Sấm | 4 | `nan/boss_07.py` | mặt, bắp tay, tạp dề da, vết rèn trên đe | |
| C, chờ xương chung | 8 Kỵ Sĩ Quạ | 1 | `nan/boss_08.py` | lông vũ từng lớp, mặt người cha dưới mũ sọ quạ. Lông cánh chìm 0,1 đến 0,2 m vào đất | |
| C, chờ xương chung | 3 Hiệp Sĩ Đá | 7 | `nan/boss_03.py` | bàn tay, vết nứt đá, nến | |

**Không nhận:** trùm 10 Vua Không Tên và kỹ năng của ông (Quản lý 1), quái tinh anh (Quản lý 4), Mari, bà Nesta, bộ xương chung (Quản lý 2).

"Chờ xương chung" là chờ Quản lý 2 báo xong bộ 159 xương trong `nan/human.py` và Chủ Tọa đã xem. Trong lúc chờ vẫn làm được giáp, vải và đồ mang trên người. Không tự sửa `nan/human.py`, `nan/bones.py`.

## Luật giữ nguyên

- Không đổi tên động tác, độ dài và thời điểm ra đòn: các giây ấy đã ghi trong `nan/thu_trum.gd`.
- Không đổi chiều cao và dáng nhìn từ xa. Người chơi nhìn từ 12 m, nên chi tiết phải làm mặt và vũ khí dễ đọc hơn, không làm rối.
- Kỵ Sĩ Quạ là cha Cai. Mặt ông giống Cai lúc già, nhưng tên tệp, lời và mô tả không được nói ra điều đó (xem `COT-TRUYEN-MO-DAU.md`).

## Kiểm tra trước khi giao

1. `godot --headless --path . -s nan/thu_trum.gd`: con mình làm phải OK.
2. `godot --headless --path . -s nan/co_tay.gd -- trum_NN`: đứng yên tối đa 35 độ, ra đòn tối đa 60 độ.
3. `godot --headless --fixed-fps 30 --path . -- quest king`: RESULT king OK.
4. Ảnh bốn phía, cận mặt, cận tay, và một ảnh ở khoảng cách 12 m. Tự xem từng ảnh trước khi giao.
5. Đẩy lên nhánh của mình và ghi vào cuối `PHOI-HOP.md`: con nào, lỗi nào còn, ảnh ở đâu. Giao từng con một.
