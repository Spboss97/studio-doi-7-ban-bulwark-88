# Chúa Tể Vực Sâu: nặn mới, có xương, 26 động tác, 20 kỹ năng

Nặn từ đầu theo 8 ảnh mẫu của chủ dự án. Thân, xúc tu, vây, giáp, vỏ ốc, vỏ hà đều là công thức, không lấy lưới hay ảnh của ai.

- 631.634 tam giác, 196 xương, cao khoảng 3,4 m, 11 bộ texture riêng: da thân, da tay chân, da đầu, cánh vây, đồng vai tay, đồng hông, vải rách, vỏ hà, vuốt, ngọc, mắt. Mỗi bộ có màu, normal, nhám/kim loại/bóng khe (ảnh lớn 4096).
- 1 đơn vị trong công thức = 0,36 m; trong `.glb` trục y lên, mặt nhìn về +z.
- Mỗi xúc tu mặt có 4–6 xương, mỗi gân cánh 3 xương, vải trước và sau là lưới 5 × 4 xương, giáp hông có xương riêng nhường chỗ cho đùi.

## Dựng lại
```
python dung.py <thư mục tạm> <thư mục ra> <số tiến trình>
python lam_blend.py <thư mục bpy hoặc thư mục trống> <ra>/Model/VucSau.glb <ra>/Model/VucSau.blend
```
Cần numba, scikit-image, xatlas, fast-simplification, scipy, pillow (cài vào `thu-vien` cạnh `dung.py`, hoặc chỉ chỗ khác bằng biến `THU_VIEN`). Dừng giữa chừng thì chạy lại, nó làm tiếp.

| Tệp | Việc |
|---|---|
| `nen.py`, `than.py` | công thức hình và chất liệu, 44 mảnh |
| `da.py`, `trai.py`, `nuong.py` | lấy lưới, trải UV, nung texture |
| `xuong.py`, `chieu.py`, `vat_ly.py`, `dong_tac.py` | xương và trọng số, 26 động tác, chân bám đất, tay tránh thân và đùi, vật lý xúc tu và vải; kết quả nằm trong `dong-tac.npz` |
| `ghep.py`, `lam_blend.py` | ra `.glb`, dữ liệu trang xem, `.blend` |
| `kiem.py`, `thu_luc.cjs`, `thu_godot.gd` | soát đâm xuyên, lún sàn, trượt chân, mối nối với Idle; thử lực trên trang; thử trong Godot |
| `trang/` | trang xem: `luc.src.js` lực, `nuoc.src.js` hiệu ứng, `Skills.csv` tên chiêu và khung ra đòn; `gom.cjs` đóng gói |

## Đã đo
- Chân trụ trượt 0 cm (S08 cố ý xoay trên mũi chân). Đi 1,15 m/s, chạy 3,7 m/s. Mọi động tác trừ Die bắt đầu và kết thúc ở thế Idle.
- Godot 4.8: đủ 196 xương, 26 động tác, vị trí khớp từng xương dưới 1 mm.
- Còn chạm nhẹ: ngón tay sượt đùi 5–14 cm ở vài khung khi khuỵu thấp, gốc màng cánh cấn vào bắp vai sau 10–18 cm khi vung tay; lúc nằm chết giáp hông lún sàn khoảng 13 cm.
- Chưa làm: sát thương, máu, đưa vào Godot game hay Unreal.
