# Bốn mức độ khó

Chọn ở màn hình đầu, góc phải trên. Trò chơi nhớ lựa chọn. Ai chưa chọn thì chơi ở **Trung bình** (`Grade.START`, chủ dự án chốt 24/12). Đổi mức thì có hiệu lực từ map mở kế tiếp.

Mọi con số nằm trong `scripts/grade.gd`. Vòng báo đòn dài như nhau ở cả bốn mức: ai nhìn thấy và tránh thì không trúng.

## Mỗi mức đổi gì

| | Dễ | Trung bình | Khó | Siêu khó |
|---|---|---|---|---|
| **Quái:** máu | ×0,8 | ×1 | ×1,2 | ×1,5 |
| Quái: đòn | ×0,6 | ×1 | ×1,2 | ×1,6 |
| Quái: nghỉ giữa hai đòn | ×1,35 | ×1 | ×0,9 | ×0,75 |
| Quái: tầm nhìn | ×0,85 | ×1 | ×1,1 | ×1,2 |
| Quái: số con áp sát cùng lúc | bớt 1 | như cũ | thêm 1 | thêm 2 |
| Quái: số con trên map | như cũ | như cũ | thêm 10% | thêm 15% |
| **Tinh anh**, nhân thêm: máu | ×1 | ×1,1 | ×1,6 | ×2,25 |
| Tinh anh, nhân thêm: đòn | ×1 | ×1,1 | ×1,8 | ×1,75 |
| Tinh anh, nhân thêm: nghỉ | ×1 | ×1 | ×0,77 | ×0,62 |
| **Trùm và trùm phụ:** máu | ×0,7 | ×0,85 | ×1 | ×1,1 |
| Trùm: đòn | ×0,6 | ×0,8 | ×1 | ×1,1 |
| Trùm: nghỉ giữa hai chiêu | ×1,4 | ×1,15 | ×1 | ×0,9 |
| Trùm: nối chiêu khi nổi giận | không | 25% | 45% | 55% |
| Trùm: nổi giận khi nào | không bao giờ | còn nửa máu | còn nửa máu | ngay từ đầu |

- Trùm ở mức **Khó** là mức chủ dự án đã duyệt ngày 24/12, sau đó cân lại theo từng chương cho khó tăng dần (`HARD` trong `foe.gd`, `WHO` trong `rival.gd`, `LIFE` và `REST` trong `king.gd`). Quái ở mức **Trung bình** là mức cũ của quái.
- Trên map có trùm, từ mức Khó trở lên quái nhẹ đi một bậc, vì ở đó trùm mới là cái khó.
- Trùm chương nổi giận khi sang thanh máu thứ hai, trùm phụ khi còn nửa máu.
- Vua Không Tên có bộ chiêu riêng: ông đổi theo máu, đòn, nghỉ và nối chiêu, không ngắm đón đầu.

## Kết quả đo

Bot tay vừa, tránh được một nửa số chiêu. Đồ thường đúng chương, 3 bình máu, một mạng. Gộp trận cầm kiếm và cầm thương; riêng trùm ở mức Khó gộp cả sáu loại vũ khí. Hai hàng trùm đo lại sau lần cân thứ hai, trên bản đã gộp `main`; quái và tinh anh đo trước đó.

| | Dễ | Trung bình | Khó | Siêu khó |
|---|---|---|---|---|
| Quái thường, dọn sạch một map | 100% (40/40) | 100% (40/40) | 74% (59/80) | 35% (14/40) |
| Tinh anh | 100% (48/48) | 98% (47/48) | 94% (45/48) | 73% (35/48) |
| Trùm phụ | 100% (20/20) | 100% (20/20) | 68% (126/186) | 30% (6/20) |
| Trùm chương và Vua Không Tên | 100% (22/22) | 100% (22/22) | 46% (94/206) | 0% (0/22) |

Ở Siêu khó, bot tay vừa gần như không qua nổi trùm chương. Nhưng khi mặc đủ đồ tốt nhất của chương và mang 6 bình máu, nó thắng cả 21 trùm (mỗi trùm một trận). Vậy mức này đòi chuẩn bị đồ, không phải đòi may.

### Từng trùm ở mức Khó

"Trước" là lúc Cai còn đi bộ 2,6 m/giây. "Giờ" là sau khi Cai đi chậm lại (2,1 m/giây), có vùng an toàn, và cân lại máu, đòn.

