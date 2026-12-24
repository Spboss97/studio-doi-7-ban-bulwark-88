# Đợt hai: đi tiếp khi xong phần của mình ở đợt một (Chủ Tọa xếp 24/12)

Chủ dự án nhắc lại lần hai: khi vắng mặt, chia đều việc nâng đồ hoạ cho mọi quản lý, từng map, từng quái, từng boss phụ, từng tinh anh; thêm xương, thêm chi tiết, tìm lỗi chuyển động; nhà, đồ vật, đất đá, đường, cây cối phải rõ và đẹp. **Không hỏi lại, không gọi SPBoss.** Xong một mục thì đẩy lên nhánh rồi làm mục kế.

## Đợt một tới đâu (main 52239bc)

**Chủ Tọa duyệt, 24/12:** Quản lý 2 (lính xương, hồn lạnh, tu sĩ sương, Gunnar, Mari, `phu_04 phu_05`) và Quản lý 3 (`phu_07 phu_08`, cánh quạ và dơi) đã gộp, thử đạt, đã xem ảnh. Quản lý 3 làm tiếp map chương 6, 7: vật riêng trong `scripts/vat_c06.gd`, `vat_c07.gd` (xem "Cách cắm"), chỉ thêm, không dời vật cũ, chạy `thu-ket.py`; đẩy lên từng chương. Xong rồi mới tới `ta_doi_do ta_dom_lua ta_qua_sat`. Ai cũng đẩy lên theo từng món nhỏ để tôi duyệt kịp.

| Người | Đã vào main | Còn lại |
|---|---|---|
| Quản lý 1 | nhà cửa, lâu đài, `phu_01 phu_02 phu_03`, `linh_khien cung_gai ky_si` | trùm 8 cả hai thân |
| Quản lý 2 | đồ vật, `phu_04 phu_05 phu_06`, động tác phim | **nặn lại người và lưới da của Cai, giữ khuôn mặt đã nặn, trước hết** (`nan/mau/cai/PHIEU.md`), rồi map chương 3, 4, 5 |
| Quản lý 3 | rà chỗ kẹt trên 120 map; đất, đá, đường, nước, cỏ; bảng lỗi chuyển động | map chương 6, 7 |
| Quản lý 4 | đủ 12 tinh anh, luật ngón tay, phế tích và đồ u ám | `phu_09 phu_10` thêm xương và chi tiết; map chương 8, 9. **Không sửa `cai` nữa**, Quản lý 2 đang giữ |
| Chủ Tọa và họa sĩ | trùm 1, 2, 3, 4, 5, 9 đủ hai thân | trùm 7, nặn lại trùm 2; phim để sau cùng |

## Tình hình 24/12, main 296afbc: đọc bảng này, nó mới hơn bảng trên

| Người | Vừa vào main | Làm tiếp |
|---|---|---|
| Quản lý 1 | trùm 8 hai thân, 18 vật phẩm (gộp tới b722868) | `ta_linh_khien ta_cung_gai ta_ky_si`: xem lại lúc chạy và đánh trong bão; map chương 1, 2, làng chài |
| Quản lý 2 | **Cai mới: đầu liền da, tóc bay, tay mới. Chủ Tọa đã xem, đẹp, đã gộp (c2f0bfb)**, chờ chủ dự án duyệt | 1. Rẽ ngôi còn lộ một vệt da hồng chạy từ trán lên đỉnh: thu hẹp, cho chân tóc mọc sát. 2. Đường may ở vai áo da và khăn sau lưng thủng lỗ chỗ: vá. 3. Rồi thêm chi tiết map chương 3, 4, 5 |
| Quản lý 3 | gộp hết tới 5610c0f; `hinh.res` đã dựng lại | **Xem mục "Quản lý 3: đợt ba" ngay dưới** |
| Quản lý 4 | 25 vật phẩm; `soi`, `phu_09`, `phu_10`; đồng đội không còn đứng im (gộp tới 7e6789f) | 1. Ngón út tay phải mở ra ở `stab`, `thrust` (mọi thân người). 2. 43 lỗi nặng còn trong `nan/LOI-CHUYEN-DONG.md`, trừ thân `trum_02 trum_07` của họa sĩ. 3. Map chương 8, 9: nhà, đồ vật nhìn gần |

**Phim (chủ dự án, 24/12): hoàn thành toàn bộ game rồi mới dựng phim.** Không ai xuất thân cho phim, không dựng khung nào cho đến khi có lời mới. Cai vẫn đang được Quản lý 2 sửa lỗi; chưa đưa bản mới xuống máy chủ dự án.

