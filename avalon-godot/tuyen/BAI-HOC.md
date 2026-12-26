# Bài học chung của cả đội

Ai làm việc gì cho game này cũng đọc phần 1 và phần 2, rồi đọc mục của mình ở phần 3. Bài học nào cũng có số đo. Có cách làm tốt hơn thì ghi thêm vào đây, kèm số đo trước và sau.

Máy đo: RTX 3060, 1920x1080, 100 quái trên map. Yêu cầu: máy này luôn trên 60 FPS; máy có cạc đồ hoạ mạnh hơn phải lên được 120.

## 1. Cách làm việc

1. **Đo trước, sửa sau.** Tắt từng thứ một, xem thứ nào ngốn thời gian. Lần này tôi tưởng quái là nặng nhất, đo ra thì mặt đất cũng ngốn 4 ms chỉ vì tính nhiễu cho từng điểm ảnh.
2. **Mỗi lần sửa một việc, đo lại ngay.** Sửa năm việc rồi mới đo thì không biết việc nào có ích.
3. **Chụp ảnh trước và sau, đặt cạnh nhau.** FPS tăng mà hình xấu đi là chưa đạt.
4. **Đo ở chỗ nặng nhất và nhìn khung hình chậm nhất**, không chỉ nhìn số trung bình. Người chơi thấy cú giật, không thấy số trung bình.
5. **Bài thử cũng có thể sai.** Bài thử quái từng báo "đạt" 174 trên 200 lượt trong khi phần soi va chạm không hề chạy: một biến đếm nằm trong hàm nhỏ bị chép ra bản riêng nên luôn bằng 0. Từ nay bài thử phải in ra nó đã soi bao nhiêu lần, và báo lỗi nếu số đó quá ít.
6. **Đoán xong phải đo.** Tôi tưởng 100 thân va chạm của quái làm chậm game, tắt thử thì không nhanh hơn. Đoán sai mà không đo là bỏ mất một thứ có ích.
7. **Lỗi hiếm thì đổi hạt giống mà thử.** Nhân vật lún vào góc vật chỉ xảy ra ở 1 trên 16 lượt đi lang thang. In ra 14 bước cuối trước lúc lỗi thì thấy ngay: máy vật lý báo "không va gì" khi đang chạm góc. Đổi sang Jolt, 20 lượt sau không còn.
8. **Báo đúng những gì đã thử.** Chưa thử thì ghi là chưa thử.
9. **Bí thì xem người khác làm thế nào**, đọc tài liệu của Godot và bài nói của các hãng game, rồi đo lại trên game của mình.

## 2. Vì sao từ 31–42 FPS lên 91–105 FPS mà hình vẫn vậy

Map c02-m05, 100 quái.

| Việc đã làm | Vì sao nhanh hơn | Kết quả đo |
|---|---|---|
| Nướng sẵn nhiễu vào ảnh (`shaders/nhieu.res`, `hat.res`), shader chỉ việc tra | Tính một lần khi làm game thay vì hàng triệu lần mỗi khung hình | Mặt đất từ khoảng 4 ms còn 0,4 ms; 39–50 FPS |
| Một bóng nắng vừa khít vùng máy quay thấy, thay cho nhiều tầng | Quái và cây chỉ phải vẽ vào bóng một lần; bóng còn nét hơn | Cùng việc dưới: 57–76 FPS |
| Lưới của quái thưa bớt theo khoảng cách (`FINE` trong `beast.gd`) | Tam giác nhỏ hơn một điểm ảnh tốn công mà không ai thấy | (đo chung với việc trên) |
| Lưới nhẹ riêng cho tầm nhìn xa (`nan/xa.gd`), lại gần 9,5 m thì trả lưới mịn | Máy phải tính lại mọi điểm của con vật theo xương, dù điểm đó không được vẽ | 28 thân: 2.086.092 điểm còn 628.177 |
| Tách shader: chỉ vật cao mới được khoét lỗ nhìn xuyên (`_window`), chỉ con đang chết mới cháy rụi (`_burns`) | Shader có lệnh `discard` làm cạc không bỏ qua được phần bị che | Cùng việc trên: 85–93 FPS |
| Quái và NPC cử động 60 nhịp một giây dù màn hình nhanh hơn; nhân vật chính thì mọi khung hình | Chân của chúng vốn bước theo 60 nhịp của game | Cùng hai việc dưới: 91–105 FPS |
| Màu của bụi cỏ tính một lần ở đỉnh, không tính ở từng điểm ảnh; cỏ chia ô 4,5 m thay vì 9 m | Cỏ phủ nửa màn hình; ô nhỏ thì bỏ được phần ngoài khung hình | (đo chung) |
| Ánh sáng xuyên da chỉ bật khi lại gần | Chỉ một con bật là cạc phải vẽ cả khung hình làm hai phần | (đo chung) |

