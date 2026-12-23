# Nhân viên dựng map Godot

Đã nhận: **Qwen3-8B (Q4_K_M)**, chạy trên RTX 3060. Việc: thiết kế bố cục (khu nào có gì). `do_dac.py` tính toạ độ, Godot chấm.

| Ứng viên | Chợ cá | Lò rèn hoang | Bến đò | TB | |
|---|---|---|---|---|---|
| Qwen3-8B, lần 1 | 86 | 96 | 98 | 93 | đậu |
| Qwen3-8B, lần 2 | 90 | 98 | 96 | 95 | đậu |
| Qwen3.5-9B | 76 | 91 | 85 (thiếu cây đổ) | 84 | trượt |
| Qwen2.5-Coder-7B | 81 (thiếu sạp) | 85 | 78 | 81 | trượt |
| Qwen3-4B | 56 (thiếu sạp, thùng) | 93 | 86 | 78 | trượt |
| Bốc thăm, 8 lượt | | | | 64–79 | trượt |

Đậu khi cả ba đề từ 85 điểm trở lên, đi được trọn đường và không thiếu loại vật nào của đề. Mỗi đề được sửa tối đa 3 lượt.
Lần 2 dùng luật xếp cây và đèn mới. Không giao cho nhân viên này việc tính toạ độ: ở đề đó cả bốn ứng viên đều 0 điểm.

Thi lại: `thi-cung-luc.ps1` (tất cả), `thi-cung-luc.ps1 3` (chỉ người đã nhận; đậu thì chép map vào `maps/`).

## 100 map (12/2026)

Khung địa hình (15 kiểu, `khung.py`), đề bài (`de_bai.py`), máy đo toạ độ (`lam_map.py`) và cảnh vật do Claude viết. Qwen3-8B thiết kế bố cục 99 map: khu nào có gì, xếp thế nào. Map còn lại, Trại Đầm Lầy, do Claude dựng tay.

| | Đạt | Điểm TB | Đồ đi cùng nhau hợp lý |
|---|---|---|---|
| Qwen3-8B | 99/99, tối đa 3 lượt sửa mỗi map | khoảng 96 | 60–83 |
| Bốc thăm | 97/99 | 95,9 | 69 |

Nói thật: điểm chấm không cho thấy nhân viên hơn bốc thăm bao nhiêu, vì khung và máy đo đã lo phần lớn. Nhân viên chỉ hơn ở cột cuối, và không phải ở mọi chương.
Bản bố cục nằm ở `tuyen/bo-cuc/`; dựng lại cả 100 map từ đó: `lam-map.ps1 --lay 1-10`.

**Đọc trước khi làm:** [BAI-HOC.md](BAI-HOC.md), phần 1, phần 2 và mục "Nhân viên dựng map". Người viết đề bài đưa các luật đó vào đề.
