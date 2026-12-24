# Trứng và quái đồng minh

Người làm: Quản lý 1. Mã: `scripts/brood.gd` (sổ, cửa sổ, ấp, nuôi), `scripts/pet.gd` (thân con vật đi theo), `scripts/nest.gd` (ổ trên map), `scripts/nest_house.gd` (Nhà Ấp ở làng và những con ở nhà), `scripts/egg.gd` + `shaders/egg.gdshader` (trứng), `nan/chup_thu.gd` (hình nhỏ). Thử: `quest pets`.

## Người chơi làm gì

1. **Tìm trứng.** Mỗi map có bầy quái nhỏ thì có một ổ trứng cạnh bầy (từ chặng 6 trở đi có thể hai). Nhấn **E** để lấy. Lấy xong, 35 phút sau ổ mới có trứng lại. Quái nhỏ ngã xuống đôi khi để lại trứng: quái thường 2,5%, tinh anh 20%.
2. **Ấp.** Nhấn **O** mở tổ. Cai ủ một quả trong ngực áo. Bình thường 0,25 độ mỗi giây, đứng cạnh lửa trại 1,5, ngồi bên lửa 3. Hạ một con quái thêm 3, vùi tro còn lửa thêm 25. Cần 100 độ (150 với năm tộc mạnh, từ Huyết Nguyệt trở lên).
3. **Nở.** Đủ ấm thì bấm "Cho nở". Trứng rung, nứt dần theo mười bốn mảnh, vỡ ra, con non hiện ra và đi theo luôn.
4. **Nuôi.** Cho ăn từ túi đồ. Mỗi loài có món thích riêng (món đầu trong `Brood.FOODS`). Bụng dưới 20% thì đánh yếu còn 60% và không lớn thêm, nhưng không chết vì đói.
5. **Lớn.** Cấp 1 đến 50, nhưng **không bao giờ quá cấp của Cai**. Bằng cấp Cai thì nó dừng, điểm lớn giữ đầy thanh chờ, Cai lên cấp là nó lên tiếp. Mỗi con quái ngã khi nó đi cùng cho 5 điểm, tinh anh 20, trùm 60; hai con kia trong đội được 40%.

| Tuổi | Cấp | Cỡ so với con trên map | Biết |
|---|---|---|---|
| Mới nở | 1–4 | 42–51% | 1 kỹ năng |
| Đang lớn | 5–9 | 54–67% | 2 kỹ năng |
| Trưởng thành | 10 trở lên | 70–85%, hết cỡ ở cấp 15 | 3 kỹ năng và **U**: đại chiêu của tinh anh cùng loài, hồi 21 giây |

Mang theo được 6 trứng. Có tất cả 12 con, trong đó đội đi theo 3 con; một con đi cùng một lúc, cùng với bạn đường là người nếu có.

## Nhà Ấp ở làng

Có ở 18 nơi: mười trại `cNN-m01`, Sóng Ru, trại đầm lầy, ba thị trấn, ba thành. Chỗ đặt do mã tự tìm (`Brood._yard`): gần bếp trại, có khoảng trống trước lò, không chặn đường và không nhốt ai. Trên bản đồ có hình quả trứng. Đứng trước lò nhấn **E**.

- **Chọn quái:** người giữ tổ có trứng của đủ sáu loài, thuộc hai tộc đang giữ vùng đó. Quả đầu tiên được tặng, các quả sau 200 + 100 × số chương đồng vàng.
- **Ấp nhiều quả:** ba chậu tro ấm, mỗi phút 10 độ, tính theo đồng hồ thật nên vẫn ấm khi Cai đi xa hay tắt game (100 độ mất 10 phút).
- **Quản lý đội:** đổi con nào vào đội ba con, con nào ở lại. Con ở lại đi dạo quanh lò; đứng cạnh, nhìn nó và nhấn **E** để mở trang của nó.
- **Cộng lại điểm:** chỉ làm ở Nhà Ấp, không mất tiền.
- Ở ngoài làng phím **O** vẫn mở sổ để cộng điểm, cho ăn, đổi con đi cùng trong đội ba con.

## Điểm chỉ số

