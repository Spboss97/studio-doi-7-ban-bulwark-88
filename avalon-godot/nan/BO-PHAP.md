# Bộ pháp, vệt chém, sức nặng: nâng cấp một con trùm

Mẫu đã xong: `boss_05.py` (Red Abbot), `boss_07.py` (Thunder Smith). Đọc hai tệp đó trước.

## Chân và thân (`nan/vu_bo.py`)
- `Way()` là đường đi của cả thân, viết theo từng nhát: `.lunge(t, z, x, back, a, wind)` lao tới, nhát rơi đúng lúc `t`; `.at(t, x, z, a)`; `.spin(t0, t1, n, x, z)` xoay `n` vòng; `.leap(t0, t1, h, x, z)` nhảy; `.home(secs)` về chỗ. Đơn vị: thân `k`, radian, giây.
- `C.bake(tên, danced(m, f, secs, way), secs, ...)`: bàn chân tự bước, đứng yên khi đã đặt xuống, thân nghiêng theo đà. Trong `f` đừng tự dời chân (`feet()`), đừng tự xoay `root`.
- Giữ trong khoảng: `z` tối đa .6, `x` tối đa .35, `a` tối đa .5. Một vòng xoay ít nhất .65 giây. Lao ngang nhau hai bên trong .35 giây thì `x` không quá .15.
- `phase` có bước chân riêng thì để yên; không có thì bọc `danced(m, phase, 2.4)`.
- Thú (nai, rồng, rắn) không dùng `m.leg`: tự viết cho chân của nó, cùng ý: chân đã đặt thì không trượt, thân thật sự lao tới, xoay, chồm, quật đuôi.

## Đòn thường
- Thêm `attack3`, `attack4` (2,4 đến 3 giây, mỗi đòn 2 nhịp, `mk([1.05, ...])`, nhát đầu đúng 1,05 giây). `foe.gd` tự chọn xoay vòng, không ra hai lần liền một đòn.
- Không đổi tên, độ dài, mốc `strike` của động tác cũ.

## Vệt chém và sức nặng (`scripts/heft.gd`)
- `own=dict(..., vet=['itemR'])`: xương có lưỡi, móng hoặc đuôi cắt gió; `finish` tự tìm mũi. Cần chỉ rõ mũi: `('itemR', .45, (x, y, z))` tính từ xương. Bụi chân, đất nứt khi giáng xuống và khi tiếp đất là tự có, nhờ `feet`.
- `own=dict(..., bias=2.5, near=13.)`: để game khỏi bỏ mất chi tiết nhỏ khi nhìn từ xa.

## Tạo hình
- Không phải game cho con nít: màu trầm, bẩn, sờn; không nhựa bóng, không trắng lóa, không màu tươi phẳng. Chi tiết đọc được từ 5 đến 12 mét.
- Không để vật nào lơ lửng, đầu ống hở, mép cụt, mặt giống ma-nơ-canh. Giữ chiều cao và dáng nhìn từ xa; thân 2 phải khác hẳn thân 1 ở 12 mét nhưng còn mặt và vũ khí của nó.

## Thử
`thu_trum.gd` (0 FAULT), `co_tay.gd`, `tuyen/thu-chuyen-dong.py` (0 nặng), `soat_dinh_het.py` cho cả hai thân, rồi một trận `quest san res://maps/cNN-m10.json`.
