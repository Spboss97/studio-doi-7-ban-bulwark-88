# Trùm cuối: Vua Không Tên

Hai thanh máu, hai độ khó, mười lăm chiêu. Mỗi chiêu một động tác xương riêng. Mã: `scripts/king.gd` (ông nghĩ và đi đứng), `scripts/decree.gd` (hình và vùng sát thương), `nan/boss_10.py` (động tác).

## Trận đấu diễn ra thế nào

| | Mạng thứ nhất | Mạng thứ hai |
|---|---|---|
| Tên trên thanh máu | Vua Không Tên | Vua Không Tên, Mặt Trời Đã Tắt |
| Máu | 1050 | 1600 |
| Số chiêu | 8 | 15 |
| Nghỉ giữa hai chiêu | 1,55 giây, còn nửa máu thì 1,2 | 1,15 giây, còn nửa máu thì 0,85 |
| Tốc độ ra đòn | 1,0, còn nửa máu thì 1,06 | 1,08, còn nửa máu thì 1,17 |
| Nối chiêu | còn nửa máu: 25% số lần | 55% số lần ông nối thẳng sang chiêu hợp với chiêu vừa ra |
| Bóng lặp lại | không | dưới nửa máu, Tam Trảm và Xuyên Nhật lặp lại một lần nữa sau 0,55 giây |
| Khi còn 2/3 và 1/3 máu | Phán Quyết, rồi Quỳ Trước Ta | Hồi Chuông Thứ Mười |

**Đứng Dậy (4,6 giây).** Hết thanh máu đầu, ông quỳ một gối, chống kiếm. Vành nhật tắt rồi cháy lại, ông đứng thẳng lên, thanh máu đầy trở lại. Lúc ấy không đánh được ông. Ở giây 2,85 ai đứng trong 4,6 mét bị hất ra. Hết thanh máu thứ hai ông mới chết. Cai gục hoặc bỏ chạy thì ông về lại mạng đầu, máu đầy.

Ông không dùng lại ba chiêu vừa ra. Chiêu nào đã ra nhiều thì ít được chọn hơn, nên trận nào cũng thấy gần đủ bộ.

## Cách đọc bảng

- **Mốc đòn**: giây mà đòn chạm, tính từ lúc bắt đầu động tác, ở tốc độ 1,0.
- **Mất máu**: đo với Cai 120 máu, không giáp, đứng yên từ đầu đến cuối chiêu. Số đo cũ, trước khi cân lại 24/12; giờ đòn của ông nặng gấp 1,48 lần (`HARD` hàng thứ mười trong `foe.gd`).

## Tám chiêu có từ mạng thứ nhất

| Chiêu | Động tác xương | Báo trước | Mốc đòn | Mất máu | Né |
|---|---|---|---|---|---|
| **Nhát Kiếm Hờ Hững** (`attack3`) | xoay hông trước, vai rồi khuỷu theo sau, kiếm quét ngang từ phải sang trái | quạt cam 3,7 m | 0,86 | 20 | lùi hai bước |
| **Tam Trảm Vô Danh** (`tram`) | chém, trả ngược, rồi hai tay giơ kiếm bổ xuống. Mỗi nhát một bước chân | hai quạt, rồi một dải thẳng | 0,80 · 1,30 · 2,00 | 64 | hai nhát đầu lùi, nhát bổ bước sang bên |
| **Xuyên Nhật** (`dam`) | hạ trọng tâm, rút khuỷu ra sau lưng, lao và duỗi hết tay | tia sáng nối mũi kiếm, dải dài 8 m | 0,95 | 26 | bước sang bên |
| **Bước Vào Hư Không** (`buoc`) | thu mình vào áo choàng rồi biến mất, trồi lên sau lưng Cai với kiếm đã giơ | bóng tối dưới chân | 1,26 | 25 | chạy thẳng, đừng quay lại |
| **Tước Tên** (`tuoc`) | tay trái mở ra rồi nắm lại kéo về, kiếm đợi ngang hông rồi đâm | luồng tím 9 m, rồi dải đỏ | 1,02 · 1,60 | 36 | ra khỏi luồng tím, hoặc lướt ngang ngay sau khi bị kéo |
| **Vành Nhật Bay** (`vanh`) | với tay ra sau lưng gỡ vành nhật, vung cả thân ném đi, giơ tay đón về | luống cam rộng 2,3 m | 1,02 · 1,88 | 42 | bước khỏi luống, đừng vào lại quá sớm |
| **Quỳ Trước Ta** (`quy`) | nhấc gối, giậm, rồi kiếm hất từ đất lên | vòng 3,5 m, rồi một luống lửa (mạng sau: ba) | 0,84 · 1,52 | 64 | ra xa cú giậm, đứng giữa hai luống |
| **Phán Quyết Vương Quyền** (`throne`) | hai tay nâng kiếm quá đầu rồi cắm xuống đất | ba vòng nối nhau | 1,05 · 1,43 · 1,84 | 44 | vòng nào nổ rồi thì bước vào vòng đó |

## Bảy chiêu chỉ có ở mạng thứ hai

