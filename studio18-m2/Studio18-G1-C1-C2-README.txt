STUDIO 18 — G1+C1+C2-fix — SOURCE-ONLY REVIEW CANDIDATE
Ngày 22/12/2026 (Việt Nam)
Nguồn: Doi7-Studio-Win64.zip (SHA-256 51f01df452073681925640e3f24e13e6773621c7da3ec2ecba5e0ad152c1bbcf).
Bản C1 tham chiếu: Doi7-C1-Claude-ban-va.zip (SHA-256 9396ae9aa0639d925f54c59dbc62aa0a4544a09a507e9ea1b32a3adc225d5e89).
Không có EXE/DLL, runtime, GGUF, PNG base64. Không ghi đè gói gốc. Không phải bản Windows đã nghiệm thu.
Patch: Studio18-G1-C1-C2.diff (đầy đủ diff của tệp mã, test, manifest sản xuất). QA: qa18/*.json, bao gồm before/after, báo cáo quay vòng, mô phỏng, kiểm cấu trúc, giới hạn Chromium.
Kiểm thử tự lập:
  cd Doi7-Studio/app
  node checks/g1-regression.cjs
  python checks/c1-regression.py
  python checks/g1-css-static.py
  node simulate.cjs
  node simulate.cjs --campaign
G1: sửa nguồn CSS/JS, hitbox, tọa độ rơi, lượt nạp phòng trùm, pose dash và phản kích. Làn đỏ giữ cấu trúc đối xứng: drawLane và inside cùng hình học; không tự chuyển đòn cân xứng thành một chiều vì vùng cảnh báo thực sự vẽ cả hai phía.
C1: không chép đè bản 11; chuyển atomic/quarantine/trace validation/model search/retry/resume sang Studio 18. Cổng nghiệm thu đếm vết theo đường chạy thật; T08/M09 mỗi người 1–3 phiếu tuyển ban đầu và khi không đạt còn tối đa 12 phiếu đề lẻ (4×3). 32 phiếu là số liệu lượt Avalon 17 đã ghi, không thể khóa tổng cố định cho Studio 18. G03/S03 code thô được kiểm tra bằng inspector chứ không buộc là JSON. Cổng kiểm thử dùng dữ liệu tổng hợp, không phải phiếu mô hình thật.
Nếu có original.zip đúng hash: python apply-studio18-overlay.py original.zip Studio18-G1-C1-C2-source.zip output-new.zip
Công cụ này tái ghép HTML bằng PNG nguyên gốc, tái tạo inventory/hash, sao chép runtime gốc vào một ZIP mới. Không chạy Windows hay tải mô hình. Bản đầy đủ phải kiểm tra Windows, Wine, GPU và mô hình trên máy trước khi phát hành.
Chưa xác thực Chromium: executable /usr/lib/chromium/chromium không tồn tại. Cần chạy python checks/g1-browser.py <full HTML> trong môi trường có chromium và playwright, kiểm clipping 844x390, 960x520 / VI, EN. Kiểm tra tĩnh CSS không thay thế kiểm thử giao diện.

C2-fix: --job tự tiếp tục lượt chưa có HOAN-TAT.txt; --resume có thể chọn lượt HOLD chưa xuất một cách rõ ràng. Cả hai ưu tiên thư mục có vết thay vì thư mục rỗng mới hơn; nếu chưa có vết ở tất cả ứng viên, chọn lượt mới nhất. Không xóa bản HOLD/CHECKED cũ. Không cần DOI7_LUOT_MOI=1 để vượt HOLD.
C2 regression: 19/22 (3 lỗi tái hiện trên bản G1+C1) -> 22/22 sau vá (4 ca mở rộng, gồm C_resume_after_hold). qa18/c2-*.json là kết quả mới; qa18/c1*.json là lịch sử. Chưa kiểm Windows/GPU/GGUF/Chromium.
Studio18-C2-fix.diff là patch bổ sung so với G1+C1 (không dùng cả 2 diff trên cùng một nguồn).

C3-fix (Claude, 22/12/2026): lượt lỗi do ngoại lệ sau staff17.work (đội chưa đủ/luật chưa đạt, assemble, job_test, audit/evidence_gate) ghi HOAN-TAT.txt status FAILED kèm stage và error, nên --job mở lượt mới thay vì lặp lại cùng vết và seed. Ngoại lệ bên trong staff17.work (server/kết nối) và KeyboardInterrupt/SystemExit/mất điện không ghi dấu, vẫn là lượt gián đoạn để --job/--resume tiếp tục. --resume ưu tiên lượt gián đoạn có vết trước lượt HOLD/FAILED chưa xuất, rồi mới đến lượt HOLD/FAILED. manager18 coi FAILED là thất bại.
C3 regression: 25/29 trước vá -> 29/29 sau vá (7 ca mới: C_failed_team/build/job_test, C_interrupt_work/build/job_test, C_resume_prefers_interrupted). Studio18-C3-fix.diff là patch bổ sung so với G1+C1+C2 (patch -p1 trong Doi7-Studio/app). inventory.json chưa cập nhật hash; dùng apply-studio18-overlay.py để tái tạo.
