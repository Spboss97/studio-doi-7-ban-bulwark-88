# Bộ quay Blender → AI

Blender quay sẵn từng cảnh của boss (đúng dáng, đúng chuyển động, đúng góc máy). Bạn đưa clip cho một AI bất kỳ vẽ lại, rồi bộ này ráp kết quả thành phim hoàn chỉnh có tiếng và tên boss.

## Trong mỗi thư mục phim có gì

```
09 The Ash Dragon/
  nhan-vat/              ảnh mẫu boss nền xám: trước, chéo, sau lưng, mặt (man1 = màn 1, man2 = màn 2)
  9a ra-mat/             (9b sang-man-2, 9c guc-nga)
    ca-phim/             cả phim 9–14 giây, không chữ, không chớp trắng
    canh-1 … canh-5/     từng cảnh riêng
      9a.1_mau.mp4       hình màu: ĐƯA CÁI NÀY CHO AI
      9a.1_do-sau.mp4    độ sâu (gần = trắng)
      9a.1_net-vien.mp4  nét viền
      9a.1_mat-na.mp4    mặt nạ: boss trắng, còn lại đen
      hinh-dau / giua / cuoi.png
      loi-ta.txt         lời tả tiếng Anh: bản dài, bản ngắn dưới 1000 chữ cái, những thứ cần tránh
    AI-VE/               BỎ VIDEO AI TRẢ VỀ VÀO ĐÂY
```

Clip là MP4 1280×720, 24 hình/giây. Cảnh ngắn hơn 3,25 giây được giữ yên hình cuối cho đủ, vì nhiều dịch vụ không nhận clip dưới 3 giây. Lúc ráp phim phần giữ yên đó tự bị cắt.

## Dùng với AI nào

| Loại AI | Đưa vào |
|---|---|
| **Sửa video (video-to-video)** | `_mau.mp4` + `loi-ta.txt` + ảnh `nhan-vat/…-cheo.png` nếu có ô ảnh mẫu |
| **Ảnh thành video (image-to-video)** | `hinh-dau.png` (và `hinh-cuoi.png` nếu có ô hình cuối) + `loi-ta.txt`. Chuyển động sẽ không theo sát bản Blender |
| **ComfyUI có điều khiển (VACE, Fun-Control…)** | `_do-sau.mp4` hoặc `_net-vien.mp4` làm control, ảnh `nhan-vat/` làm mẫu; `_mat-na.mp4` nếu chỉ muốn vẽ lại boss hoặc chỉ vẽ lại nền |

Mẹo:
- Thử **cảnh 5** trước: thân boss hiện rõ nhất.
- Nếu có thanh "độ mạnh", bắt đầu khoảng 40%. Bản thử trên máy cho thấy 40% giữ đúng thiết kế, 50% trở lên hay đổi mặt boss.
- Dùng cùng ảnh mẫu, cùng lời tả, cùng "seed" cho cả 5 cảnh để boss không đổi mặt giữa phim.
- Đưa cả phim một lần thì nhanh hơn, nhưng AI dễ lẫn ở chỗ chuyển cảnh. Đưa từng cảnh thì chắc hơn.
- Trước khi trả tiền, xem lại giới hạn độ dài và quyền dùng thương mại của dịch vụ đó.

## Ráp lại thành phim

1. Bỏ video AI vào `AI-VE/`, đặt tên `9a.1.mp4`, `9a.2.mp4`… hoặc một tệp `9a.mp4` cho cả phim. Đuôi mp4, mov, webm, mkv đều được, khung hình và số hình/giây nào cũng được.
2. Chạy `RAP-PHIM.bat 9a`.
3. Lấy `9a_HOAN-CHINH.mp4` để xem và `9a_HOAN-CHINH.ogv` cho game.

Cảnh nào chưa có bản AI thì dùng hình Blender, nên ráp thử lúc nào cũng được.

## Tự quay thêm trên máy có card NVIDIA

- `CAI-DAT.bat`: chạy một lần. Tải Blender dạng thư viện vào thư mục riêng, không đụng ComfyUI, và xuất 11 boss từ Godot.
- `QUAY.bat 9a`: quay một phim. `QUAY.bat 9a 9b 9c`: nhiều phim. `QUAY.bat tat-ca`: cả 33 phim.
- Đang quay dở mà tắt thì chạy lại cùng lệnh, hình đã có không phải làm lại.

Số phim: 1 The Gravewarden Hart, 2 The Ferryman, 3 The Stone Knight, 4 The Deep Lake Serpent, 5 The Red Abbot, 6 The Frost Queen, 7 The Thunder Smith, 8 The Crow Knight, 9 The Ash Dragon, 10 The Nameless King, 11 The Gatekeeper. Chữ `a` = ra mắt, `b` = sang màn 2, `c` = gục ngã.