| Chiêu | Động tác xương | Báo trước | Mốc đòn | Mất máu | Né |
|---|---|---|---|---|---|
| **Vòng Xoáy Hoàng Hôn** (`xoay`) | cả thân quay hai vòng trên gót chân, kiếm thành bánh xe quanh người, rồi khựng lại | hai vòng 3,8 m hút người vào, rồi vành lửa 2,4 đến 6,6 m | 1,00 · 1,40 · 1,98 | 38 | sau vòng thứ hai hãy áp sát ông |
| **Gọi Kiếm Người Chết** (`goi`) | bàn tay trái mở ra, nâng kiếm của người chết lên khỏi đất, rồi một ngón tay chỉ sai chúng đi | bốn vòng dưới chân Cai, rồi kiếm quay mũi về phía anh | 1,20 · 1,50 · 1,80 · 2,10, kiếm bay ở 2,95 | 71 | đi liên tục theo vòng rộng |
| **Bão Kiếm** (`bao`) | một tay chém phải, trái, rồi từ dưới lên, cuối cùng đâm. Tay kia vung ra sau giữ thăng bằng | ba quạt hẹp, rồi dải 6,7 m | 0,70 · 1,12 · 1,54 · 2,16 | 75 | giữ khoảng cách, nhát cuối bước sang bên |
| **Mặt Trời Rơi** (`roi`) | nhún gối, nhảy lên 5 m, treo dưới vành nhật nằm ngang, rồi rơi xuống sau mũi kiếm | bóng ông theo Cai rồi dừng lại | 1,72, sóng lửa sau đó 0,55 | 39 | lướt đi khi bóng dừng, rồi lướt ngược vào qua vành lửa |
| **Khóa Hai Lối** (`khoa`) | bàn tay mở nâng hai tường lửa lên, bổ xuống như rìu, rồi tới lượt thanh kiếm bổ xuống | hai tường lửa, nửa đường tím rồi nửa đường cam | 1,10 · 1,90 · 2,50 | 48 | đổi bên một lần |
| **Nhật Thực Đen** (`eclipse`) | vương miện rời đầu, lơ lửng trên vuốt tay trái giơ cao, che mặt trời | bốn luồng tối | 1,05 · 1,30 · 1,55 · 1,79 | 104 | đi theo chiều quay |
| **Hồi Chuông Thứ Mười** (`chuong`) | cắm kiếm đứng trên đất như một quả chuông, nắm tay kia gõ vào không khí ba lần | gần, rồi xa, rồi khắp nơi trừ một cửa | 1,24 · 1,98 · 2,80 | 50 | lùi ra, bước vào, rồi tìm cửa |

## Đã đo

| Bài thử | Kết quả |
|---|---|
| Cai đứng yên | cả mười lăm chiêu đều trúng |
| Cai chỉ đi bộ tránh vùng báo, không lướt, mỗi chiêu bốn lần | tám chiêu đầu mất nhiều nhất 18 máu một lần. Mạng sau không chiêu nào quá 30 máu một lần |
| Cả trận với Cai không né, mỗi giây ông mất 1/60 thanh máu | mạng đầu hết ở giây 61, ông chết ở giây 127. Đủ 8 chiêu mạng đầu, 13 trong 15 chiêu mạng sau |

**Chưa đo:** một người thật chơi. Máu và nhịp nghỉ có thể phải chỉnh sau khi chủ dự án chơi thử.

## Xem và thử

- Phòng xem đồ (`kho-do.tscn`), mục "Sắc lệnh của Vua Không Tên": cả mười lăm chiêu, kèm cách né.
- `godot --headless --fixed-fps 60 --path . -- quest vua-tran maps/mo-dau-hac-thanh.json`: cả trận.
- `quest vua-ne1`, `quest vua-ne2`: có né được không. `quest vua-tram+dam`: từng chiêu.

## Nối với phim

`king.gd` phát tín hiệu `rises` khi ông đứng dậy và `fallen` khi ông chết hẳn. Cảnh ông ngã gục và thế giới đổi khác bắt đầu từ `fallen`. Trận mở đầu chỉ dùng mạng thứ nhất.

## Thân thứ hai (play 2)

- Tệp: `nhan-vat/trum_10_2.res`, bản nhẹ `nhan-vat/xa/trum_10_2.res`. Dựng: `cd nan && RAYS=24 python3 bosses.py trum_10_2`, rồi `pack.gd`, `xa.gd` như thân đầu. Phần khác thân đầu nằm ở `nan/vua_2.py`; khung xương và 25 động tác dùng chung với `nan/boss_10.py`.
- Khác gì: vỏ giáp nứt, lửa bên trong lộ ra; mặt trời trên ngực sáng lên; vòng sau lưng thành mặt trời đen có quầng lửa và mười chuông; mười thanh kiếm của mười cái tên xoè sau lưng như cánh; vương miện cao thêm, lửa bốc ra; áo choàng cháy từ gấu; lưỡi kiếm bén lửa.
- Mười thanh kiếm có xương riêng (`luoi0L` đến `luoi4R`). `vua_2.fold()` tính cho từng động tác: tay, kiếm hay vương miện tới gần thì chúng gập lại, vòng mặt trời lùi ra. Khe hở nhỏ nhất đo được 0,044 lần đơn vị thân.
- `scripts/king.gd` dựng sẵn cả hai thân lúc vào trận, đổi ở nhịp nổ sáng giây 2,85 của `day`; thân mới nối tiếp đúng chỗ thân cũ đang dừng (`Actor.play_from`). `calm()` trả lại thân đầu.
- Vua đuổi Cai trong 30 m (`leash()`), các trùm khác vẫn 15 m. Trước đó ông tự hồi máu và về play 1 khi bị kéo ra xa.
