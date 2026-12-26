# Bọ Cạp Lăng Mộ: nặn mới, có xương, 26 động tác, 20 kỹ năng

Nặn từ đầu theo 8 ảnh mẫu của chủ dự án: mỗi mảnh vỏ, mỗi đường vàng, mỗi chữ khắc là một công thức, không lấy lưới hay ảnh của ai. Không dùng mô hình tải về.

- 623.596 tam giác, 66 xương, 9 bộ texture riêng: đá thân, đá chân càng, vàng thân, vàng chân càng, khớp, men lam, mắt, ngòi độc, răng. Mỗi bộ có màu, normal, nhám/kim loại/bóng khe (ảnh lớn 4096).
- 1 đơn vị trong công thức = 0,5 m; trong `.glb` trục y lên, mặt nhìn về +z.
- Vỏ cứng: mỗi mảnh bám đúng một xương, nên giáp không bị kéo méo.

## Dựng lại
```
python dung.py <thư mục tạm> <thư mục ra> <số tiến trình>
python lam_blend.py <thư mục bpy hoặc thư mục trống> <ra>/Model/BoCap.glb <ra>/Model/BoCap.blend
```
Cần numba, scikit-image, xatlas, fast-simplification, scipy, pillow (cài vào `thu-vien` cạnh `dung.py` cũng được). Dừng giữa chừng thì chạy lại, nó làm tiếp.

| Tệp | Việc |
|---|---|
| `nen.py`, `than.py`, `hoa_van.py` | công thức hình, từng mảnh thân, hoa văn và chữ khắc |
| `da.py`, `trai.py`, `nuong.py` | lấy lưới, trải UV, nung texture |
| `xuong.py`, `chieu.py`, `dong_tac.py`, `va_cham.py`, `gop.py` | xương, 26 động tác, giải chuyển động (chân bám đất, đuôi và càng tự tránh thân và sàn), gộp vào `dong-tac.npz` |
| `ghep.py`, `lam_blend.py` | ra `.glb`, dữ liệu trang xem, `.blend` |
| `kiem.py`, `noi.py`, `thu_luc.cjs`, `thu_godot.gd` | soát mảnh đâm nhau và lún sàn, soát mối nối, thử lực trên trang, thử trong Godot |
| `trang/` | trang xem: `luc.src.js` lực, `cat.src.js` hiệu ứng, `Skills.csv` tên chiêu và khung ra đòn |

## Đã đo
- Chân trượt 0 ở 25 động tác, tối đa 0,5 cm ở S20. Mọi động tác trừ Die bắt đầu và kết thúc đúng thế Idle.
- Godot 4.8: 66 xương, 26 động tác, vị trí khớp từng xương.
- Các mảnh chạm nhẹ ở vài khung: thường 5–10 cm trên con vật rộng khoảng 4 m, chủ yếu cẳng càng với chân trước. Khi chui cát (S09) đuôi cuộn sát thân lúc đã khuất dưới đất.
- Chưa làm: sát thương, máu, đưa vào Godot game hay Unreal.