Màn hình nhanh hơn 75 Hz: vị trí của nhân vật và quái được làm mượt giữa hai nhịp (`smooth()` trong `world.gd`). Không có nó, ở 120 FPS nhân vật đứng yên một khung rồi nhảy 4,3 cm ở khung sau; có nó thì khung nào cũng đi 2,2 cm.

## 3. Bài riêng cho từng người

### Nhân viên dựng map (Qwen3-8B) và người viết đề bài cho nhân viên đó

- Xếp cảnh thành cụm có chuyện để kể, chừa trống lối đi và sân đánh nhau. Một map cần chỗ cho 100 quái.
- Cỏ và cây thấp là món đắt nhất sau quái (khoảng 2 ms). Trồng dày ở rìa và quanh cụm cảnh, để thưa ở sân đánh nhau.
- Đèn có bóng thì đắt. Mỗi khu một hai đèn chính, còn lại chỉ phát sáng.
- Cùng một loại vật thì dùng lại một lưới, xoay và đổi cỡ. Cạc vẽ cả nghìn bản của một lưới trong một lượt.
- Không tự tính toạ độ. Việc đó của `do_dac.py`.

### Hoạ sĩ nhân vật và trùm

- Bóng dáng nhìn từ máy quay của game quan trọng hơn chi tiết nhỏ. Chi tiết nhỏ hơn 2 điểm ảnh thì thôi.
- Tam giác nằm ở mặt, tay, vũ khí và viền bóng dáng; lưng và mặt trong áo thì thưa.
- Nặn xong phải chạy `nan/xa.gd` để làm lưới nhẹ. Đóng gói lại thân thì phải làm lại lưới nhẹ, nếu không game tự bỏ qua nó.
- Vòng xoáy, lửa, tia sét quanh người: ít lớp trong suốt chồng lên nhau, mỗi lớp là một lần vẽ lại cùng điểm ảnh.
- Xương chỉ thêm khi nó thật sự cử động.

### Người làm hoạt ảnh và bộ kỹ năng

- Một chiêu có đủ bốn đoạn: lấy đà, ra đòn, theo đà, thu về. Đoạn lấy đà đủ dài để người chơi kịp né.
- Sức nặng đi từ chân lên hông, vai rồi mới tới tay và vũ khí. Áo choàng, tóc, xích đi sau một nhịp.
- Mốc `strike` đặt đúng khung hình đòn chạm. Vùng cảnh báo trên đất phải khớp với vùng đánh thật.
- Con ở xa hoặc ngoài màn hình cử động thưa hơn. Đừng để luật chơi phụ thuộc vào việc nó có được vẽ hay không.

### Người làm quái, NPC và nhân vật chính

- Quái và NPC mới gọi `steady()` sau khi tạo. Nhân vật chính thì không.
- Đo cả lúc quái dồn đống. Hai con chồng nhau thì cả hai cùng bị đẩy ra và không bước tiếp vào nhau (`_apart` trong `herd.gd`).
- Coi ngựa và sói là hình tròn thì chúng xuyên qua nhau. Thân dài phải tính theo cả chiều dài (`spine`, `between`). Phép tính nhìn từ hai phía phải cho cùng một kết quả, nếu không cả hai bị đẩy về cùng một phía.
- Đường đi tính cho con to nhất trong nhóm, nếu không nó được chỉ vào khe hẹp hơn thân mình rồi kẹt ở đó.
- Chỉ cho khoảng 9 con áp sát nhân vật cùng lúc, số còn lại đứng vòng ngoài. Hết dồn cục, và người chơi còn chỗ xoay xở.
- Vật nào di chuyển trong `_physics_process` thì để hệ thống làm mượt lo; vật nào di chuyển trong `_process` thì tắt làm mượt cho nó.

### Người làm hình ảnh, hiệu ứng, thời tiết

- Cái gì tính ở đỉnh được thì đừng tính ở điểm ảnh. Cái gì nướng sẵn được thì đừng tính ở đỉnh.
- Đèn nhấp nháy thì đổi độ sáng, đừng đổi vị trí: đèn nhúc nhích là bóng của nó phải vẽ lại.
- Shader có `discard` chỉ dùng cho vật thật sự cần.

### Người thử game

- Mỗi lần sửa đồ hoạ hay thêm nhân vật: `do-fps.py 1-10 5` (mười map, 100 quái). Đo từng map một, không đo hai map cùng lúc.
- Mỗi lần sửa map hay quái: `thu-tat-ca.py --chapters 1-10 --quai --side 11`.
- Trước khi giao: `do-fps.py 1-10 all`, đi thử cả 100 map, rồi chạy bản `.exe` đã đóng gói.
- Đạt khi không chỗ nào dưới 60 FPS, kể cả khung hình chậm nhất trong một trăm khung.

## 4. Công cụ đo

Chạy ở thư mục `avalon-godot`:

```bash
godot --path . --resolution 1920x1080 -- fps res://maps/c02-m05.json quai=100
```