| Chương | Trùm chương, trước | Trùm chương, giờ | Trùm phụ, trước | Trùm phụ, giờ |
|---|---|---|---|---|
| 1 | 12/18, 29 giây | 10/20, 30 giây | 14/18, 30 giây | 15/21, 30 giây |
| 2 | 8/18, 36 giây | 9/18, 38 giây | 14/18, 27 giây | 12/18, 28 giây |
| 3 | 11/18, 27 giây | 7/18, 27 giây | 12/18, 36 giây | 12/18, 37 giây |
| 4 | 11/18, 33 giây | 10/18, 32 giây | 13/18, 32 giây | 12/18, 36 giây |
| 5 | 11/18, 30 giây | 12/18, 29 giây | 12/18, 27 giây | 14/18, 28 giây |
| 6 | 10/18, 31 giây | 9/20, 30 giây | 13/18, 29 giây | 13/18, 27 giây |
| 7 | 10/18, 29 giây | 11/20, 29 giây | 12/18, 28 giây | 13/18, 28 giây |
| 8 | 7/18, 27 giây | 8/18, 28 giây | 15/18, 29 giây | 12/18, 30 giây |
| 9 | 5/18, 31 giây | 6/18, 31 giây | 12/18, 26 giây | 13/21, 27 giây |
| 10 | 6/18, 27 giây | 8/20, 26 giây | 13/18, 27 giây | 10/18, 29 giây |
| Vua Không Tên | 4/17, 36 giây | 4/18, 36 giây | | |

Mỗi trùm 18 đến 21 trận nên lệch một hai trận là may rủi.

Bot không dùng đồng đội, nấu ăn hay luật riêng của từng trùm.

## Đo lại, chỉnh lại

```bash
python3 tuyen/thu-do-kho.py tinh-anh quai trum --lot 2 --ra ket-qua.jsonl
```

- Chỉ một nhóm: `tinh-anh`, `quai` hoặc `trum`. Chỉ một mức: `--kho 3`. Trùm với tay giỏi: `--ne 90`. Loại vũ khí khác: `--tay thuong`, `nang`, `dao`, `cung`, `gay`; không ghi thì cầm kiếm.
- Bài thử tự động luôn chạy ở mức Khó (`Grade.TRIAL`), trừ khi thêm `kho=0..3`; nó không đọc cũng không đụng tới lựa chọn của người chơi.
- Trong code: `Grade.choice(kiểu_nút)` trả về hàng nút chọn mức, gắn vào màn hình nào cũng được.

# Cân sáu loại vũ khí

Số cần cân là `FORCE` trong `scripts/hero.gd` (mỗi đòn mạnh bao nhiêu). Nguyên tắc: loại phải vào gần thì được đánh đau hơn loại đứng xa.

| Loại | `FORCE` cũ | `FORCE` mới | Sát thương mỗi giây, 1 bia | 3 bia | Thắng ở mức Khó, trước | Thắng ở mức Khó, sau |
|---|---|---|---|---|---|---|
| Kiếm | 0,95 | 0,90 | 36,5 | 79,7 | 34/41 (83%) | 66/82 (80%) |
| Vũ khí nặng | 1,65 | 1,78 | 40,9 | 122,8 | 26/41 (63%) | 63/82 (77%) |
| Song dao | 0,62 | 0,63 | 38,1 | 114,3 | 30/41 (73%) | 62/82 (76%) |
| Thương | 1,00 | 1,16 | 34,8 | 83,5 | 27/41 (66%) | 58/82 (71%) |
| Trượng | 0,95 | 1,56 | 41,3 | 99,1 | 23/41 (56%) | 57/82 (70%) |
| Cung | 0,95 | 1,03 | 40,2 | 40,2 | 23/41 (56%) | 56/82 (68%) |

Mỗi loại đánh 20 map quái và 21 trùm; "trước" đánh một lượt (41 trận), "sau" đánh hai lượt (82 trận). Trùm và quái cũng đổi giữa hai lần đo, nên chỉ so các loại với nhau trong cùng một cột.

- Bảng đo trước khi gộp động tác vũ khí mới từ `main`. Lúc đó cung là 1,13; động tác mới bắn nhanh hơn nên giảm còn 1,03 để sức mỗi giây giữ nguyên. Đo lại sau khi gộp, một lượt: kiếm 33/41 (80%), thương 31/41 (76%), cung 26/41 (63%).
- Riêng 21 trùm sau lần cân thứ hai, mỗi loại 62 đến 63 trận: nặng 70%, kiếm 62%, trượng 61%, cung 60%, song dao 54%, thương 51%.
- Trước khi cân, kiếm thắng gấp rưỡi trượng và cung. Giờ loại thấp nhất là 68%, cao nhất 80%.
- Cung thấp nhất là do bot đứng yên mà bắn. Người chơi biết vừa lùi vừa bắn sẽ được hơn, nên không nâng thêm.
- Bot cầm thương đứng xa hơn bot cầm kiếm 0,55 m, đúng lợi thế của cây thương.
- Đo lại: `python3 tuyen/thu-vu-khi.py --ra THU-MUC` (`bia`: đánh bia đứng yên, đủ 50 món; `tran`: đánh thật).
