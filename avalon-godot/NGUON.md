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
