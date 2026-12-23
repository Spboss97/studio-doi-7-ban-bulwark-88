# Bộ xương người chuẩn

Người dùng chốt ngày 24/12/2026: "từ giờ trở đi, đây là bộ xương đầy đủ cho tất cả nhân vật người". Đó là xương người "Human" của Rigify trong Blender: **159 xương**. Áp dụng cho Cai, đồng đội, NPC, dân làng và trùm mang dáng người. Quái thú, rắn, rồng không theo bộ này.

Người trong game hiện có 35 xương cơ bản, trong đó 32 xương trùng việc với bộ chuẩn (cột "tên đang dùng"). Phần còn lại phải thêm.

## Luật

1. **Đủ 159 xương, đúng cha con, đúng chỗ** như Rigify (`human.py` trong gói bpy). Xương trong tệp Blender mang tên Rigify.
2. **Trong game giữ tên đang dùng** ở những xương đã có, để động tác, vũ khí, trang bị cũ vẫn chạy. Xương mới lấy tên Rigify, đổi dấu chấm thành gạch dưới (`f_index.01.L` thành `f_index_01_L`), vì Godot không cho dấu chấm trong đường dẫn động tác. Giữ thêm `root`, `itemL`, `itemR` và xương áo, tóc, khăn riêng của từng người.
3. **Một chỗ duy nhất dựng bộ xương:** `nan/human.py` và `nan/bones.py`, do Quản lý 2 làm. Người khác không tự thêm xương ngón hay xương mặt riêng.
4. **Mỗi xương phải kéo được da** (có trọng số). Có xương mà da không theo thì tính là chưa làm. Mỗi điểm da tối đa 4 xương.
5. **Ngón tay nắm cán vũ khí bằng đủ ba đốt**, ngón cái khép ngược chiều. `nan/co_tay.gd` vẫn phải đạt.
6. **Nhân vật cũ:** động tác cũ phải giống trước khi thêm xương. Xương mới đứng yên theo cha nếu động tác không nhắc tới.
7. **Tốc độ:** lưới xa (`nhan-vat/xa/`) không kéo xương mặt và đốt ngón. Đo lại FPS sau khi đổi.

## Danh sách

### Thân (cột sống, hông, ngực): 11 xương

| Có rồi: Rigify = tên đang dùng | Phải thêm |
|---|---|
| spine = `hips`, spine.001 = `spine`, spine.003 = `chest`, spine.004 = `neck`, spine.006 = `head` | pelvis.L, pelvis.R, spine.002, breast.L, breast.R, spine.005 |

### Tay: 8 xương

| Có rồi: Rigify = tên đang dùng | Phải thêm |
|---|---|
| shoulder.L = `claviL`, shoulder.R = `claviR`, upper_arm.L = `armL`, upper_arm.R = `armR`, forearm.L = `foreL`, forearm.R = `foreR`, hand.L = `handL`, hand.R = `handR` | (đủ) |

### Bàn tay: 38 xương

| Có rồi: Rigify = tên đang dùng | Phải thêm |
|---|---|
| thumb.01.L = `thumbL`, f_middle.01.L = `fingL`, thumb.01.R = `thumbR`, f_middle.01.R = `fingR`, f_middle.02.L = `fing2L`, f_middle.02.R = `fing2R` | palm.01.L, palm.02.L, palm.03.L, palm.04.L, palm.01.R, palm.02.R, palm.03.R, palm.04.R, f_index.01.L, f_ring.01.L, f_pinky.01.L, f_index.01.R, f_ring.01.R, f_pinky.01.R, f_index.02.L, thumb.02.L, f_ring.02.L, f_pinky.02.L, f_index.02.R, thumb.02.R, f_ring.02.R, f_pinky.02.R, f_index.03.L, thumb.03.L, f_middle.03.L, f_ring.03.L, f_pinky.03.L, f_index.03.R, thumb.03.R, f_middle.03.R, f_ring.03.R, f_pinky.03.R |

### Chân: 10 xương

| Có rồi: Rigify = tên đang dùng | Phải thêm |
|---|---|
| thigh.L = `thighL`, thigh.R = `thighR`, shin.L = `shinL`, shin.R = `shinR`, foot.L = `footL`, foot.R = `footR`, toe.L = `toeL`, toe.R = `toeR` | heel.02.L, heel.02.R |

### Mặt: 92 xương

| Có rồi: Rigify = tên đang dùng | Phải thêm |
|---|---|
| jaw = `jaw`, lid.T.L = `lidL`, lid.T.R = `lidR`, eye.L = `eyeL`, eye.R = `eyeR` | face, nose, lip.T.L, lip.B.L, ear.L, ear.R, lip.T.R, lip.B.R, brow.B.L, brow.B.R, forehead.L, forehead.R, cheek.T.L, cheek.T.R, teeth.T, teeth.B, tongue, nose.001, lip.T.L.001, lip.B.L.001, chin, ear.L.001, ear.R.001, lip.T.R.001, lip.B.R.001, brow.B.L.001, lid.T.L.001, brow.B.R.001, lid.T.R.001, forehead.L.001, forehead.R.001, cheek.T.L.001, cheek.T.R.001, tongue.001, nose.002, chin.001, ear.L.002, ear.R.002, brow.B.L.002, lid.T.L.002, brow.B.R.002, lid.T.R.002, forehead.L.002, forehead.R.002, nose.L, nose.R, tongue.002, nose.003, ear.L.003, ear.R.003, brow.B.L.003, lid.T.L.003, brow.B.R.003, lid.T.R.003, temple.L, temple.R, nose.L.001, nose.R.001, nose.004, ear.L.004, ear.R.004, lid.B.L, lid.B.R, jaw.L, jaw.R, lid.B.L.001, lid.B.R.001, jaw.L.001, jaw.R.001, lid.B.L.002, lid.B.R.002, chin.L, chin.R, lid.B.L.003, lid.B.R.003, cheek.B.L, cheek.B.R, cheek.B.L.001, cheek.B.R.001, brow.T.L, brow.T.R, brow.T.L.001, brow.T.R.001, brow.T.L.002, brow.T.R.002, brow.T.L.003, brow.T.R.003 |
