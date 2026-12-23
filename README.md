# studio-doi-7-ban-bulwark-88

Mã nguồn **Studio 18 – bản M2** của Đội 7 Studio (game "Mười hồi chuông Avalon"):
bản M1-Bulwark88 của ChatGPT gộp với bản sửa C4/C4.1 của Claude.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `studio18-m2/` | Mã nguồn M2 (127 mục trong `MANIFEST-PATCHED.json`), các bản vá `.diff`, `apply-studio18-overlay.py`, `README-M2.txt` |
| `tools/` | `g1-browser.cjs` (thử trình duyệt G1 bằng Node Playwright), `clip.cjs` (đo nút bị tràn), `summ.py` |
| `kiem-thu-c1/` | Bộ thử 13 ca của Claude (`thu18/`); `cases18.py` đã sửa fixture `trace()` (thêm `repo`, `id`, `request.model`), bản gốc là `cases18.orig.py` |
| `avalon-godot/` | Bản 3D bằng Godot 4.8: trại bên đầm lầy, Cai, 15 NPC và 132 quái có xương và động tác, phòng trưng bày (`Bo-suu-tap.bat`), 50 vũ khí, 50 trang bị, đồ nhặt và toàn bộ kỹ năng (`Kho-do.bat`, `VU-KHI-VA-DO-NHAT.md`), xưởng nặn (`nan/DOC-TOI.md`) |
| `ket-qua/` | Kết quả kiểm thử (JSON/JSONL) và ảnh chụp Chromium |

Không lưu: file zip Windows (mô hình, runtime), HTML đã build, thư mục `build/`, `__pycache__`.

## Các thay đổi

- **M1-Bulwark88** (ChatGPT): tầm sát thương của bulwark `d<151` → `d<88` trong `src/engine.js`.
- **C4** (Claude):
  - `src/style.css`: sửa `.armory .brow` hiển thị 11px trên màn hình nhỏ.
  - `src/style.css`: sửa nút Thuốc tràn 2–3px ở 844x390 và 740x360.
  - `checks/g1-browser.py`: tìm Chromium hệ thống và chờ `story` sẵn sàng.
- **C4.1** (Claude): `apply-studio18-overlay.py` chạy `rebuild_snapshot.py` với `-X utf8`, sửa lỗi cp1252 trên Windows.

## Kết quả kiểm thử M2

**Linux:**
- c1-regression 29/29
- g1-regression 14/14
- CSS tĩnh 4/4
- simulate 107.475 phép kiểm
- campaign 100/100, 0 chết
- Chromium 4/4, không tràn ở 844x390, 960x520, 740x360

**Windows (RTX 3060, Vulkan):**
- PACKAGE OK, PREFLIGHT OK
- `--job`: CHECKED 19/19 hồ sơ, gate allow, 32/32 lượt trên Vulkan, 0 fallback

Việc còn mở: CRLF của `base.cjs` trên Windows (hash khác nhưng nội dung khớp sau khi chuẩn hoá LF). Gợi ý: ghi với `newline='\n'`.
