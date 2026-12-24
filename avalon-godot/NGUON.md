# Nguồn

Toàn bộ mô hình, màu, shader, chuyển động và nhân vật trong dự án này được tạo bằng code trong `scripts/`, `shaders/` và `nan/`.
Các tệp `nhan-vat/*.res` (hình, xương, động tác của 16 nhân vật và 132 quái) do `nan/` nặn ra, không tải từ đâu về; cách dựng lại nằm trong `nan/DOC-TOI.md`.
Không dùng ảnh, mô hình hay âm thanh của người khác.

- Godot 4.8: giấy phép MIT, https://godotengine.org

## Model người

- "Peasant Girl", Adobe Mixamo: thân dì Carys (`nhan-vat/carys.res`, `carys_vai.png`, `carys_go.png`), đã đổi màu, tóc, váy và khăn. Mixamo cho dùng trong game, không cho phát lại tệp gốc rời.

## Thư viện Python chỉ dùng lúc nặn (không đi kèm game)

numpy, scipy, scikit-image (BSD-3), fast-simplification, trimesh, embreex (MIT). Chạy game không cần Python.

## Plugin (thư mục `addons/`, cài bằng `cai-plugin.ps1`)

| Plugin | Bản | Giấy phép | Dùng để |
|---|---|---|---|
| Dialogic | 2.0-alpha-20 | MIT | hội thoại, cốt truyện |
| Phantom Camera | 0.12.1.1 | MIT | camera điện ảnh |
| Beehave | 2.9.3 | MIT | trí tuệ quái và NPC |
| GLoot | 3.0.2 | MIT | túi đồ |

## Nhạc nền và tiếng phố (`am/nhac-co-*`, `am/canh-pho-*`, `am/canh-xom-*`, chuông, búa, vó ngựa, tiếng rao)

- Tiếng do `tuyen/nhac-co.py` và `tuyen/tieng-pho.py` tính ra (numpy, scipy); tiếng người từ espeak-ng, chồng nhiều giọng và làm mờ. Không có bản thu nào của người khác.
- Giai điệu: 20 điệu từ thế kỷ 13 tới 1651 (L'homme armé, Schiarazula Marazula, Greensleeves, Belle qui tiens ma vie, La Mourisque, Folia, Machaut, Neidhart, Encina, Henry VIII...; ghi ở `scripts/songs.gd` và `tuyen/nhac-co.json`): tác giả mất đã nhiều thế kỷ. Chỉ đọc cao độ và trường độ của nốt từ kho ABC của John Chambers (trillian.mit.edu) và các bản Frank Nordberg chép trong đó; hòa âm, bè hai và phối khí làm mới.
- `am/nhac-ai-*` (khi có): các bài trên, ACE-Step 1.5 phối lại bằng `tuyen/nhac-ai.py`.
- `am/nhac-danh-*`, `am/nhac-trum-*` (ACE-Step 1.5), `am/sam-*` và `am/canh-*` trừ `canh-pho-*`, `canh-xom-*` (Stable Audio 3 Small SFX): tự làm trên máy chủ dự án bằng `tuyen/nen-tran.py`, lời mô tả nằm trong tệp đó.

## Tiếng boss, boss phụ, tinh anh và nguyên tố (`am/trum/*`)

- `tuyen/tieng-trum.py` tính ra toàn bộ (numpy, scipy). Không có bản thu nào của người khác.