### Quản lý 3: đợt ba (chủ dự án bảo giao, 24/12)

Làm từ trên xuống, xong phần nào đẩy phần đó. Lấy `main` mới nhất trước khi bắt đầu.

1. **Bản nhẹ của `ta_qua_sat` và `ta_doi_do`.** Đang khoảng 45.000 tam giác. Hạ còn quanh 20.000, ở góc máy chơi nhìn không thấy khác. Thân đầy đủ giữ nguyên. Chụp cạnh nhau bản nhẹ và bản đầy đủ. FPS chủ dự án đang cho tạm dừng đo, nên không đo.
2. **Hai chỗ giãn:** `ta_qua_sat` lúc `die` (18 cm), `ta_doi_do` ở `attack2` (19 cm); dây đai chìm đất lúc chết.
3. **Thử ba tinh anh trong trận.** `ta_dom_lua` Chủ Tọa đã thử: `choi` trên `c01-an1` thắng, trên `c09-an1` Cai thua ở cả bầy 35 con, không lỗi mã. Còn `ta_qua_sat` và `ta_doi_do` chưa gặp trận nào: `-- choi res://maps/TÊN.json con=40 chuong=N` ở chương có họ quạ và dơi (`maps/quai.json`). Xem thêm lúc chạy và đánh trong bão: `nan/chup_gio.gd`, vải và cánh không được xuyên thân.
4. **Vật riêng cho map chương 10** (Chủ Tọa giao lại phần này): `c10-an1` Sân Gương Hiệp Sĩ, `c10-an2` Gốc Táo Đầu Tiên. Viết trong `scripts/vat_c10.gd`, chỉ thêm, giữ món đang có. Gợi ý: gốc táo cổ thụ rễ ôm chín quả chuông cho nhiệm vụ "Nhịp thứ mười"; dãy gương vỡ mỗi mảnh soi một hiệp sĩ; giáp phục quỳ thành hàng; đèn đá tắt dần về phía tháp. Đúng cốt truyện: trước chương 9 Cai chưa nhớ mình là ai, chương 10 thì đã nhớ.
5. **Nhiệm vụ ẩn cần nhìn thấy được:** ba đống lửa ở `c08-an1`, năm hốc đất và hạt giống ở `c09-an1`, chín chuông ở `c10-an2`. Hiện chỉ có chỗ chạm, chưa có vật. Tránh đè lên món mới của Quản lý 4.
6. **Nấm chung `mushrooms`:** ban ngày mũ sáng đều như mảng phẳng. Giảm tự sáng, thêm khối và gân mũ, đêm vẫn được sáng nhẹ.
7. **18 món mọc hoang** trên map thật (`-- trade THƯ_MỤC res://maps/TÊN.json`): món nào chìm trong cỏ thì nâng lên hoặc cho cỏ quanh nó thấp xuống.

Thử trước khi đẩy: `thu-ket`, `dao`, `quest finds foes`, và chụp ảnh từng map đã sửa. Báo vào `PHOI-HOP.md` ở nhánh của mình. Không sửa `scripts/bag_ui.gd trade_ui.gd hud.gd party.gd`, `giao-dien/`: Chủ Tọa đang thay khung cửa sổ.

**Mới trong game, ai nặn thân cũng cần biết:** gió, mưa, tuyết, nước nay tác động lên mọi thân (`scripts/air.gd`, `Actor._weather`, `scripts/traces.gd`). Gió đẩy mọi springs, nên vải và lông dài cần shields. Xem bằng `nan/chup_gio.gd`. Bản đồ phím M vẽ nhà từ `KINDS` và cây từ `TREES`; món mới có khung chữ nhật từ 3,4 m² trở lên sẽ hiện như mái nhà.

## Lỗi chuyển động nặng: ai sửa thân nào (bảng `nan/LOI-CHUYEN-DONG.md`)

| Người | Thân | Ghi chú |
|---|---|---|
| **Họa sĩ** | `trum_02 trum_07` | nặn lại bằng luật ngón tay mới |

Xem hình trước khi sửa: con số chỉ nói chỗ nghi. Giữ độ dài động tác và mốc `strike`. Sửa xong dò lại: `GODOT=... python3 tuyen/thu-chuyen-dong.py TÊN`.

