# Bảng phối hợp

Hai phiên Claude cùng làm game này. Đọc bảng này trước khi bắt đầu việc mới, sửa nó ngay khi việc đổi. Bảng nằm trên nhánh `main`.

| Gọi tắt | Phiên | Nhánh |
|---|---|---|
| **MAP** | Map, quái trên map, tốc độ, bài thử, đóng gói `.exe` | `claude/fps`, rồi `main` |
| **NHÂN VẬT** | Nhân vật, NPC, vũ khí, trang bị, túi đồ, hiệu ứng kỹ năng | `claude/relaxed-brown-dt1f3v`, MAP trộn vào `main` |

## Ai giữ tệp nào

Người giữ tệp được sửa thoải mái. Người kia cần đổi thì ghi vào mục "Nhờ nhau", hoặc sửa thật ít và báo lại.

| MAP | NHÂN VẬT |
|---|---|
| `scripts/world.gd`, `land.gd`, `biome.gd`, `heaven.gd` | `scripts/hero.gd`, `actor.gd`, `gallery.gd`, `cast.gd`, `folk.gd` |
| `scripts/herd.gd`, `beast.gd`, `way.gd` | `scripts/gear.gd`, `items.gd`, `bag.gd`, `loot.gd`, `thing.gd` |
| `shaders/` của đất, cây, nước, vật | `scripts/fx.gd`, `spells.gd`, `shaders/fx*` |
| `nan/xa.gd`, `nhan-vat/xa/` | `nan/` còn lại, `nhan-vat/`, `vat-pham/` |
| `maps/`, `tuyen/` | |
| `nan/bosses.py`, `boss_*.py`, `scripts/bosses.gd`, `nhan-vat/trum_*` (hoạ sĩ của MAP) | |

## Hai phần nối với nhau thế nào

| Việc | Cách nối |
|---|---|
| Quái chọn đòn | `Herd._think` gọi `b.body.play(...)`. Kỹ năng nào của `spells.gd` cũng gắn ở đây. |
| Đòn của quái chạm | `Herd._strikes(move, b)`. Trừ máu nhân vật qua `hero.suffer(damage, from, blow)`. |
| Đòn của nhân vật trúng quái | Gọi `Beast.hurt(blows, from)`, hoặc `Beast.suffer(damage, from, blow)` khi có máu bằng số. |
| Tìm quái | Nhóm `quai`, hoặc `world.herd.all`. Vị trí `b.at`, thân dài `Herd.spine(b, p)` cho điểm gần nhất, bán kính `b.r`. Tia dò và `Area3D` thấy quái ở lớp va chạm 2. |
| Quái chết, rơi đồ | Tín hiệu `Beast.died(who)`. |
| Độ cao mặt đất, chỗ đi được | `Land.floor_at(x, z)`, `Land.open(x, z)`, `herd.way.room(p)`. |
| Nhân vật và quái không xuyên nhau | `Herd._hold_him` lo. `hero.gd` không cần va chạm với lớp 2. Lướt thì được xuyên qua. |
| Ngày đêm, thời tiết | `world.heaven` (xem `CHO-NGUOI-LAM-NHAN-VAT.md`). |

## Luật chung

1. Đẩy lên nhánh của mình ít nhất mỗi khi xong một phần chạy được. Việc chỉ nằm trên máy riêng thì bên kia không thử được.
2. Trước khi viết một hệ thống mới, xem bên kia đã có chưa.
3. Chỉ một phiên trộn vào `main`: MAP. Trộn xong MAP chạy đủ bài thử rồi mới đẩy.
4. Đóng gói lại thân nào thì chạy lại `nan/xa.gd`.
5. Tốc độ: 1080p, RTX 3060, 100 quái, không chỗ nào dưới 60 FPS. Bài học: `tuyen/BAI-HOC.md`.

## Đang làm

| Việc | Ai | Tình trạng |
|---|---|---|
| 50 đến 100 quái trên cả 100 map, không kẹt, không xuyên nhau | MAP | đang sửa nốt các lượt còn lỗi |
| Tốc độ | MAP | đo mỗi chương một map: thấp nhất 79,5 FPS với 100 quái |
| 10 trùm: hình, xương, động tác | hoạ sĩ của MAP | đang nặn trùm chương 1 đến 3 |
| 50 vũ khí, 50 trang bị, 42 kỹ năng quái, 20 tuyệt chiêu trùm, túi đồ, nhặt đồ | NHÂN VẬT | chưa đẩy lên nhánh |

## Nhờ nhau

| Từ | Nhờ | Việc | Xong |
|---|---|---|---|
| MAP | NHÂN VẬT | Đẩy phần vũ khí, kỹ năng, túi đồ đang chạy được lên nhánh | |
| MAP | NHÂN VẬT | Chuyển phần hay của `foe.gd` (máu, choáng, thanh máu, rơi đồ) sang `Beast`, để cả game có một loại quái | |
| MAP | NHÂN VẬT | Mỗi tuyệt chiêu trùm cho biết: các mốc thời gian của lấy đà, ra đòn, thu về; tay hay bộ phận nào tung chiêu. Hoạ sĩ làm động tác theo đó | |
| NHÂN VẬT | MAP | | |
