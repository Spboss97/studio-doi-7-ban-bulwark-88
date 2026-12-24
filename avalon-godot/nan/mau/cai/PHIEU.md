# Làm lại Cai theo hình mẫu (giao Quản lý 2, 24/12)

Chủ dự án đã chốt khuôn mặt trong năm ảnh ở thư mục này và muốn Cai được làm lại **theo đúng cách đã làm Mari**: `mau.py` kéo mặt đất sét cho trùng khuôn mặt đã nặn sẵn (xem cuối phiếu), da lấy từ hình, tóc và áo dựng như `mari.py`. Việc này đứng trước map chương 3, 4, 5.

**Ảnh:** `chinh-dien-to` (mặt thẳng lớn nhất, dùng đo mốc và lấy da), `ba-goc-to` (3/4 và nghiêng lớn nhất), ba ảnh `bon-goc` (có gáy). Da trong ảnh có bóng đổ: khử bớt trước khi dán để game tự chiếu sáng.

**Phải có**
1. Mặt giống ảnh ở cả bốn góc: thẳng, 3/4, nghiêng, sau. Tai nguyên vẹn, viền mí mắt và viền hàm liền, không có đường nối giữa mặt với sọ và cổ.
2. Mắt nâu xanh, môi rõ nét, lông mày, lông mi, râu lún phún, chi tiết da.
3. Tóc nâu đỏ dài tới cổ là phần riêng, chia lọn có xương để gió thổi bay và đung đưa khi chạy; không xuyên mặt, cổ, vai.
4. Đủ 159 xương chuẩn; nhắm mắt, há miệng, nét mặt chạy đúng.
5. Áo quần giữ kiểu hiện nay của Cai, nâng độ chi tiết và nếp vải ngang Mari.

**Phải giữ:** tên thân, tên và độ dài mọi động tác, mốc `strike`, chỗ cầm vũ khí, chỗ đội mũ và mặc giáp. Động tác trong `people.py` lấy bản mới nhất trên main, vì Quản lý 4 vừa sửa hết lỗi nặng ở đó. Làm cả `cai` và `cai_giap`, rồi bản nhẹ `xa/`.

**Nộp từng bước:** bước 1 là ảnh đầu bốn góc đặt cạnh ảnh mẫu, đẩy lên rồi mới làm tiếp thân. Trước khi nộp bản cuối: `bo_xuong`, `co_tay`, `soat`, `thu-chuyen-dong.py cai cai_giap`, phòng trưng bày, `quest gear rests duo foes blows`, đội thử đủ các mũ, và một ảnh trong game.

**Dùng khuôn mặt đã nặn sẵn (chủ dự án yêu cầu).** Tệp `nan/mat-cai/cai-dau.npz` sẽ lên nhánh `claude/mat-cai`: đầu 90.000 tam giác (`v f c`), hai con ngươi (`mat`), các mốc mặt (`ten moc`), lông mày, lông mi, râu (`long`, `day`) và 2.400 sợi tóc (`toc`). Lấy hình khối và nét mặt từ tệp này; năm ảnh chỉ để đối chiếu và lấy màu. Chỗ cần sửa trên khuôn: hai tai vỡ, viền mí mắt lởm chởm, đường nối giữa mặt với sọ và hàm, gáy. Phần mặt trước giữ nguyên nét. Trong lúc chờ tệp, làm trước thân, áo và cách gắn tóc.
