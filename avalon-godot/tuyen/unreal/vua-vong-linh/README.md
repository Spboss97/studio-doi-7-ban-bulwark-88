# Vua Vong Linh, bản 03: xương, chuyển động và kỹ năng làm lại

Mô hình gốc (390 MB, 2.957.076 tam giác, ảnh 4K) nằm ở `E:\AI\Vua-Vong-Linh-V2` và không bị sửa. Ở đây chỉ có xương, trọng số, chuyển động, trang xem; không chứa lưới hay ảnh của mô hình.

| Tệp | Việc |
|---|---|
| `xuong_moi.py`, `xuong.json`, `xuong-cu.json`, `manh.json` | bộ xương mới 224 khớp và trọng số, tính từ chính điểm, UV và trọng số trong tệp `.glb` cũ |
| `vat_ly.py`, `chieu.py`, `giai.py` | giải 25 chuyển động: chân bám đất, tay với bằng IK, vải, tóc, tua đai rơi theo vật lý |
| `dong_bo.py`, `dong-tac.npz`, `khung-hinh.json` | chuyển động đã nén |
| `ghep.py <glb cũ> <thư mục ra>` | ghép vào mô hình, giữ nguyên lưới và ảnh; ghi `Model`, `Preview`, `QA`, trang xem |
| `lam_blend.py <bpy> <glb> <blend>` | tệp Blender, xương chia nhóm |
| `trang/` | trang xem: `luc.src.js` lực tác động, `hon.src.js` hiệu ứng 20 kỹ năng |

Tên động tác, số khung và khung gây sát thương giữ nguyên như bản 02 (`QA/Skills.csv`). Tên xương cũ của thân, tay, chân, ngón, đầu giữ nguyên; xương vải đổi tên (`Shroud_a0`…), tóc có 5 khớp, thêm khuỷu, gối, xoay cẳng tay, ba lá giáp hông.

**Giấy phép:** khung người bên trong lấy từ "Knight Artorias" của Catholomew (Sketchfab, CC-BY-NC 4.0): không được bán trong game thương mại cho tới khi thay phần đó.