**Chất liệu trong `thing.gdshaderinc`:** 8 đá đẽo, 9 gỗ cũ (Quản lý 1), 10 đá tảng (Quản lý 3). Ai thêm chất mới thì lấy số 11 trở đi và ghi vào dòng đầu tệp.

**Cây thông và thủy tùng** nay khoảng 17.500 tam giác một cây. Map rừng có nhiều cây, nên Quản lý 4 làm thêm bản nhẹ cho cây đứng xa (khoảng 4.000), trông vẫn vậy ở góc máy chơi.

## Đợt hai: chia theo chương

| Người | Map: soát và làm giàu | Tinh anh: soát, thêm xương và chi tiết | Hoạt ảnh chết riêng cho quái thường |
|---|---|---|---|
| **Quản lý 1** | chương 1, 2 và làng chài | `ta_linh_khien ta_cung_gai ta_ky_si` | `linh_khien cung_gai ky_si` |
| **Quản lý 2** | chương 3, 4, 5 | `ta_linh_xuong ta_hon_lanh ta_tu_si_suong` | `linh_xuong hon_lanh tu_si_suong` |
| **Quản lý 3** | chương 6, 7 | `ta_doi_do ta_dom_lua ta_qua_sat` | `doi_do dom_lua qua_sat` |
| **Quản lý 4** | chương 8, 9 | `ta_soi ta_nhen_dem ta_coc_dam` | `soi nhen_dem coc_dam` |
| **Chủ Tọa** | chương 10, lâu đài, ánh sáng và thời tiết mọi chương | | |

**Với mỗi chương map**
1. Chụp ở góc máy chơi ít nhất sáu chỗ: cửa vào, trại, chỗ trùm, đường chính, bờ nước, góc rìa. Trong kho có `cXX-an1`, `cXX-an2` cho mỗi chương; ai có bản chép map chính thì dùng thêm.
2. Tìm chỗ trống, chỗ phẳng, vật lặp cạnh nhau, vật lơ lửng hoặc chìm, chỗ nhìn không ra là gì.
3. Làm ba món vật **chỉ chương đó có**, theo đúng câu chuyện của vùng (xem `biome.gd`), để người chơi nhìn là biết đang ở chương nào. Tệp mới tên `scripts/vat_cXX.gd` để không giẫm lên nhau.
   **Cách cắm:** không phải sửa `world.gd` hay danh sách nào. Đặt tên vật là `cXX_TÊN` (ví dụ `c10_bell`), viết trong `scripts/vat_cXX.gd` với bảng `KINDS` và hàm `make(kind, i)`; game tự tìm theo tên. Mẫu: `scripts/vat_c10.gd` (bồn nước trăng, chuông bạc vỡ, thuyền đưa tang vua), đã đặt ở `maps/c10-an1.json`. Lỗi dễ mắc: `for a in b: x; for c in d: y; z` trên một dòng thì `z` nằm trong vòng lặp con.
4. Vật mới không chặn lối: chạy `python tuyen/thu-ket.py cXX`. Ghi số tam giác thêm vào mỗi map.
5. Tệp map trong kho chỉ thêm vật, không dời vật cũ. Map chính nằm trên SPBoss: ghi đề nghị vào `PHOI-HOP.md`, Chủ Tọa đưa vào sau.

**Với mỗi tinh anh:** mức 50 đến 90 nghìn tam giác; thêm xương ở hàm, tai, đuôi, ngón, dây, vải; nhìn từ máy chơi phải khác hẳn con thường.

**Với hoạt ảnh chết:** mỗi loài ngã theo cách của nó, vũ khí rơi theo sau, nằm yên trên đất, không chìm quá 5 cm.

---

# Đợt nâng đồ hoạ (24/12, chủ dự án vừa giao; Chủ Tọa chia)

Chủ dự án: "giao đều công việc cho tất cả quản lý… nâng cấp đồ hoạ cho từng map, từng quái, từng boss phụ và tinh anh. Thêm xương và thêm chi tiết, tìm lỗi chuyển động nữa. Tăng thêm chi tiết cho map, nhà và các vật phẩm khác phải rõ và đạt chất lượng tốt. Đất đá và đường, cây cối nữa."

Đợt này đi **trước** các việc còn lại ở bảng đêm bên dưới. Việc đang làm dở thì làm xong đã. Luật chung của đêm vẫn giữ: không hỏi, không xin phép, không gọi SPBoss.

## Chia việc: mỗi người một phần map và một phần nhân vật

