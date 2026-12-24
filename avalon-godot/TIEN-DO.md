# TIẾN ĐỘ, lưu ngày 24/12: mở tệp này trước khi làm tiếp

Chủ dự án: *"bạn lưu tiến trình từ đây đi, mai tôi với bạn sẽ làm lại từng việc từ đầu"*. Làm từng việc một, chủ dự án chọn thứ tự.

## Đã làm, kiểm tra đạt
- **Cai:** bước đi mới (`stride.gd`, tốc độ đi 2,1). Kiếm tra vào bao bên hông, rìu và cung gọn sau lưng, chỉ rút khi đánh (`sheath.gd`). Thương và gậy phép vẫn cầm tay. Bài `bao` OK.
- **NPC:** gặp vật cản thì dừng; chỉ ở vùng an toàn, quái không vào. Bài `yen` đạt trên 7 map đã chạy; bài `dao` đạt ở c01-m01, c05-m04, trai-dam-lay.
- **NPC làm việc:** ai không có gì trước mặt để làm thì đứng yên, không gõ vào hư không. **Người nông dân (`dan_1`) chỉ cuốc khi đứng trong 3 m quanh món đồ map có tên bắt đầu bằng `field`.** Chưa có món ruộng nào được dựng, nên hiện anh ta chưa cuốc ở đâu cả. Bài `works` đạt trên tran-1, tran-3, thanh-1, trai-dam-lay, c01-an2.
- **Quái:** bỏ vòng sáng, cuộn gió, tia sét trên người quái; mặt trăng và phụ kiện giữ lại. Sách của tu sĩ băng treo sát thắt lưng. Đồ của 24 loại quái (12 thường, 12 tinh anh) gắn lại lên xương.
- **Rương:** giảm đồ rơi, bỏ ánh sáng của đồ, thay bằng sáu ngôi sao nhỏ lấp lánh (`shaders/twinkle.gdshader`). Bài `finds` OK.
- **Đi khắp map tới rìa** (`Land.SIDE`, `Land.EDGE`, `Land.RIM`): 98 trên 100 map đi được từ 99 % đất khô trở lên.

## Còn dở hoặc còn lỗi
1. **Áo choàng quái** (tộc vương miện, trăng máu, gió lốc): đã cho vải nặng hơn (`actor.gd`, `_swing`) nhưng ở chiêu 2 của `ta_linh_khien`, `ta_linh_xuong`, `ta_tu_si_suong`, `ta_soi` áo vẫn bay ngang. Chưa xong. Chưa tìm ra nguyên nhân.
2. Quái chưa xem hết: chạy của phần lớn các loại; hú, trúng đòn, chết của tất cả. Dây tơ `ta_nhen_dem` cắt ngang người khi chạy.
3. Bài `rivals` **không đạt**: đối thủ số 3 lao trượt 5,5 m rồi không choáng (`trial.gd`, khoảng dòng 442).
4. c03-m01 chỉ đi được 84,7 % (bờ bắc sau suối, cần cầu); c06-m08 98 %. Chưa soát nước sâu, nước nông trên các map có sông hồ.
5. `works` và `yen` chưa chạy đủ 129 map với bản này; FPS chưa đo lại sau khi map rộng ra.
6. Cửa sổ bản đồ lớn: dòng chú thích dưới cùng tràn ra ngoài khung.
7. Bốn nhánh quản lý có bản mới chưa gộp: QL1 `348bdf2`, QL2 `c075755` (đồ rèn, trùng với `workplace.gd`), QL3 `0d4f9fc`, QL4 `e251497`.
8. Máy chủ dự án vẫn chạy bản cũ `b0ec05d`; tệp exe còn cũ hơn. Chưa cập nhật.

## Chờ chủ dự án
- **DUYỆT 100 MAP MỚI:** bảng tên và ý tưởng ở `THIET-KE-100-MAP.md` (viết từ `tuyen/ke_hoach_100.py`). Chưa duyệt thì không ai dựng. Map mẫu: `maps/mau-c01-m06.json` (Willowfield Plains), có ruộng (`scripts/crops.gd`) và nhiều cổng ra vào (`doors` trong tệp map). Khi dựng thật phải dời theo: nhiệm vụ phụ, lối vào map ẩn, trùm phụ về map 05.
- **Các map: ngừng tự dựng lại. Chủ dự án và Chủ Tọa cùng thiết kế**, kể cả ruộng cho nông dân. c01-m01 (Làng Tro) đã xếp lại trước lệnh ngừng: giữ, hay lấy lại bản cũ (ở commit `ed34454`, `maps/c01-m01.json`)?
- Pet mạnh 15–17 % Cai có được không? Trứng chỉ ở tổ, hay cả cửa hàng và nhiệm vụ?
- Có xoá đồ thừa không: 4 plugin (dialogic, beehave, gloot, phantom_camera), 14 món map không dùng, `carys_tam.res`? Chưa xoá gì.

Việc của năm quản lý: bảng "ĐỢT BẢY" ở `LICH-DEM.md`.
