# Ý tưởng: một đồng đội đi cùng Cai (chờ người dùng duyệt, chưa làm)

Luật gốc của người dùng: chỉ MỘT người đi cùng, người chơi tự chọn ai.

## Chọn và đổi
- Gặp ai lần đầu ở chương của người đó thì mở khóa người đó. Có thêm lựa chọn "Mời đi cùng" khi nói chuyện, và phím P mở bảng đồng đội.
- P đang là phím đổi đám đông quái để thử: chuyển phím thử sang F9.
- Đổi người ở đầu map hoặc khi quanh Cai 12 m không có quái. Có thể đi một mình.
- Người đang đi cùng thì không đứng ở map nhà của mình nữa.

## Tám người
| Người | Mở ở | Vai | Tự làm | Kỹ năng gọi bằng phím R (hồi chiêu) |
|---|---|---|---|---|
| Bram | 1 | Đỡ đòn | đứng chắn trước Cai | Khiên Thề: 4 giây, quái quanh 6 m quay sang đánh ông (24 giây) |
| Odo | 2 | Bắn xa | bắn con xa nhất, lùi khi bị áp sát | Ba mũi tên xuyên hàng (16 giây) |
| Maud | 3 | Hồi máu | dưới nửa máu: ném thuốc hồi 12, 20 giây một lần | Sương Lành: hồi 35 và xóa hiệu ứng xấu (35 giây) |
| Gunnar | 4 | Phá giáp | búa chậm, gây Vỡ giáp | Nện đất: choáng 1 giây trong 3 m (22 giây) |
| Anselm | 5 | Chuông | năng lượng của Cai hồi nhanh thêm 25% | Chuông Câm: xóa đạn trong 5 m, quái chậm 3 giây (28 giây) |
| Pip | 6 | Tìm đồ | nhặt đồ rơi mang về; gần rương ẩn dưới 9 m thì chỉ tay về hướng đó | Huýt sáo: quái ngừng đuổi Cai 3 giây (30 giây) |
| Edric | 7 | Chỉ huy | báo trước khi trùm sắp ra đại chiêu | Hiệu Lệnh: Cai đánh mạnh thêm 20% trong 6 giây (30 giây) |
| Elen | xong chương 10 | Cộng hưởng | đỡ đạn bay gần Cai | Sóng Chuông của cả hai anh em (30 giây) |

R đang là phím đổi thời tiết để thử: chuyển phím thử sang F8.

## Cân bằng
- Sát thương bằng 20 đến 30% của Cai, máu khoảng 80%, lớn theo cấp của Cai. Không cướp phần kinh nghiệm.
- Hết máu thì quỵ xuống, không chết. Cai đứng cạnh giữ E 2 giây để đỡ dậy, hoặc tự dậy sau 25 giây.
- Đòn của Cai không trúng đồng đội. Có đồng đội thì thêm khoảng 15% quái, con số chốt bằng bài đánh thử.
- Thân thiết 0 đến 5 (đánh cùng, đỡ dậy, đúng map nhà): mỗi bậc giảm 5% hồi chiêu; bậc 3 và 5 mở lời thoại riêng.

## Đi lại
Đi chếch sau Cai 1,6 đến 2,5 m, theo lưới đường của Herd. Quá 14 m hoặc kẹt 3 giây thì hiện lại sau lưng Cai, ngoài khung hình. Không chặn Cai: hai người chạm nhau thì đồng đội nhường. Vào hang trùm thì vào cùng.

## Việc phải làm
1. Hoạt ảnh: mọi người mới có đứng, đi, nói. Thiếu chạy (trừ Pip, Elen), đánh, trúng đòn, quỵ, đỡ dậy, kỹ năng. Nặng nhất, giao nhân viên hoạt ảnh hoặc Antigravity.
2. `scripts/ally.gd`: đi theo, chọn mục tiêu, kỹ năng, quỵ và dậy.
3. Bảng chọn, thanh máu nhỏ của đồng đội, ô phím R.
4. Lời thoại: lấy và duyệt từ `npc-profiles.js` của Antigravity. Bỏ phần trả lời toán.
5. Thử: 100 map không kẹt, đánh có và không có đồng đội ở 10 chương, FPS.

Thứ tự: làm Bram và Odo trước cho người dùng chơi thử, ổn rồi mới làm sáu người còn lại.
