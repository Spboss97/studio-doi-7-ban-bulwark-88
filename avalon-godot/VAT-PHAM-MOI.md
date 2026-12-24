# Vật phẩm mới: phiếu nặn hình (Chủ Tọa giao, 24/12/2026)

Phần chơi đã xong và chạy được. Món nào chưa có hình thì đang **mượn hình món cũ** (`Items.LIKE`). Có tệp `vat-pham/TÊN.res` là game tự dùng hình mới, không phải sửa mã.

**Cách làm**
- Mỗi quản lý một tệp nặn riêng, đừng sửa chung `nan/gear.py`: QL1 `nan/vat_ren.py`, QL3 `nan/vat_cay.py`, QL4 `nan/vat_thuoc.py`. Mượn đồ nghề bằng `from gear import *` (xem `thao_duoc`, `quang_sao`, `flask`, `da_kinh`).
- Nặn xong thì đóng gói bằng `nan/pack.gd` như đồ cũ, ra `vat-pham/vp-….res`.
- Cỡ thật (mét), đứng trên mặt đất, gốc ở (0,0,0). Từ 1.500 đến 4.000 tam giác. Cây và quặng còn được trồng trên map, phóng to cỡ 0,6 m, nên phải đẹp từ trên nhìn xuống.
- Mỗi món phải nhận ra được ở ô 68 điểm ảnh: dáng riêng và màu riêng, không chỉ đổi màu một dáng. Các bình thuốc phải khác nhau cả dáng bình.
- Đồ hiếm (bậc 3, 4) có một chút tự sáng, không sáng bệt cả khối.
- **Đừng dựng lại `vat-pham/hinh.res`** (tấm ảnh nhỏ chung). Chủ Tọa dựng một lần sau khi gộp cả ba phần.
- Xong thì gửi một ảnh gộp các món (`scripts/chup_vat.gd`) và ghi vào `PHOI-HOP.md`. Đẩy từng nhóm, không cần đợi đủ.
- QL2 **không** nhận phần này: Cai trước hết.

## QL1

| Mã | Tên | Bậc | Ý |
|---|---|---|---|
| `vp-qu_01` | Sắt cháy | 1 | Đinh và bản lề nhặt trong tro. Dùng rèn mọi cấp. |
| `vp-qu_02` | Gạc hoá đá | 1 | Gạc hươu nằm lâu đến mức thành đá. Dùng rèn mọi cấp, thêm 0,5% thành công. |
| `vp-qu_03` | Quặng bùn đầm | 1 | Sắt mọc dưới đáy đầm, nặng và đen. Dùng rèn mọi cấp, thêm 1% thành công. |
| `vp-qu_04` | Đồng đỏ | 2 | Quặng non của mỏ Đồng Đỏ. Dùng rèn mọi cấp, thêm 1,5% thành công. |
| `vp-qu_05` | Bạc tu viện | 2 | Chảy ra từ những chân nến bị bỏ quên. Dùng rèn mọi cấp, thêm 2% thành công. |
| `vp-qu_06` | Đá đáy sông | 2 | Nước mài một trăm năm, dao mài không mòn. Dùng rèn mọi cấp, thêm 3% thành công. |
| `vp-qu_07` | Thép thành cũ | 2 | Then cửa thành, bẻ mãi mới gãy. Dùng rèn mọi cấp, thêm 4% thành công. |
| `vp-qu_08` | Thép băng Camlann | 3 | Lạnh đến mức lửa rèn phải đợi. Dùng rèn mọi cấp, thêm 5% thành công. |
| `vp-qu_09` | Vảy rồng non | 3 | Còn ấm. Rồng thay vảy bên khe lửa. Dùng rèn mọi cấp, thêm 6% thành công. |
| `vp-qu_10` | Lõi sao | 4 | Thứ còn lại khi một ngôi sao rơi xuống đảo. Dùng rèn mọi cấp, thêm 8% thành công. |
| `vp-da_may` | Đá may mắn | 2 | Đặt lên đe: thêm 5% thành công cho một lần đập. |
| `vp-dau_toi` | Dầu tôi thép | 1 | Lọ dầu sẫm của thợ rèn. |
| `vp-an_tho` | Ấn thợ cả | 3 | Con dấu thép của bậc thầy rèn. |
| `vp-nv_01` | Chìa khoá ám khói | 1 | Của một căn nhà ở làng Tro. Wenna đang tìm. |
| `vp-nv_02` | Bánh tổ ong vỡ | 1 | Perrin đang tìm. |
| `vp-nv_03` | Phao lờ khắc tên | 1 | Ông lão Hobb đang tìm. |
| `vp-nv_04` | Thẻ đồng thợ mỏ | 1 | Ebba đang tìm. |
| `vp-nv_05` | Mẩu nến nguyện | 1 | Sơ Odile đang tìm. |

## QL3