Mỗi cấp được 2 điểm. Một chỉ số không cao hơn cấp của con vật. Điểm sau giá trị ít hơn điểm trước: `n / (n + 15) × mức cao nhất` (`Pet.worth`).

| Chỉ số | Tăng | Cao nhất | 10 điểm | 50 điểm |
|---|---|---|---|---|
| Sức đánh | sát thương | 90% | 36% | 69% |
| Sinh lực | máu | 120% | 48% | 92% |
| Da dày | giảm sát thương phải chịu | 50% | 20% | 38% |
| Nhanh nhẹn | nghỉ ít hơn giữa hai đòn, chạy nhanh hơn, đại chiêu hồi nhanh hơn | 35% | 14% | 27% |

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
- Con lớn hết cỡ chưa cộng điểm gây khoảng 11–13% sát thương của Cai; cấp 50 dồn hết vào sức đánh và nhanh nhẹn thì 25–32%; con mới nở khoảng 5% (`Pet.EVEN` cân sáu loài với nhau).
- Trúng đòn của quái thì chịu 35%. Hết máu thì nằm xuống, 16 giây sau dậy với nửa máu, có Cai đứng cạnh thì nhanh gấp đôi.

## Lưu

`bag.brood = {eggs: [{kind, clan, warm}], beds: [trứng có thêm at, hoặc null; ba chỗ], pets: [{kind, clan, lv, xp, full, team, st: [4 số]}], out, keep, gift}`. `Brood.clean` bỏ mọi thứ sai khi đọc, hạ cấp con nào cao hơn Cai, xoá điểm nếu tổng nhiều hơn số được có. File lưu cũ không có mục này vẫn đọc được.

## Thử

```
godot --headless --fixed-fps 30 --path . res://main.tscn -- quest pets res://maps/c01-m03.json
```

`pets-kho` chỉ thử sổ, ổ, ấp, nuôi, cửa sổ. `pets-nha` thử Nhà Ấp, đội, điểm, giới hạn cấp (chạy trên map làng, ví dụ `res://maps/c01-m01.json`). `pets-soi`, `pets-qua_sat`… thử một loài đi theo và đánh.

Khi sửa thân của một trong sáu loài hoặc vỏ trứng thì chụp lại hình nhỏ: `xvfb-run -a godot --path . --resolution 64x64 -s nan/chup_thu.gd` (ghi `nhan-vat/thu-hinh.res`, không đụng `vat-pham/hinh.res`).

## Trang bị, tương tác và mệnh lệnh (Chủ Tọa, 24/12)

- **Trang bị** (`scripts/tack.gd`, lớp `Tack`): 3 ô vòng cổ / giáp lưng / bùa đeo, 12 món `yp-*`, bậc 0–3. Số cộng thêm: sức đánh, máu, đỡ đòn, hồi đại chiêu, no lâu. Món đang mặc nằm trong sổ của nó: `data.worn`. `Tack.dress(actor, worn)` mặc lên thân.
- Lưới do `nan/do_thu.gd` nặn theo thân từng loài. Ai sửa thân hoặc xương của 6 loài thì chạy lại: `godot --headless --path . -s nan/do_thu.gd -- soi qua_sat coc_dam doi_do dom_lua nhen_dem`; ảnh nhỏ: `nan/chup_do_thu.gd`.
- Có từ đâu: vòng da trong tổ khi nở con đầu tiên; thợ giáp, thợ kim hoàn, tạp hóa; tinh anh rơi (12%). Thả nó đi thì đồ về túi.
- **Tương tác** (`scripts/bond.gd`, lớp `Bond`): đứng cạnh nhấn E: vuốt ve, cho ăn tận tay, mệnh lệnh, đồ nó mang. Độ thân `data.bond` 0–100: Còn lạ, Quen hơi, Thân thiết, Một lòng; 100 thì đánh mạnh hơn 10%.
- **Mệnh lệnh** (phím Y đổi vòng): đi theo (không đánh thức ai), đứng chờ (quá 30 m tự chạy theo), tấn công (lao vào quái trong 7,5 m quanh Cai).
- Thử: `quest pets-tinh`. Ảnh: `nan/chup_thu.gd`.