| Người | Phần map (chỉ người này sửa) | Boss phụ | Quái thường | Thêm |
|---|---|---|---|---|
| **Quản lý 1** | **Nhà và công trình:** `hut stall tent yurt forge` trong `props.gd`; `wall roof house round_tower cone bridge` trong `props2.gd`; `haven.gd`, `joinery.gd`, `castle.gd` | `phu_01 phu_02 phu_03` | `linh_khien cung_gai ky_si` | Lâu đài và làng chài đang làm dở |
| **Quản lý 2** | **Đồ vật:** `jar anvil fire bench chair crate barrel sack goods trough lantern bridge sign_ boat` trong `props.gd`; `shore.gd`; rương và đồ rơi trong `loot.gd` | `phu_04 phu_05 phu_06` | `linh_xuong hon_lanh tu_si_suong` | Cảnh Mari dìu Cai đang làm dở |
| **Quản lý 3** | **Đất, đá, đường, nước, cây cỏ:** `land.gd`, `biome.gd`, `ground water plant` trong `shaders/`; `tree stump fallen rocks grass reed fern lily litter` trong `props.gd`; `flower rubble` trong `props2.gd` | `phu_07 phu_08` | `doi_do dom_lua qua_sat` | **Dò lỗi chuyển động cho mọi thân** (mục dưới) |
| **Quản lý 4** | **Phế tích và đồ rùng rợn:** `pillar` trong `props.gd`; `bone skull spike figure plinth flag grown candle` trong `props2.gd` | `phu_09 phu_10` | `soi nhen_dem coc_dam` | Sáu quái tinh anh còn lại, rồi soát lại sáu con đã có |
| **Chủ Tọa** | Ánh sáng, trời, thời tiết; soát từng map trong 100 map bằng ảnh; đo FPS | cùng họa sĩ: trùm chính 1 đến 9 | | Phim mở đầu, gộp nhánh |

`props.gd`, `props2.gd`, `rivals.py`, `beasts.py`, `beasts_men.py` có nhiều người cùng sửa: **chỉ sửa hàm của mình**, không sắp xếp lại tệp, không đổi hàm dùng chung. Cần đổi hàm chung thì thêm hàm mới cạnh nó. `human.py`: Quản lý 2. `bones.py`, `moves.py`: Quản lý 4.

## Thế nào là đạt

**Nhà, đồ vật, đất đá, cây**
- Nhìn từ máy quay của game là nhận ra ngay món gì, làm bằng gì. Gỗ có thớ, đầu ván và đinh; đá xây có viên, mạch và góc sứt; mái có từng lớp; kim loại có cạnh sáng và gỉ.
- Cạnh vát chứ không sắc như hộp. Chân vật bám đất: có rêu, đất, cỏ hoặc bóng tối ở chỗ tiếp đất. Không vật nào lơ lửng hay chìm.
- Cùng một loại có ít nhất ba dáng khác nhau, theo số thứ tự đã có trong `make(kind, i)`.
- Đường có mép tự nhiên, vết bánh xe, sỏi, chỗ mòn; đất đổi dần sang cỏ. Cây có rễ, vỏ, tán nhiều lớp và vẫn đung đưa theo gió.
- **Không đổi tên, kích thước chiếm chỗ và vật cản** của món đồ: 100 map đã đặt theo số đó.

**Boss phụ, quái, tinh anh**
- Thêm chi tiết thật (mặt, bàn tay, giáp, lông, vải, vết sẹo), không chỉ chia nhỏ lưới. Người dùng bộ 159 xương; quái thêm xương ở chỗ cần cử động: hàm, tai, đuôi, ngón, cánh, vải, dây.
- Giữ tên thân, tên động tác, độ dài và mốc `strike`. Mỗi thân có bản nhẹ trong `nhan-vat/xa/`.
- Mức tham khảo: boss phụ 60 đến 120 nghìn tam giác; tinh anh 50 đến 90 nghìn; quái thường 15 đến 35 nghìn, vì một map có tới 100 con.

**FPS:** máy chủ dự án cần 60, máy mạnh cần 120. Không ai đo được trên máy đám mây, nên ghi số tam giác trước và sau; Chủ Tọa đo khi chủ dự án có mặt. Đồ vật lặp nhiều thì chi tiết nên nằm trong shader hơn là trong lưới.

## Chủ Tọa đã xem ảnh trong game: chỗ yếu cần sửa trước

Xem ở `c03-m01` (buổi sáng, sương) và `c10-an1` (hoàng hôn), đúng góc máy chơi.

