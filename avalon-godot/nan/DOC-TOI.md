# Xưởng nặn nhân vật

Mọi nhân vật trong `nhan-vat/` đều được nặn bằng code ở đây: khối đất sét số (SDF), lưới tam giác, xương, trọng số da, động tác, vải và tóc biết đung đưa. Không có ảnh hay mô hình tải về.

## Dựng lại

Cần Python 3.11 trở lên và Godot 4.8.

```bash
pip install numpy scipy scikit-image fast-simplification trimesh embreex
```

```bash
cd nan && python3 people.py && python3 beasts.py
```

```bash
godot --headless --path . -s nan/pack.gd
```

Lệnh thứ hai ghi số liệu thô vào `nan/ra/` (khoảng 330 MB, không đưa lên git). Lệnh thứ ba chạy ở thư mục `avalon-godot`, gói số liệu đó thành `nhan-vat/*.res`. Thêm tên vào cuối lệnh để chỉ dựng vài nhân vật, ví dụ `python3 beasts.py soi` rồi `-- soi soi-00`.

## Các tệp

| Tệp | Việc |
|---|---|
| `clay.py` | đất sét, ống, tấm, khối tiện, lông, tóc |
| `bones.py` | bộ xương, trọng số da, tay chân với tới đích, ghi động tác từng khung |
| `head.py`, `human.py`, `moves.py` | đầu, thân, quần áo, dáng đi của người |
| `people.py` | Cai và 15 NPC |
| `thanh_nien.py` | trai 18 đến 20, dùng chung cho nhiều người bằng `pal` |
| `beasts.py`, `beasts_men.py` | 12 loài quái |
| `quai_bay.py` | quạ sắt, dơi đỏ, đốm lửa (chạy qua `beasts.py`) |
| `linh_bay.py` | đồ đeo thêm của `phu_07`, `phu_08` (gọi từ `rivals.py`) |
| `clans.py` | 11 tộc: mỗi tộc có hình riêng (gạc cây, giáp, băng, than lửa, trăng sao, vương miện...), không chỉ đổi màu |
| `pack.gd` | gói thành tệp Godot, tạo các mức chi tiết theo khoảng cách |
| `../scripts/actor.gd`, `hem.gd` | chạy trong game: chuyển động tác, lò xo cho vải và tóc, vạt áo không lùi vào chân, bớt việc khi ở xa |
| `soat.py` | soát da rách: tìm cạnh bị kéo dài khi xương cử động |
| `do_tay.gd` | đo khuỷu, cổ tay, tay lún vào thân, vũ khí xuyên người, tay đỡ rời cán, trong mọi động tác. Đo cả Cai cầm đồ: `-- cai+vk-kiem_linh+tb-khien_go` |
| `thay.gd` | chỉ thay động tác của một thân đã có, giữ nguyên lưới, màu và lưới xa. Nặn thô cho nhanh: `THO=2.4 RAYS=1 python3 people.py bram`, rồi `-s nan/thay.gd -- bram` |

## Kiểm tra

```bash
python3 nan/soat.py
```

```bash
godot --headless --path . res://bo-suu-tap.tscn -- test
```

Phép thử thứ hai mở đủ 148 nhân vật và quái, soát từng động tác ở 60 khung hình một giây (không giật, không văng xương, vòng lặp khép kín), rồi cho từng con đi, đánh và gục.

## Quy ước

Nhân vật nhìn về +Z, bên trái là +X (đuôi `L`), đơn vị mét. Trong game chỉ cần:

```gdscript
var a := Actor.make("soi", 3)   # Lang xám · Tro Đỏ
add_child(a)
a.pace = a.speed_of("run")      # tự chuyển giữa đứng, đi, chạy
a.play("attack1")               # tín hiệu struck báo đúng lúc đòn chạm
a.die()
```

## Lưới nhẹ cho tầm nhìn xa

Sau khi đóng gói thân nào, làm lại lưới nhẹ của thân đó:

```bash
godot --headless --path . -s nan/xa.gd
```

Vì sao, và các bài học khác: [BAI-HOC.md](../tuyen/BAI-HOC.md).

## Làm mềm và chữa lỗi chuyển động

Quái, tinh anh, boss phụ: sau `pack.gd` và `xa.gd` chạy `python3 nan/mem.py TÊN`, rồi `python3 nan/lanh.py TÊN`, rồi dò lại bằng `python3 tuyen/thu-chuyen-dong.py TÊN`. Xem đầu mỗi tệp để biết nó làm gì.
