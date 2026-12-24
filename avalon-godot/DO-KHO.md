# Bốn mức độ khó

Chọn ở màn hình đầu, góc phải trên. Trò chơi nhớ lựa chọn. Đổi mức thì có hiệu lực từ map mở kế tiếp.

Mọi con số nằm trong `scripts/grade.gd`. Vòng báo đòn dài như nhau ở cả bốn mức: ai nhìn thấy và tránh thì không trúng.

## Mỗi mức đổi gì

| | Dễ | Trung bình | Khó | Siêu khó |
|---|---|---|---|---|
| **Quái:** máu | ×0,8 | ×1 | ×1,3 | ×1,7 |
| Quái: đòn | ×0,6 | ×1 | ×1,4 | ×2 |
| Quái: nghỉ giữa hai đòn | ×1,35 | ×1 | ×0,85 | ×0,7 |
| Quái: tầm nhìn | ×0,85 | ×1 | ×1,1 | ×1,2 |
| Quái: số con áp sát cùng lúc | bớt 1 | như cũ | thêm 1 | thêm 2 |
| Quái: số con trên map | như cũ | như cũ | thêm 10% | thêm 20% |
| **Tinh anh**, nhân thêm: máu | ×1 | ×1,1 | ×1,45 | ×1,9 |
| Tinh anh, nhân thêm: đòn | ×1 | ×1,1 | ×1,5 | ×1,3 |
| Tinh anh, nhân thêm: nghỉ | ×1 | ×1 | ×0,8 | ×0,65 |
| **Trùm và trùm phụ:** máu | ×0,7 | ×0,85 | ×1 | ×1,25 |
| Trùm: đòn | ×0,6 | ×0,8 | ×1 | ×1,3 |
| Trùm: nghỉ giữa hai chiêu | ×1,4 | ×1,15 | ×1 | ×0,8 |
| Trùm: nối chiêu khi nổi giận | không | 25% | 45% | 65% |
| Trùm: nổi giận khi nào | không bao giờ | còn nửa máu | còn nửa máu | ngay từ đầu |

- Trùm ở mức **Khó** là đúng mức chủ dự án đã duyệt ngày 24/12. Quái ở mức **Trung bình** là mức cũ của quái.
- Trùm chương nổi giận khi sang thanh máu thứ hai, trùm phụ khi còn nửa máu.
- Vua Không Tên có bộ chiêu riêng: ông đổi theo máu, đòn, nghỉ và nối chiêu, không ngắm đón đầu.

## Kết quả đo

@@BANG@@

Bot có đồ đúng chương, 3 bình máu, một mạng. Bot không dùng đồng đội, nấu ăn hay luật riêng của từng trùm.

## Đo lại, chỉnh lại

```bash
python3 tuyen/thu-do-kho.py tinh-anh quai trum --lot 2 --ra ket-qua.jsonl
```

- Chỉ một nhóm: `tinh-anh`, `quai` hoặc `trum`. Chỉ một mức: `--kho 3`. Trùm với tay giỏi: `--ne 90`.
- Bài thử tự động luôn chạy ở mức Khó, trừ khi thêm `kho=0..3`; nó không đọc cũng không đụng tới lựa chọn của người chơi.
- Trong code: `Grade.choice(kiểu_nút)` trả về hàng nút chọn mức, gắn vào màn hình nào cũng được.
