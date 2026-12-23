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
