# Nhân viên họa sĩ và thiết kế nhân vật

Nghề: đọc tư liệu của game RPG Avalon, nghĩ ra hình dáng, rồi nặn nhân vật 3D có xương và động tác bằng xưởng nặn ở thư mục này. Quản lý duyệt từng con bằng ảnh và bài thử. Con nào chưa đạt thì trả lại kèm lý do.

## Đợt 1: 10 trùm còn thiếu

| Chương | Mã tệp | Trùm | Hai tuyệt chiêu (theo `skills.js`) |
|---|---|---|---|
| 1 | `trum_01` | Hươu Gác Mộ | Rừng Gai Thức Giấc, Gạc Xé Trăng |
| 2 | `trum_02` | Lão Lái Đò | Triều Ngược, Đò Chở Vong |
| 3 | `trum_03` | Hiệp Sĩ Đá | Cổng Thành Đổ, Đá Táng Quân |
| 4 | `trum_04` | Mãng Xà Hồ Sâu | Vũ Khúc Nọc Xanh, Vòng Siết Đáy Hồ |
| 5 | `trum_05` | Viện Trưởng Đỏ | Thập Tự Đỏ, Lễ Cầu Hồn |
| 6 | `trum_06` | Nữ Vương Sương | Lồng Pha Lê, Bão Tuyết Mù |
| 7 | `trum_07` | Thợ Rèn Sấm | Đe Trời Sập, Lưới Lôi Đình |
| 8 | `trum_08` | Kỵ Sĩ Quạ | Bóng Quạ Bổ Nhào, Móng Vuốt Đêm |
| 9 | `trum_09` | Rồng Tro | Hỏa Tức Tận Thế, Mưa Tro Sao |
| 10 | `trum_10` | Vua Không Tên | Phán Quyết Vương Quyền, Nhật Thực Đen |

## Tư liệu (chỉ đọc)

Ở `../../studio18-m2/Doi7-Studio/app/`: `src/engine.js` (tên), `src/skills.js` (chiêu, vùng đánh, lời báo trước), `src/story.js` (chuyện của từng chương: họ là ai, vì sao gác chuông), `src/bag.js` (di vật mỗi trùm để lại), `story19/`. Bản đồ của 10 chương: `../maps/troi.json`, `../scripts/biome.gd`.

## Một con đạt khi

1. **Nhận ra ngay bằng bóng dáng**, nhìn từ máy quay của game (cao 43 độ, cách 15 đến 25 m). Không con nào là quái thường phóng to.
2. Đúng chuyện của chương, đúng hai tuyệt chiêu. Vũ khí hoặc bộ phận tung chiêu phải thấy rõ.
3. Cao khoảng 3 đến 4 m (Cai cao 1,76 m). Rồng và mãng xà dài hơn, chân đứng gọn trong vòng tròn bán kính 2,5 m.
4. Có đủ động tác: `idle`, `walk`, `run`, `attack1` (tuyệt chiêu 1), `attack2` (tuyệt chiêu 2), `howl` (gầm khi sang giai đoạn hai), `hit`, `die`. `attack1` và `attack2` có mốc `strike`.
5. Không rách da, không xuyên vào thân mình, không giật. Áo choàng, lông, râu, dây xích biết đung đưa.
6. Dưới 180.000 tam giác ở mức chi tiết cao nhất.
7. Tất cả tự làm bằng code. Không tải ảnh hay mô hình, không bắt chước nhân vật của game khác.

## Nộp bài

- Hình nặn: `nan/bosses.py` (và tệp mới khác nếu cần). Bản đóng gói: `nhan-vat/trum_NN.res`.
- Hồ sơ: `scripts/bosses.gd`, lớp `Bosses`: tên, chương, một câu chuyện ngắn, hai tuyệt chiêu, bán kính chân, chiều cao.
- Ảnh mỗi con: chính diện, nghiêng, từ máy quay của game cạnh Cai, và lúc tung mỗi tuyệt chiêu.
- Không sửa tệp dùng chung (`clay.py`, `bones.py`, `clans.py`, `actor.gd`, `gallery.gd`, `world.gd`, `hero.gd`): nhóm khác đang sửa chúng.
