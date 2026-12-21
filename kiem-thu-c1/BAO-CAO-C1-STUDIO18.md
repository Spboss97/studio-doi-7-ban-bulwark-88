# C1 · Bản vá chuyển sang mã Studio 18 (Claude, 22/12/2026 giờ Việt Nam)

## Kết luận ngắn

- Đã đọc được mã Studio 18 qua Studio18-source-only.zip (SHA-256 47d5bd3ffacfb79829ef1c10f4b216cac09b8d9c40f420d26f7ba279e38f75b1, nguồn ghi là Doi7-Studio-Win64.zip SHA-256 51f01df4…). Tệp gốc trên Drive giữ nguyên.
- Phần mô hình của Studio 18 (app/models17.py) đã tự sửa các lỗi W1 đến W6 của bản 11: 7/7 ca thử mô hình đạt cả trước khi vá, nên không sửa models17.py. Đứt mạng giữa lúc tải vẫn cần chọn "Tải lại" một lần (đúng như DOC-TOI.txt hướng dẫn).
- Phần điều phối và nghiệm thu còn 4 lỗi, đều tái hiện được trên mã Studio 18 và đã sửa. Kết quả: trước khi vá 8/13 ca đúng, sau khi vá 13/13.

## Lỗi còn trong Studio 18 và cách sửa

| Mã | Lỗi | Trước khi vá | Sau khi vá |
|---|---|---|---|
| T1 | Vết trả lời bị cắt khi mất điện làm `actors.send` dừng mỗi lần chạy lại | JSONDecodeError | Cách ly vết dở, hỏi lại, có câu trả lời |
| T2 | Như T1 ở `staff17.specialist` (H10, N11, B12) | JSONDecodeError | Cách ly, hỏi lại, đủ thông số H10 |
| T3 | `staff17.roster` tính hồ sơ chỉ vì có tệp vết, kể cả trả lời bị cắt (finish=length) hoặc không phải JSON | Đủ 19 hồ sơ | Chỉ 17, S05 và G04 bị giữ lại |
| T4 | Một tệp vết hỏng làm sập bước đếm hồ sơ khi nghiệm thu | JSONDecodeError | Bỏ qua tệp hỏng, đếm 18, ghi lý do |
| T5 | Đối chứng: đủ vết hợp lệ (G03, S03 trả JavaScript) | 19 | 19 (không tính sai hồ sơ đúng) |
| T6 | "Tiếp tục lượt dở" qua `boot.workspace('--resume')` gặp vết dở | JSONDecodeError khi đếm | Cách ly 1 vết dở, lượt tiếp tục |
| M1–M7 | Tải và kiểm mô hình (partial rỗng, sai mã, quá cỡ, máy chủ bỏ qua Range, bản sai che bản đúng, báo đủ tệp thiếu, đứt mạng) | Đạt | Đạt (không đổi) |

## Tệp đã sửa (chỉ trong bản sao, theo `ban-va-C1-Studio18.diff`)

- `app/team10/backend.py`: `Agent.ask` ghi vết nguyên tử (tệp tạm, fsync, đổi tên). Vết dở được cách ly rồi hỏi lại; vết đủ của đúng yêu cầu được dùng lại; vết của yêu cầu khác vẫn báo `FileExistsError` như cũ.
- `app/actors.py`: `send` cách ly vết không đọc được thay vì dừng.
- `app/staff17.py`: hàm mới `ready()` thay `Path.exists()` ở 5 chỗ quyết định hỏi lại mô hình; `record()` bỏ qua vết hỏng; `roster()` chỉ tính hồ sơ có vết hợp lệ (finish=stop, trả lời đúng mẫu JSON khi có schema, không rỗng) và ghi `checks/Nghiem-thu-ho-so.json`.
- `app/boot.py`: khi `--resume`, cách ly mọi vết dở trong `traces/` trước khi chạy tiếp.
- `app/team11/doi7_guard.py` (mới): ghi nguyên tử, cách ly, kiểm vết, cổng 19 hồ sơ.

Tệp bị cách ly mang đuôi `.hong-<lý do>-<n>`, không bị xóa, để đối chiếu sau.

## Cách thử lại

```
sh thu18/run18.sh <thư mục app của Studio 18 gốc>   > truoc18.jsonl
sh thu18/run18.sh <thư mục app đã chép ban-va-studio18> > sau18.jsonl
```

Bộ thử tự dựng bản sao trong thư mục tạm, thay mô hình bằng tệp giả vài KB có SHA-256 thật và dùng máy chủ mô hình giả.

## Môi trường thử và phần chưa kiểm

Đã thử: Linux đám mây, Python 3.13, không GPU, không Wine. Chưa kiểm: Windows thật, llama-server và 13,27 GB mô hình thật, Vulkan, giao diện ui/studio.py, các bước ghép game và Node.js (build.py, deploy.py, simulate.cjs), một lượt "Giao việc cho cả đội" đầy đủ 32 phiếu.