```bash
godot --path . --resolution 1920x1080 -- why res://maps/c02-m05.json quai=100 "nothing,creatures,low plants,things,land"
```

Lệnh thứ hai tắt lần lượt từng thứ và in thời gian vẽ còn lại. Thêm `heap,` ở đầu danh sách thì thứ đã tắt sẽ tắt luôn. Chạy ở `--resolution 320x180` thì biết riêng sức của bộ xử lý.

Trong game: phím **F** hiện FPS, bấm tiếp để chọn tối đa 60, tối đa 120 hoặc không giới hạn.

## Ca trực và người viết

- Việc giao cho máy chạy một mình phải tự dừng, tự dọn chương trình nó mở, và ghi báo cáo người thường đọc được.
- Muốn biết ca trực có tự làm không: để yên, vài phút sau xem số việc có tăng không.
- Mô hình nhỏ viết hội thoại dài thì rối. Giao từng câu một, mỗi câu một đề tài, viết nhiều bản rồi giữ câu điểm cao nhất.
- Người biên tập máy chỉ nên cho điểm. Cho nó sửa thì nó chép cả lời nhận xét vào chỗ câu thoại.
- Không nới ngưỡng bài thử để cho qua. Ngưỡng sai thì nói rõ vì sao rồi mới đổi.
- Quái nhảy qua đầu con khác là đúng luật, chạy xuyên trên mặt đất mới là lỗi: bài thử phải phân biệt hai việc đó.

## 5. Học từ đâu

- [Godot: tối ưu cảnh 3D](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html)
- [Diễn đàn Godot: đám đông nhân vật có xương](https://forum.godotengine.org/t/performance-of-crowds-of-animated-rigged-characters-in-3d/130409)
- [GDC 2019: vẽ đàn xác sống](https://gpuopen.com/gdc-presentations/2019/gdc-2019-agtd4-high-zombie-throughput-in-modern-graphics.pdf)
- [Tam giác nhỏ làm tốn điểm ảnh ra sao](https://blog.selfshadow.com/publications/overdraw-in-overdrive/)
- [Unity: vẽ số lượng vật rất lớn](https://unity.com/blog/rendering-at-scale-efficient-strategies-for-massive-object-counts)

## Đồng đội, cổ tay, ca trực (24/12)

- **Kẹt sát vật:** ngưỡng "được đứng" phải thấp hơn ngưỡng "tìm đường" (0,26 và 0,32). Bằng nhau thì có chỗ đứng được mà không ô đường nào nối tới, nhân vật đứng chết. Kẹt thật thì tìm ô có đường gần nhất rồi lách ra.
- **`bool(x)` với x = null làm hỏng cả hàm:** cú đánh mất sát thương mà game không dừng. Viết `x == true`. Thấy một chương thắng ít lạ thường thì tìm lỗi mã trước, đừng vội giảm quái.
- **Người chơi máy hết giờ không có nghĩa là quái ở chỗ không tới được:** xem người chơi máy đứng ở đâu đã.
- **Luồng chính của ca trực phải bắt mọi lỗi:** nó ngã là cả ca ngã theo. Đọc sổ chung thì chép ra bản riêng rồi mới đọc.
- **Ảnh ra đòn:** chờ một khung hình sau khi tạo nhân vật rồi mới `play`, nếu không cây động tác chưa sẵn sàng và ảnh chỉ ra dáng đứng.
- **Cổ tay:** đo bằng `nan/co_tay.gd`, xem bằng `nan/anh_tay.gd`. Đạt số mà chưa xem ảnh ra đòn thì chưa xong.
- **Quái và đồng đội:** quái nhắm Cai. Chỉ một con thỉnh thoảng quay sang đồng đội, trừ khi Bram gọi. Chiêu nhắm vào Cai không trúng đồng đội.

## Từ điển có khóa là node đã xóa (24/12)

`for b in tu_dien` mà khóa là node đã bị `free` thì có thể **lặp vô tận** (đo được: 128 khóa, vòng lặp không dừng) hoặc bỏ sót khóa. Game đứng hình, không báo lỗi. Hãy dùng `get_instance_id()` làm khóa, hoặc xóa khóa ngay khi vật thể biến mất. Mã chơi thật đã rà ngày 24/12, không có chỗ nào mắc.

## Thế đỡ và sáu món vũ khí của Cai (26/12)
- Hết đòn phải hoà dần về thế đứng. Thiếu một lần hoà là tay nhảy 37 cm trong một khung hình; kiếm che được lỗi này vì đòn của nó kết thúc gần thế đứng.
- Điểm bắt đầu hoà là tư thế gốc của động tác, không phải tư thế đã né áo, nếu không phần né bị cộng hai lần.
- Lấy vũ khí sau lưng: nắm vào cán ở đúng chỗ tay chạm tới, vòng qua vai rồi mới trượt về chỗ cầm. Nối thẳng hai vị trí thì cán xuyên người.
- Thử từng món với áo giáp có khiên: khiên chỉ cầm cùng kiếm.