| Mã | Tên | Bậc | Ý |
|---|---|---|---|
| `vp-hoa_suong` | Hoa sương | 0 | Nở lúc trời chưa sáng. Dùng bào chế. |
| `vp-mat_ong` | Mật ong rừng | 0 | Đắng hơn mật nhà. Dùng bào chế. |
| `vp-re_son` | Rễ son | 0 | Bẻ ra thấy nhựa đỏ. Dùng bào chế. |
| `vp-tro_lua` | Tro còn lửa | 1 | Một nhúm tro chưa chịu nguội. Dùng bào chế. |
| `vp-vo_soi` | Vỏ sồi già | 0 | Dày và chát. Dùng bào chế. |
| `vp-long_gio` | Lông vũ gió | 1 | Thả tay ra là nó tự bay. Dùng bào chế. |
| `vp-noc_nhen` | Nọc nhện | 1 | Một giọt giết người, nửa giọt cứu người. Dùng bào chế. |
| `vp-mat_qua` | Mắt quạ khô | 1 | Vẫn còn nhìn. Dùng bào chế. |
| `vp-co_01` | Cỏ hồi tro | 1 | Mọc trên nền nhà cháy. Cây quý của hồi 1. |
| `vp-co_02` | Lan sừng hươu | 1 | Chỉ nở nơi hươu trắng đã nằm. Cây quý của hồi 2. |
| `vp-co_03` | Sen sương đêm | 1 | Khép lại khi có người gọi tên. Cây quý của hồi 3. |
| `vp-co_04` | Rêu đồng | 2 | Xanh như đồng cũ, bám nơi mạch quặng. Cây quý của hồi 4. |
| `vp-co_05` | Cúc nến | 2 | Cánh sáng như ngọn nến, không ai thấy nó tàn. Cây quý của hồi 5. |
| `vp-co_06` | Rong đáy sông | 2 | Nước rút mới lộ ra. Cây quý của hồi 6. |
| `vp-co_07` | Hồng gai thành đổ | 2 | Bám trên tường vỡ, gai dài hơn hoa. Cây quý của hồi 7. |
| `vp-co_08` | Huyết băng thảo | 3 | Đỏ dưới lớp băng trong. Cây quý của hồi 8. |
| `vp-co_09` | Hoa lõi lửa | 3 | Nở bên khe dung nham. Cây quý của hồi 9. |
| `vp-co_10` | Táo bạc Avalon | 3 | Cây chỉ ra quả cho người đi lạc. Cây quý của hồi 10. |
| `vp-thit` | Thịt rừng | 0 | Nướng trên lửa trại. |
| `vp-ca` | Cá sông | 0 | Nướng trên lửa trại. |
| `vp-cu_rung` | Củ rừng | 0 | Nấu canh, nấu hầm trên lửa trại. |

## QL4

| Mã | Tên | Bậc | Ý |
|---|---|---|---|
| `vp-ruou_manh` | Rượu hăng máu | 1 | Đánh mạnh hơn 15% trong 90 giây. |
| `vp-cao_soi` | Cao da sồi | 1 | Giảm 20% sát thương nhận vào trong 90 giây. |
| `vp-thuoc_gio` | Thuốc chân gió | 1 | Chạy nhanh hơn 20%, năng lượng hồi nhanh trong 90 giây. |
| `vp-thuoc_hoi` | Thuốc hồi sinh lực | 1 | Hồi 2 máu mỗi giây trong 40 giây. |
| `vp-thuoc_qua` | Thuốc mắt quạ | 2 | Thêm 15% chí mạng trong 90 giây. |
| `vp-tl_01` | Cao hồi tro | 1 | Hồi 60 máu, rồi 2 máu mỗi giây trong 40 giây. |
| `vp-tl_02` | Nước lan hươu | 1 | Chạy nhanh 2 phút và hồi máu dần 25 giây. |
| `vp-tl_03` | Rượu sen sương | 2 | Đầy năng lượng, thêm 15% chí mạng trong 2 phút. |
| `vp-tl_04` | Cao rêu đồng | 2 | Hết hiệu ứng xấu, giảm 20% sát thương nhận vào trong 150 giây. |
| `vp-tl_05` | Nước cúc nến | 2 | Hết hiệu ứng xấu, hồi máu dần 1 phút, giảm sát thương nhận vào 1 phút. |
| `vp-tl_06` | Thuốc rong đen | 2 | Chạy nhanh và giảm sát thương nhận vào trong 150 giây. |
| `vp-tl_07` | Rượu hồng gai | 3 | Đánh mạnh hơn 150 giây, hồi máu dần 40 giây. |
| `vp-tl_08` | Huyết băng tửu | 3 | Đánh mạnh hơn và thêm 15% chí mạng trong 150 giây. |
| `vp-tl_09` | Rượu lõi lửa | 3 | Đánh mạnh hơn và chạy nhanh trong 3 phút. |
| `vp-tl_10` | Nước táo bạc | 4 | Hồi đầy máu và năng lượng. Đánh mạnh, chạy nhanh, chí mạng, giảm sát thương trong 3 phút. |
| `vp-nv_06` | Khoen neo | 1 | Thuyền trưởng Corm đang tìm. |
| `vp-nv_07` | Mặt nạ gánh hát | 1 | Anh hề Fitch đang tìm. |
| `vp-nv_08` | Thẻ tên lính | 1 | Sigrun đang tìm. |
| `vp-nv_09` | Thuỷ tinh núi lửa | 1 | Renard đang tìm. |
| `vp-nv_10` | Dây đàn bạc | 1 | Morwen đang tìm. |

## QL4 (sau cùng)

| Mã | Tên | Bậc | Ý |
|---|---|---|---|
| `vp-mon_thit` | Thịt rừng nướng | 0 | Hồi 60 máu. Đánh mạnh hơn 15% trong 4 phút. |
| `vp-mon_ca` | Cá nướng lá | 0 | Hồi 60 máu. Chạy nhanh, năng lượng hồi nhanh trong 4 phút. |
| `vp-mon_canh` | Canh nấm củ rừng | 0 | Hồi 40 máu, rồi 2 máu mỗi giây trong 90 giây. |
| `vp-mon_banh` | Bánh củ mật ong | 0 | Hồi 40 máu. Giảm 20% sát thương nhận vào trong 4 phút. |
| `vp-mon_ham` | Nồi hầm lữ khách | 1 | Hồi đầy máu. Đánh mạnh hơn và chí mạng nhiều hơn trong 5 phút. |

