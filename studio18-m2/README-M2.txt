STUDIO 18 — M2 = M1-Bulwark88 (ChatGPT, a5cdd069…6c2c) + C4.1 (Claude, 3c842bde…46e3)
Ngày 22/12/2026. Gộp không xung đột: M1 đổi src/engine.js, checks/base.cjs, checks/g1-regression.cjs, checks/production.json; C4.1 đổi src/style.css, checks/g1-browser.py, checks/g1-browser.cjs (mới), apply-studio18-overlay.py (-X utf8).
Kiểm trên Linux: c1-regression 29/29, g1-regression 14/14, CSS tĩnh 4/4, simulate 107.475, chiến dịch Thường 100/100 (0 lần chết), base.cjs tái lập đúng byte, Chromium (Playwright, ảnh thay thế) 4/4, không tràn ở 844x390/960x520/740x360.
Dùng: python -X utf8 apply-studio18-overlay.py Doi7-Studio-Win64.zip Studio18-M2-source.zip output.zip
