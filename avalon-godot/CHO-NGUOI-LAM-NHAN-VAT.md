# Dành cho người làm quái, NPC và nhân vật chính

Map để sẵn chỗ trống. Vào map xong, tìm các điểm `Marker3D` theo nhóm:

| Nhóm | Là gì | Số lượng |
|---|---|---|
| `cho_quai` | chỗ đứng của quái, đã tránh nước và vật cản | 10 mỗi map, 4 ở map trùm |
| `cho_nguoi` | chỗ đứng của NPC, `get_meta("canh")` cho biết họ đứng cạnh gì (`stall`, `forge`, `campfire`…) | tối đa 3, ở màn 1 của mỗi chương |
| `cho_trum` | giữa sân trùm | 1, ở màn 10 |
| `cho_vao`, `cho_ra` | chỗ nhân vật vào và ra | 1 |

```gdscript
for cho in get_tree().get_nodes_in_group("cho_quai"):
    var quai = preload("res://quai/soi.tscn").instantiate()
    add_child(quai)
    quai.global_position = cho.global_position
```

Các hàm có sẵn trong `scripts/land.gd`:

- `Land.floor_at(x, z)`: độ cao mặt đất hoặc mặt cầu. Đặt chân theo số này.
- `Land.open(x, z)`: đúng nếu đi được, sai nếu là nước sâu, dung nham, vách đá hoặc ngoài map.
- `Land.depth(x, z)`: độ sâu của nước, lớn hơn 0 là đang ở dưới nước.

Vật cản là `StaticBody3D`, nên `CharacterBody3D` với `move_and_slide()` sẽ không đi xuyên. Quái và NPC nên dùng hình va chạm bán kính 0,3 m trở lên.
Nhân vật mẫu ở `scripts/hero.gd` chỉ để đi thử, cứ thay bằng nhân vật thật.
Tên map và thứ tự: `maps/danh-sach.json`. Mỗi map là một file `maps/cCC-mMM.json` (CC: chương, MM: màn).

## Ngày đêm và thời tiết (quái, NPC và nhân vật có thể hỏi)

Mỗi map có một nút `Heaven` (`scripts/heaven.gd`), lấy bằng `get_tree().current_scene.heaven`.

| Hỏi gì | Viết thế nào |
|---|---|
| Mấy giờ (0 đến 24) | `heaven.hour` |
| Đang là đêm? | `heaven.is_night()` |
| Thời tiết đang có | `heaven.kind` (ví dụ `"mua"`, `"bao_tuyet"`) |
| Đất ướt bao nhiêu (0 đến 1) | `heaven.wetness` |
| Tối bao nhiêu (0 đến 1, tính cả nhật thực) | `heaven.dark` |

Ba tín hiệu để nghe: `night_came`, `day_came`, `weather_changed(kind)`. Ví dụ, sói chỉ ra khỏi hang ban đêm:

```gdscript
var heaven = get_tree().current_scene.heaven
heaven.night_came.connect(func(): show())
heaven.day_came.connect(func(): hide())
```

Trùm muốn gọi bão: `heaven.turn_to("dong", 3.0)` (đổi trong 3 giây).

Giờ bắt đầu, thứ tự thời tiết và ý tưởng của từng map nằm trong `maps/troi.json`, sửa bằng Notepad được. Một ngày đêm trong game dài 12 phút, mỗi kiểu thời tiết kéo dài 100 giây; hai số này ở đầu `scripts/heaven.gd`.
Khi chơi thử: phím **T** tua 1 giờ, phím **R** đổi sang thời tiết kế tiếp.

## Giữ game nhanh

Đọc [tuyen/BAI-HOC.md](tuyen/BAI-HOC.md), mục "Người làm quái, NPC và nhân vật chính". Yêu cầu: 100 quái trên map, RTX 3060, 1080p, không chỗ nào dưới 60 FPS.
