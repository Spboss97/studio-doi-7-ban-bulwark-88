# Trang xem boss

Mỗi boss làm xong có một trang mở bằng cách bấm đúp, không cần máy chủ: `ra/<Boss>/Xem-<Boss>.html`. Danh sách chung: `ra/Xem-Boss.html`.

Thêm boss mới:

1. Chép `boss/than-cay.json` thành tệp của boss mới, sửa tên, chuyển động, góc nhìn, chất liệu. Tên chuyển động phải trùng tên trong `.glb`; chất liệu đặt tên `M_...`.
2. `npm i esbuild three gltfpack` trong một thư mục ngoài kho.
3. `node dong_goi.mjs boss/<boss>.json <boss.glb> <ảnh.jpg> ra <thư mục npm>`
4. `node thu.cjs ra/<Boss>/Xem-<Boss>.html <thư mục ảnh>` mở trang thật, chạy hết chuyển động và báo lỗi.

Hiệu ứng có sẵn (`fx`): `slam` đập đất, `roar` gầm, `claw` vệt vuốt, `steps` bụi bước chân, `fade` tắt sáng.