| Chỗ yếu | Người sửa |
|---|---|
| Vũng nước là mảng trắng phẳng, viền gắt. Cần thấy đáy, viền đất ướt sẫm, phản chiếu trời nhẹ, gợn khi mưa | Quản lý 3 |
| Đường đất một màu, ít chi tiết. Cần vết bánh xe, dấu chân, sỏi, đất khô nứt và chỗ ẩm | Quản lý 3 |
| Đường lát đá: mạch đen đều như nét vẽ, mặt đá phẳng. Cần cạnh mòn, viên lún viên nhô, rêu và cỏ mọc trong mạch, mép đường lẫn vào đất | Quản lý 3 |
| Tảng đá nhẵn, ít góc. Cần mặt vỡ, vết nứt, địa y, đá con quanh chân | Quản lý 3 |
| Cỏ là từng mảng dừng đột ngột ở mép đất. Cần thưa dần và có bụi lẻ | Quản lý 3 |
| Trụ đá là ống trơn. Cần rãnh dọc, đầu trụ, mảng vỡ, dây leo | Quản lý 4 |
| Cờ: rách theo răng cưa đều, hình thêu mờ | Quản lý 4 |
| Lò rèn: gạch đều tăm tắp, thiếu muội than quanh miệng lò | Quản lý 1 |
| Bậc và lan can đá quá vuông, không sứt | Quản lý 1 |
| Cầu gỗ đã khá. Thêm ván vỡ, đinh, rêu phía sát nước | Quản lý 2 |

Cây, cầu gỗ, đèn treo và hoa đang đẹp: giữ phong cách đó làm chuẩn cho phần còn lại.

## Dò lỗi chuyển động (Quản lý 3 dò, chủ của thân đó sửa)

Chạy trên mọi thân, mọi động tác, ghi kết quả thành bảng `nan/LOI-CHUYEN-DONG.md`: thân, động tác, giây, lỗi, nặng hay nhẹ. Dùng lại `do_tay.gd`, `co_tay.gd`, `soat.py`, `thu_trum.gd`.
- bàn chân trượt hoặc chìm đất; tay, vũ khí, áo xuyên qua người
- khớp gập ngược, cổ tay vặn, khuỷu xòe; vũ khí rời tay
- giật khi nối hai động tác hoặc khi lặp; vải, tóc, đuôi văng loạn
- lúc chết: thân lơ lửng, chìm hoặc còn rung

## Cách nộp

1. Gộp `main` trước khi bắt đầu.
2. Làm theo lô nhỏ, khoảng ba món hoặc một thân. Xem ảnh trước và sau ở góc máy của game, tự chấm, chưa đạt thì làm lại.
3. Chạy bài thử liên quan (`quest finds foes rivals`, bộ sưu tập, `co_tay.gd`), đẩy lên nhánh mình, ghi commit vào `PHOI-HOP.md`.
4. Chủ Tọa gộp và xem lại; phần chưa đạt sẽ ghi vào bảng để làm lại.

---

# Lịch làm việc đêm 24/12 (Chủ Tọa xếp, chủ dự án đang ngủ)

Chủ dự án dặn: cả đội tự làm theo lịch, **hạn chế việc phải hỏi hay phải xin phép**.

## Luật chung cho đêm nay

1. Làm trong máy đám mây và nhánh của mình. Không gọi máy SPBoss, không dùng lệnh cần chủ dự án bấm đồng ý, không mở câu hỏi cho chủ dự án.
2. Gặp chỗ phải chọn: chọn phương án dễ sửa lại nhất, ghi một dòng "đã tự chọn … vì …" vào `PHOI-HOP.md` trên nhánh mình.
3. Bắt đầu bằng cách gộp `main`. Xong phần nào thì thử, commit, đẩy lên nhánh mình phần đó. Không đẩy vào `main`, không mở pull request, không xóa tệp của người khác.
4. Chủ Tọa gộp các nhánh vài giờ một lần. Muốn gộp phần nào thì ghi commit vào `PHOI-HOP.md`.
5. Không đưa khóa, mật khẩu, `.env`, bản đóng gói vào git. Không ghi tên model vào tệp.
6. Truyện: trước chương 9 không ai nói rõ Cai là ai, anh đã chết, hay Elen là em gái anh.
7. Báo đúng sự thật: cái gì chưa thử thì ghi "chưa thử".

## Ai làm gì, theo thứ tự

