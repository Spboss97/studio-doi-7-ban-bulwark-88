# 20 map ẩn

Mỗi chương hai map: một có quái, một yên bình. Bảng này lộ hết bí mật, chỉ dành cho người làm game.

| Tệp | Tên | Kích thước | Quái | Lối vào nằm ở | Kiểu lối vào |
|---|---|---|---|---|---|
| `c01-an1` | Hầm Rượu Mất Nóc | 18 × 11 m | 6 quái | Xóm Nhà Cháy (`c01-m04`) | cửa hầm |
| `c01-an2` | Vườn Táo Không Cháy | 27 × 13 m | yên bình | Vườn Táo Cháy (`c01-m02`) | khe đá |
| `c02-an1` | Hang Sói Mẹ | 34 × 12 m | 9 quái | Trại Bẫy Bỏ Hoang (`c02-m08`) | khe đá |
| `c02-an2` | Trảng Nai Ngủ | 21 × 15 m | yên bình | Đảo Sồi Rỗng (`c02-m06`) | hốc cây |
| `c03-an1` | Vòm Tơ Dưới Rễ | 23 × 17 m | 8 quái | Trại Người Lạc (`c03-m08`) | hốc cây |
| `c03-an2` | Cồn Đèn Nhớ Người | 18 × 8 m | yên bình | Vũng Nước Lặng (`c03-m06`) | hốc cây |
| `c04-an1` | Đường Hầm Số Không | 37 × 15 m | 10 quái | Cửa Hầm Sập (`c04-m04`) | cửa hầm |
| `c04-an2` | Bọng Đá Tinh Thể | 16 × 11 m | yên bình | Hẻm Tinh Thể (`c04-m07`) | khe đá |
| `c05-an1` | Hầm Mộ Bảy Cây Nến | 27 × 15 m | 10 quái | Khu Hầm Mộ (`c05-m08`) | cửa hầm |
| `c05-an2` | Vườn Sau Của Người Câm | 19 × 10 m | yên bình | Vườn Thuốc Câm (`c05-m03`) | khe đá |
| `c06-an1` | Bãi Tàu Không Tên | 36 × 15 m | 9 quái | Nghĩa Địa Tàu (`c06-m08`) | khe đá |
| `c06-an2` | Nhà Người Gác Đèn | 14 × 8 m | yên bình | Ngọn Hải Đăng Cũ (`c06-m04`) | cửa hầm |
| `c07-an1` | Đấu Trường Dưới Hào | 26 × 17 m | 9 quái | Hai Tầng Hào (`c07-m06`) | cửa hầm |
| `c07-an2` | Vườn Kín Của Hoàng Hậu | 24 × 11 m | yên bình | Cầu Hào Nước (`c07-m02`) | khe đá |
| `c08-an1` | Khe Gió Không Về | 38 × 19 m | 12 quái | Khe Răng Băng (`c08-m09`) | khe đá |
| `c08-an2` | Suối Ấm Giữa Băng | 17 × 12 m | yên bình | Vách Băng Xanh (`c08-m05`) | khe đá |
| `c09-an1` | Lò Ấp Trứng Rồng | 31 × 14 m | 11 quái | Nghĩa Địa Rồng (`c09-m08`) | khe đá |
| `c09-an2` | Vườn Xanh Trong Miệng Núi | 21 × 13 m | yên bình | Rừng Cây Tro (`c09-m04`) | hốc cây |
| `c10-an1` | Sân Gương Hiệp Sĩ | 37 × 28 m | 12 quái | Quảng Trường Các Vua (`c10-m07`) | cửa hầm |
| `c10-an2` | Gốc Táo Đầu Tiên | 15 × 9 m | yên bình | Vườn Táo Bạc (`c10-m02`) | hốc cây |

Số quái là quái thường; game thả thêm một hoặc hai tinh anh theo luật chung. Map chính rộng khoảng 38 × 26 m.

## Trong game

