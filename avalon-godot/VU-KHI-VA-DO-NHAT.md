# Vũ khí, trang bị, đồ nhặt và kỹ năng

## Có gì trong game

| Loại | Số lượng | Ở đâu |
|---|---|---|
| Vũ khí | 50, chia 6 loại: thương, kiếm, vũ khí nặng, song dao, cung, trượng. Có 10 di vật của 10 chương (bậc Thần thoại) | `vat-pham/vk-*.res`, nặn ở `nan/arms.py` |
| Trang bị | 50: khiên, mũ, giáp, găng, ủng, áo choàng, hộ phù | `vat-pham/tb-*.res`, nặn ở `nan/gear.py` |
| Đồ dùng, rương, thùng | thuốc, thảo dược, đồng vàng, quặng, mảnh chuông, chìa khóa… | `vat-pham/vp-*.res` |
| Kỹ năng | đòn kết của 6 loại vũ khí, sóng chuông và 10 cộng hưởng, 42 chiêu quái, 20 tuyệt chiêu và 10 đòn nối của trùm | `scripts/spells.gd`, `scripts/fx.gd`, `shaders/fx*` |

Xem tất cả ở **Kho vũ khí và kỹ năng**: chạy `Kho-do.bat`, hoặc trong game bấm **G** rồi **K**.

## Phím khi chơi

| Phím | Việc |
|---|---|
| W A S D hoặc mũi tên | đi; giữ Shift để chạy |
| Chuột trái, Space, J | đánh; ba đòn liên tiếp thì đòn thứ ba mạnh nhất |
| Q, K | rung chuông: đẩy lùi, làm choáng quái xung quanh |
| C, L | lướt |
| E | nói chuyện, mở rương, nhặt đồ |
| H, X | uống thuốc |
| I, B | túi đồ: mặc, tháo, rèn, rã |

## Đặt đồ và trùm lên một map

Map không ghi gì thì đồ được giấu theo cùng một luật, lần nào vào cũng ở đúng chỗ cũ. Muốn tự đặt thì thêm vào tệp `maps/*.json`:

```json
"king": [16.6, 0.3],
"loot": [
  ["vk-kiem_linh", -8.2, 1.5, 0.4],
  ["vp-ruong_sat", 4.0, 2.2, 1.57, ["vk-kiem_dot", "vp-thuoc_mau"]],
  ["vp-ruong_vang", 12.0, -3.0, 0.0, 2]
]
```

Mỗi món: mã, x, z, góc xoay, rồi danh sách đồ bên trong hoặc một số may mắn từ 0 đến 3. Bỏ trống thì đồ được chọn ngẫu nhiên.

## Gọi từ code

| Việc | Viết thế nào |
|---|---|
| Đánh một con quái | `beast.suffer(sat_thuong, tu_dau, don)` |
| Quái chết | tín hiệu `Beast.died`, hoặc `herd.fell` cho cả đàn |
| Quái ngừng tấn công (đang nói chuyện, mở túi) | `Spells.peace = true` |
| Chiêu của quái | `Spells.mob("rend", tu, den, mau, than)`; quái biết chiêu nào: `Spells.skills_of(loai, he)` |
| Tuyệt chiêu của trùm | `Spells.king("meteor", tu, den)`; đòn nối: `Spells.counter(chuong, tu, den)` |
| Rơi đồ | `adventure.scatter(["vp-dong_vang", "vk-kiem_linh"], vi_tri)` |
| Cho Cai cầm hoặc mặc | `Gear.fit(actor, ["vk-giu_thanh", "tb-mu_da"], muc_ren)` |

Nhóm trong cảnh: `quai` và `prey` là những gì Cai đánh trúng được, `loot` là đồ nằm trên đất.

## Thử

```bash
godot --headless --path . --fixed-fps 30 -- quest            # nhặt, rương, 12 loài dùng hết chiêu, trùm, 50 vũ khí
godot --headless --path . --fixed-fps 30 res://kho-do.tscn -- test      # 232 mục của kho đều hiện và đánh được
```

`quest` chia được bốn phần chạy cùng lúc: `quest finds`, `quest foes`, `quest king`, `quest blows`. Kho cũng vậy: `test 1/3`, `test 2/3`, `test 3/3`.