| Người | 1 | 2 | 3 |
|---|---|---|---|
| **Quản lý 1** | Xong thân thứ hai của Vua Không Tên | **Cho phim:** động tác vua của Phim 1 và 2 (đứng dậy khỏi bậc thềm, bắt mũi thương bằng hai ngón tay, nghiêng đầu nhìn thương, cúi sát mặt, chiêu cuối đập vỡ giáp); xuất vua và lâu đài ra `.blend` bằng một lệnh | Nâng cấp lâu đài, rồi làng Sóng Ru |
| **Quản lý 2** | `crouch`, `sneak`, `sit_ground`, `sit_seat`, rồi `die`, `rise` của Cai | **Cho phim:** Cai mặc bộ giáp mạnh nhất, mỗi mảnh giáp là một vật rời để vỡ được; động tác đứng dậy giữa sân, giơ thương, lao đâm, bị hất văng khỏi vách, nằm trên cát rồi mở mắt; Mari ngồi bên, che miệng. Lệnh xuất `.blend` | Khớp 87 xương mặt vào mặt mới của Cai khi có `nan/mat-cai/` |
| **Quản lý 3** | Chương 7: đổi chỗ hai lối vào (xem dưới) | **Âm thanh trong game:** `scripts/sound.gd` theo mục dưới | Bài thử cho phần âm thanh, rồi rà 98 map chính tìm chỗ kẹt |
| **Quản lý 4** | Chín quái tinh anh còn lại, ba con một lần | Động tác chết riêng (`die`) cho 12 loài quái thường | Đưa sáu đồng đội vào `Ally.ALL` kèm chiêu, chạy `quest ally` cho từng người |
| **Chủ Tọa** | Dựng ba phim mở đầu bằng Blender | Gộp nhánh, thử lại, duyệt | Thân thứ hai các trùm (cùng họa sĩ), trùm gác tháp chương 10 |

### Phim: cách nối các phần

Kịch bản: `COT-TRUYEN-MO-DAU.md` mục 5. Chủ Tọa dựng cảnh, ánh sáng, khói lửa, máy quay, và dùng bản đang có trong lúc chờ. Quản lý 1 và 2 giao tệp thì thay vào, nên **giữ nguyên tên xương và tên động tác đã có**. Tên động tác mới bắt đầu bằng `phim_`.

### Chương 7: lối vào map ẩn

`c07-an2` (nhận nhiệm vụ) đang ở map 7, còn `c07-an1` (nơi làm nhiệm vụ) ở map 5, nên người chơi phải quay ngược. Đề nghị:
- `c07-an2` Vườn Kín Của Hoàng Hậu: chuyển sang `c07-m01` Sân Trong Còn Đứng.
- `c07-an1` Đấu Trường Dưới Hào: chuyển sang `c07-m06` Hai Tầng Hào.

Sửa cả câu gợi ý và bảng trong `MAP-AN.md`. 18 lối còn lại đã xem bằng ảnh chụp trong game: hợp cảnh, giữ nguyên. Thử 198/198 đạt trên SPBoss.

### Âm thanh trong game

Danh sách 301 tiếng và tên từng tệp: `tuyen/am-thanh.py`. Tệp tiếng chưa làm (cần card hình của SPBoss), nên game **phải chạy bình thường khi thiếu tệp**.
- `class_name Sound`: khoảng 24 loa trong không gian và 8 loa phẳng dùng lại; tai nghe đặt ở Cai; ba kênh Nhạc, Tiếng, Cảnh; cùng một tiếng cách nhau ít nhất 60 ms; chạy `--headless` thì im.
- Gắn vào: gồng và nổ của chiêu (`Fx`), đòn và bước chân của Cai theo mặt đất, quái kêu, đau, chết; trùm gầm, đổi dạng, chết; nhặt đồ, mở rương; menu, túi đồ; thời tiết và sấm; nhạc theo vùng, theo trận, theo hồi của trùm.
- Ba thanh chỉnh âm lượng trong menu, có lưu.
- Bài thử: tạo tiếng giả ngắn lúc chạy, đếm xem mỗi việc có gọi đúng tên tiếng không.

## Thêm ngày 24/12: nặn hình vật phẩm mới

Xem `VAT-PHAM-MOI.md`. QL1: quặng rèn và 5 vật nhiệm vụ. QL3: cây, nguyên liệu, thực phẩm. QL4: thuốc, linh dược, 5 vật nhiệm vụ, món ăn. QL2: không nhận, làm Cai trước. Xong việc đang làm dở rồi hãy bắt đầu.
