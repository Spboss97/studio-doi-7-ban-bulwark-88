# Chuẩn trùm: 2 play, 2 thanh máu, 8 tuyệt chiêu

Người dùng chốt 24/12: "cập nhật đầy đủ các boss chương với 2 play, 2 thanh máu và có tổng cộng 8 tuyệt chiêu mỗi con. Play 2 mạnh hơn play trước", "hoạt ảnh của 80 kỹ năng. Cử động xương của 80 kỹ năng của 10 boss", "nâng cấp độ chi tiết cho boss. Tăng tam giác lên, và khung xương lên."

80 = 10 trùm x 8 tuyệt chiêu, tính cả 20 chiêu cũ và 20 chiêu vừa thêm.

## Ai làm

| Trùm | Ai |
|---|---|
| 10 Vua Không Tên, trùm cuối của cả game | Quản lý 1 |
| 1 đến 9 | Chủ Tọa và hoạ sĩ; người mới nặn chi tiết theo [PHIEU-TRUM.md](PHIEU-TRUM.md) |
| Người gác tháp, chặn đường ngay trước Vua Không Tên ở chương 10, yếu hơn ông một bậc | Chủ Tọa |
| Luật 2 play, thanh máu (`scripts/foe.gd`, `scripts/hud.gd`), khoảng lặng sau chín hồi chuông | Chủ Tọa |

## Thân

- Ít nhất 120 xương với trùm dáng người, 90 với trùm thú. Trùm dáng người theo [BO-XUONG-NGUOI.md](../BO-XUONG-NGUOI.md) khi bản chung đã xong.
- **Đồ hoạ cao nhất.** Người dùng: "vì boss cuối chương đứng 1 mình nên không lo tụt fps, hãy nâng đồ họa của nó lên". Không đặt trần tam giác cho bản gần. Bản xa (`nhan-vat/xa`) vẫn dưới 60.000. Thêm tam giác ở mặt, tay, giáp, vũ khí; không chia nhỏ mặt phẳng cho đủ số.
- Đo FPS trên máy SPBoss một lần mỗi con, lúc nó tung chiêu: không dưới 60.

## Động tác

| Tên trong tệp .res | Dùng cho |
|---|---|
| `idle` `walk` `run` `howl` `hit` `die` | như cũ |
| `attack1` `attack2` | tuyệt chiêu 1 và 2 |
| `great3` đến `great8` | tuyệt chiêu 3 đến 8, mỗi chiêu một động tác riêng |
| `phase` | chuyển sang play 2, 2,4 giây, tự đứng lại được |

- Mỗi động tác ghi dấu đòn đầu tiên (`mark`). Game kéo nhịp sao cho dấu ấy rơi đúng giây 1,05, lúc chiêu bắt đầu đánh. Chiêu nhiều nhịp thì động tác cũng đánh từng ấy nhịp.
- Cử động bắt đầu từ hông và chân, rồi vai, tay, vũ khí. Vải, lông, xích theo sau.
- Cổ tay theo `nan/co_tay.gd`, bàn chân không trượt, không chìm quá 5 cm (`nan/thu_trum.gd`).
- Tên nào chưa có thì game tự dùng `attack1` hoặc `attack2`, nên giao từng động tác một cũng được.

## Hai play

| | Play 1 | Play 2 |
|---|---|---|
| Máu | thanh thứ nhất | thanh thứ hai, đầy lại |
| Chiêu | 1, 2; dưới nửa máu thêm 3, 4 | 5, 6; dưới nửa máu thêm 7, 8; vẫn dùng lại 1 đến 4 |
| Nhịp | tuyệt chiêu mỗi 3 lượt | mỗi 2 lượt, nghỉ ngắn hơn, mạnh hơn |

## Hình dạng cuồng nộ (play 2)

Người dùng: "khi boss hết thanh máu 1. Boss hóa cuồng nộ, và chuyển qua một hình dạng nâng cấp mới."

- Thân thứ hai là một tệp riêng: `nhan-vat/trum_NN_2.res`, cùng tên động tác với thân thứ nhất. Có tệp thì game tự thay lúc nổ sáng, giây 1,3 của `phase`. Chưa có thì game tạm cho thân cũ nứt sáng theo màu nguyên tố và lớn thêm 12%.
- Nhìn ở 12 m phải nhận ra ngay là đã đổi: đổi đường viền (sừng, cánh, giáp, áo choàng, thêm tay hoặc vũ khí), không chỉ đổi màu.
- Vẫn nhận ra đó là trùm cũ: giữ mặt, vũ khí chính và vật làm dấu của nó.
- Gợi ý: Hươu Gác Mộ gạc bốc lửa xanh, bia mộ bay quanh; Mãng Xà bung hai lớp mang, lộ chuông nứt; Rồng Tro toác vảy lộ dung nham, cánh rách cháy.
- `die` thuộc về thân thứ hai.

## Chiêu

- Viết trong `scripts/crowns.gd` (chiêu 3, 4) và `scripts/crowns2.gd` (chiêu 5 đến 8), ghi tên vào `Spells.THRONES` và `Spells.KING`.
- Luôn có dấu báo trước. Bài thử `quest thrones` đòi: đứng yên thì trúng, và chỉ đi bộ cũng có đường né.
- Tám chiêu của một trùm phải là tám kiểu né khác nhau.
