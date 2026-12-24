# Trứng và quái đồng minh

Người làm: Quản lý 1. Mã: `scripts/brood.gd` (sổ, cửa sổ, ấp, nuôi), `scripts/pet.gd` (thân con vật đi theo), `scripts/nest.gd` (ổ trên map), `scripts/egg.gd` + `shaders/egg.gdshader` (trứng), `nan/chup_thu.gd` (hình nhỏ). Thử: `quest pets`.

## Người chơi làm gì

1. **Tìm trứng.** Mỗi map có bầy quái nhỏ thì có một ổ trứng cạnh bầy (từ chặng 6 trở đi có thể hai). Nhấn **E** để lấy. Lấy xong, 35 phút sau ổ mới có trứng lại. Quái nhỏ ngã xuống đôi khi để lại trứng: quái thường 2,5%, tinh anh 20%.
2. **Ấp.** Nhấn **O** mở tổ. Cai ủ một quả trong ngực áo. Bình thường 0,25 độ mỗi giây, đứng cạnh lửa trại 1,5, ngồi bên lửa 3. Hạ một con quái thêm 3, vùi tro còn lửa thêm 25. Cần 100 độ (150 với năm tộc mạnh, từ Huyết Nguyệt trở lên).
3. **Nở.** Đủ ấm thì bấm "Cho nở". Trứng rung, nứt dần theo mười bốn mảnh, vỡ ra, con non hiện ra và đi theo luôn.
4. **Nuôi.** Cho ăn từ túi đồ. Mỗi loài có món thích riêng (món đầu trong `Brood.FOODS`). Bụng dưới 20% thì đánh yếu còn 60% và không lớn thêm, nhưng không chết vì đói.
5. **Lớn.** Cấp 1 đến 10. Mỗi con quái ngã khi nó đi cùng cho 3 điểm, tinh anh 12, trùm 30.

| Tuổi | Cấp | Cỡ so với con trên map | Biết |
|---|---|---|---|
| Mới nở | 1–3 | 42–52% | 1 kỹ năng |
| Đang lớn | 4–6 | 56–66% | 2 kỹ năng |
| Trưởng thành | 7–10 | 71–85% | 3 kỹ năng và **U**: đại chiêu của tinh anh cùng loài, hồi 21 giây |

Tổ chứa 6 trứng và 6 con. Một con đi cùng một lúc, cùng với bạn đường là người nếu có.

## Sáu loài

Đo cả 11 tộc ở cỡ trên map (cao, mét). Cai cao 1,76. Chỉ lấy loài mà **mọi tộc** đều thấp hơn hoặc bằng Cai: 6 loài × 11 tộc = 66 con.

| Loài | Cao trên map | Kỹ năng | Đại chiêu |
|---|---|---|---|
| Sói (`soi`) | 1,27–1,61 | lao, xé, chồm | hú |
| Quạ mỏ sắt (`qua_sat`) | 0,84–1,13 | bổ nhào, vuốt, theo tộc | mưa lông |
| Cóc đầm (`coc_dam`) | 0,77–1,25 | phun nọc, bùn, dịch độc | suối độc |
| Dơi đỏ (`doi_do`) | 0,69–0,86 | hút máu, siêu âm, theo tộc | cơn khát |
| Đốm lửa (`dom_lua`) | 1,44–1,77 | cầu lửa, xoáy, than | bùng cháy |
| Nhện đêm (`nhen_dem`) | 1,01–1,43 | tơ, bẫy, theo tộc | kén tơ |

Đốm lửa có tộc cao 1,77 trên map, nên khi đi theo Cai nó được thu thêm 15%. Không lấy vì cao hơn Cai: lính khiên, cung thủ gai, hồn lạnh, tu sĩ sương, lính xương, kỵ sĩ.

## Cách nó chiến đấu

- Cùng thân, cùng chuyển động, cùng kỹ năng (`Spells.skills_of`) và cùng lối đánh (vờn quanh, giữ xa, bay) như con trên map.
- Chỉ đánh con đang đuổi Cai, không đánh thức bầy đang yên. Đòn của nó không chạm Cai và bạn đường. Vùng cảnh báo dưới đất của nó nhạt màu để không lẫn với đòn của quái.
- Con lớn hết cỡ gây khoảng 15–17% sát thương của Cai, con mới nở khoảng 5% (`Pet.EVEN` cân sáu loài với nhau).
- Trúng đòn của quái thì chịu 35%. Hết máu thì nằm xuống, 16 giây sau dậy với nửa máu, có Cai đứng cạnh thì nhanh gấp đôi.

## Lưu

`bag.brood = {eggs: [{kind, clan, warm}], pets: [{kind, clan, lv, xp, full}], out, keep}`. `Brood.clean` bỏ mọi thứ sai khi đọc. File lưu cũ không có mục này vẫn đọc được.

## Thử

```
godot --headless --fixed-fps 30 --path . res://main.tscn -- quest pets res://maps/c01-m03.json
```

`pets-kho` chỉ thử sổ, ổ, ấp, nuôi, cửa sổ. `pets-soi`, `pets-qua_sat`… thử một loài đi theo và đánh.

Khi sửa thân của một trong sáu loài hoặc vỏ trứng thì chụp lại hình nhỏ: `xvfb-run -a godot --path . --resolution 64x64 -s nan/chup_thu.gd` (ghi `nhan-vat/thu-hinh.res`, không đụng `vat-pham/hinh.res`).

## Trang bị, tương tác và mệnh lệnh (Chủ Tọa, 24/12)

- **Trang bị** (`scripts/tack.gd`, lớp `Tack`): 3 ô vòng cổ / giáp lưng / bùa đeo, 12 món `yp-*`, bậc 0–3. Số cộng thêm: sức đánh, máu, đỡ đòn, hồi đại chiêu, no lâu. Món đang mặc nằm trong sổ của nó: `data.worn`. `Tack.dress(actor, worn)` mặc lên thân.
- Lưới do `nan/do_thu.gd` nặn theo thân từng loài. Ai sửa thân hoặc xương của 6 loài thì chạy lại: `godot --headless --path . -s nan/do_thu.gd -- soi qua_sat coc_dam doi_do dom_lua nhen_dem`; ảnh nhỏ: `nan/chup_do_thu.gd`.
- Có từ đâu: vòng da trong tổ khi nở con đầu tiên; thợ giáp, thợ kim hoàn, tạp hóa; tinh anh rơi (12%). Thả nó đi thì đồ về túi.
- **Tương tác** (`scripts/bond.gd`, lớp `Bond`): đứng cạnh nhấn E: vuốt ve, cho ăn tận tay, mệnh lệnh, đồ nó mang. Độ thân `data.bond` 0–100: Còn lạ, Quen hơi, Thân thiết, Một lòng; 100 thì đánh mạnh hơn 10%.
- **Mệnh lệnh** (phím Y đổi vòng): đi theo (không đánh thức ai), đứng chờ (quá 30 m tự chạy theo), tấn công (lao vào quái trong 7,5 m quanh Cai).
- Thử: `quest pets-tinh`. Ảnh: `nan/chup_thu.gd`.
