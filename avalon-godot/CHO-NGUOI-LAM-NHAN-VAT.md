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