- Lối vào nằm khuất trong map chính, cách đường đi ít nhất vài mét. Tới gần thì có ánh sáng xanh và một dòng nhắc, bấm **E** để chui vào.
- Vào map có lối ẩn chừng 7 giây, bên phải màn hình hiện một câu gợi ý. Tìm ra rồi thì thôi.
- Mỗi map ẩn có hai cửa, cửa nào cũng trả Cai về đúng trước lối đã vào.
- Mỗi map ẩn có một **rương quý** giấu trong góc khuất, không cần chìa: 6 món, ít nhất 3 món từ Cực hiếm trở lên. Rương thường của map ẩn cũng nhiều hơn map chính cùng loại (4 đến 5 món, map chính 1 đến 3).
- Mười map yên bình có NPC kể chuyện ẩn, một nhiệm vụ ẩn và hiệu ứng riêng: xem `COT-TRUYEN-AN.md`.
- Bảng chọn map có thêm hai ô cho mỗi chương: chưa tìm ra thì hiện dấu hỏi, tìm ra rồi thì bấm vào chơi thẳng được.

## Sửa một map

1. Sửa bản vẽ trong `tuyen/map_an_ve.py` (toạ độ mét, x sang phải, z về phía người xem).
2. `python tuyen/map_an.py` viết lại các tệp trong `maps/`. Nó báo `NO ROOM` nếu có món không đủ chỗ đặt.
3. `python tuyen/thu-map-an.py --quai --choi` thử cả 20 map, không cần mở game.

## Đánh thử với trang bị của chương

Mỗi map bốn lượt, Cai tự đánh, mặc trang bị của đúng chương đó (`do=day`). Thắng 40/40.

| Chương | Số quái | Thời gian mỗi lượt | Máu mất mỗi lượt |
|---|---|---|---|
| 1 | 7 | 7–10 giây | 14–33% |
| 2 | 10 | 12–15 giây | 17–23% |
| 3 | 9 | 14–19 giây | 14–36% |
| 4 | 11 | 13–17 giây | 3–36% |
| 5 | 11 | 15–20 giây | 22–39% |
| 6 | 10 | 20–23 giây | 14–21% |
| 7 | 10 | 21–25 giây | 38–50% |
| 8 | 14 | 19–21 giây | 6–22% |
| 9 | 13 | 18–24 giây | 43–58% |
| 10 | 14 | 41–44 giây | 13–45% |

Số quái ở đây tính cả tinh anh. Vũ khí và bùa là món đỏ của chương; sáu chỗ còn lại dùng đồ tốt nhất của mức ấy, vì game chưa có khiên, mũ, giáp, găng, ủng, choàng riêng cho từng chương.

Đừng sửa tay `maps/cNN-an*.json`: lần chạy sau sẽ ghi đè.

## Chỗ đặt lối vào

Chọn map chính theo bốn điều: cảnh vật hợp với map ẩn, người giao nhiệm vụ gặp trước chỗ làm nhiệm vụ, không nằm ở trại đầu chương, giờ và trời gần nhau. Đổi ở `host=` trong `tuyen/map_an_ve.py`, đừng sửa tay `maps/an.json`.

`scripts/hidden.gd` tự tìm góc lúc nạp map chính: xa đường, lưng tựa vào vật cản, không bịt đường ra hay rương nào, và **sát vật mà câu gợi ý nhắc tới** (`by=` trong bản vẽ):

| Map ẩn | Cửa nằm cạnh | Map ẩn | Cửa nằm cạnh |
|---|---|---|---|
| `c01-an1` | nhà cháy | `c01-an2` | cây táo |
| `c02-an1` | tảng đá | `c02-an2` | sồi rỗng |
| `c03-an1` | gốc liễu | `c03-an2` | đèn ma |
| `c04-an1` | đống quặng | `c04-an2` | tinh thể |
| `c05-an1` | hầm mộ | `c05-an2` | hàng rào |
| `c06-an1` | xác tàu | `c06-an2` | giàn phơi lưới |
| `c07-an1` | tường thành, tháp | `c07-an2` | tường thành |
| `c08-an1` | cột băng | `c08-an2` | cột băng |
| `c09-an1` | xương rồng | `c09-an2` | cây tro |
| `c10-an1` | tượng vua | `c10-an2` | táo bạc |

Map chính không có vật ấy thì cửa vẫn được đặt theo luật chung. Muốn tự chọn chỗ thì thêm vào map chính dòng `"loi_an": [x, z, góc]`; góc 0 là miệng quay về phía người xem.
