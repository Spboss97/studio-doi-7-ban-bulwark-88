# Làm lại Cai với khuôn mặt đã nặn (giao Quản lý 2, 24/12, bản đã thu gọn theo lời chủ dự án)

**Chỉ hai việc: nặn lại người, và làm lại lưới da.** Cách làm như Mari.

1. **Người:** nặn lại thân, cổ, tay chân cho hợp với cái đầu đã nặn, ngang chất lượng Mari.
2. **Lưới da:** một lớp da liền từ mặt, tai, sọ xuống cổ và thân, lưới gọn để 159 xương kéo không rách. Lưới mới phải bám đúng hình khuôn mặt đã nặn. Tai vỡ, viền mí mắt lởm chởm, đường nối mặt với sọ và hàm sẽ hết ở bước này.

**Giữ nguyên, không thiết kế lại**
- Khuôn mặt đã nặn: nét mặt, mắt, môi, lông mày, lông mi, râu, và tóc đã tách riêng. Tệp `nan/mat-cai/cai-dau.npz` **đã có trên main**: đầu `v f c` (78.796 điểm, 89.999 tam giác, màu 0 đến 255), con ngươi `mat` (2 hàng, 4 số: tâm và bán kính), 30 mốc `ten moc`, lông mày, mi, râu `long day` (18.360 sợi, 8 điểm), tóc `toc` (2.400 sợi, 11 điểm). Mặt nhìn về +z, y lên trên; đầu cao khoảng 0,91 đơn vị nên phải thu nhỏ về cỡ thật. Tóc chỉ gắn vào xương để gió thổi bay.
- Kiểu áo quần, giáp, vũ khí hiện nay; chỉ chỉnh cho vừa thân mới.
- Tên thân, tên và độ dài động tác, mốc `strike`, chỗ cầm vũ khí, chỗ đội mũ và mặc giáp. `people.py` lấy bản mới nhất trên main.

Năm ảnh trong thư mục này chỉ để đối chiếu màu da và dáng cổ.

**Nộp:** bước 1 là ảnh đầu và thân bốn góc, để ở thư mục này, cho chủ dự án xem. Sau đó `cai`, `cai_giap` và bản nhẹ `xa/`. Trước khi nộp bản cuối: `bo_xuong`, `co_tay`, `soat`, `thu-chuyen-dong.py cai cai_giap`, phòng trưng bày, `quest gear rests duo foes blows`, đội thử đủ các mũ, một ảnh trong game.
