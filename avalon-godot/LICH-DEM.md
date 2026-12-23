# Lịch làm việc đêm 24/12 (Chủ Tọa xếp, chủ dự án đang ngủ)

Chủ dự án dặn: cả đội tự làm theo lịch, **hạn chế việc phải hỏi hay phải xin phép**.

## Luật chung cho đêm nay

1. Làm trong máy đám mây và nhánh của mình. Không gọi máy SPBoss, không dùng lệnh cần chủ dự án bấm đồng ý, không mở câu hỏi cho chủ dự án.
2. Gặp chỗ phải chọn: chọn phương án dễ sửa lại nhất, ghi một dòng "đã tự chọn … vì …" vào `PHOI-HOP.md` trên nhánh mình.
3. Bắt đầu bằng cách gộp `main`. Xong phần nào thì thử, commit, đẩy lên nhánh mình phần đó. Không đẩy vào `main`, không mở pull request, không xóa tệp của người khác.
4. Chủ Tọa gộp các nhánh vài giờ một lần. Muốn gộp phần nào thì ghi commit vào `PHOI-HOP.md`.
5. Không đưa khóa, mật khẩu, `.env`, bản đóng gói vào git. Không ghi tên model vào tệp.
6. Truyện: trước chương 9 không ai nói rõ Cai là ai, anh đã chết, hay Elen là em gái anh.
7. Báo đúng sự thật: cái gì chưa thử thì ghi "chưa thử".

## Ai làm gì, theo thứ tự

| Người | 1 | 2 | 3 |
|---|---|---|---|
| **Quản lý 1** | Xong thân thứ hai của Vua Không Tên | **Cho phim:** động tác vua của Phim 1 và 2 (đứng dậy khỏi bậc thềm, bắt mũi thương bằng hai ngón tay, nghiêng đầu nhìn thương, cúi sát mặt, chiêu cuối đập vỡ giáp); xuất vua và lâu đài ra `.blend` bằng một lệnh | Nâng cấp lâu đài, rồi làng Sóng Ru |
| **Quản lý 2** | `crouch`, `sneak`, `sit_ground`, `sit_seat`, rồi `die`, `rise` của Cai | **Cho phim:** Cai mặc bộ giáp mạnh nhất, mỗi mảnh giáp là một vật rời để vỡ được; động tác đứng dậy giữa sân, giơ thương, lao đâm, bị hất văng khỏi vách, nằm trên cát rồi mở mắt; Mari ngồi bên, che miệng. Lệnh xuất `.blend` | Khớp 87 xương mặt vào mặt mới của Cai khi có `nan/mat-cai/` |
| **Quản lý 3** | Chương 7: đổi chỗ hai lối vào (xem dưới) | **Âm thanh trong game:** `scripts/sound.gd` theo mục dưới | Bài thử cho phần âm thanh, rồi rà 98 map chính tìm chỗ kẹt |
| **Quản lý 4** | Chín quái tinh anh còn lại, ba con một lần | Động tác chết riêng (`die`) cho 12 loài quái thường | Đưa sáu đồng đội vào `Ally.ALL` kèm chiêu, chạy `quest ally` cho từng người |
| **Chủ Tọa** | Dựng ba phim mở đầu bằng Blender | Gộp nhánh, thử lại, duyệt | Thân thứ hai các trùm (cùng họa sĩ), trùm gác tháp chương 10 |

### Phim: cách nối các phần

Kịch bản: `COT-TRUYEN-MO-DAU.md` mục 5. Chủ Tọa dựng cảnh, ánh sáng, khói lửa, máy quay, và dùng bản đang có trong lúc chờ. Quản lý 1 và 2 giao tệp thì thay vào, nên **giữ nguyên tên xương và tên động tác đã có**. Tên động tác mới bắt đầu bằng `phim_`.

### Chương 7: lối vào map ẩn

`c07-an2` (nhận nhiệm vụ) đang ở map 7, còn `c07-an1` (nơi làm nhiệm vụ) ở map 5, nên người chơi phải quay ngược. Đề nghị:
- `c07-an2` Vườn Kín Của Hoàng Hậu: chuyển sang `c07-m01` Sân Trong Còn Đứng.
- `c07-an1` Đấu Trường Dưới Hào: chuyển sang `c07-m06` Hai Tầng Hào.

Sửa cả câu gợi ý và bảng trong `MAP-AN.md`. 18 lối còn lại đã xem bằng ảnh chụp trong game: hợp cảnh, giữ nguyên. Thử 198/198 đạt trên SPBoss.

### Âm thanh trong game

Danh sách 301 tiếng và tên từng tệp: `tuyen/am-thanh.py`. Tệp tiếng chưa làm (cần card hình của SPBoss), nên game **phải chạy bình thường khi thiếu tệp**.
- `class_name Sound`: khoảng 24 loa trong không gian và 8 loa phẳng dùng lại; tai nghe đặt ở Cai; ba kênh Nhạc, Tiếng, Cảnh; cùng một tiếng cách nhau ít nhất 60 ms; chạy `--headless` thì im.
- Gắn vào: gồng và nổ của chiêu (`Fx`), đòn và bước chân của Cai theo mặt đất, quái kêu, đau, chết; trùm gầm, đổi dạng, chết; nhặt đồ, mở rương; menu, túi đồ; thời tiết và sấm; nhạc theo vùng, theo trận, theo hồi của trùm.
- Ba thanh chỉnh âm lượng trong menu, có lưu.
- Bài thử: tạo tiếng giả ngắn lúc chạy, đếm xem mỗi việc có gọi đúng tên tiếng không.
