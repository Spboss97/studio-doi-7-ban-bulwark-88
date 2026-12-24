# QUY TẮC MỚI (24/12): TOÀN BỘ GAME LÀ TIẾNG ANH CHO TỚI KHI LÀM XONG

Lời chủ dự án: *"trong quá trình dựng game, toàn bộ là tiếng anh và chỉ dịch lại tiếng việt khi đã hoàn thành game"*. Quy tắc cũ "phụ đề vẫn tiếng Việt" **bỏ**. Mọi chữ hiện trên màn hình (lời thoại, phụ đề, nút, bảng, thông báo, nhiệm vụ, mô tả đồ, thời tiết, bản đồ, menu) đều là tiếng Anh.

- **Code và map giữ nguyên câu Việt làm khóa** (giọng đọc tìm tệp bằng câu Việt). `scripts/names.gd` tự đổi lúc hiện: tên riêng theo `maps/ten.json`, mọi câu khác theo `maps/anh/*.json`. Không cần gọi gì, trừ chữ vẽ bằng `draw_string` và chữ gõ dần: gọi `Names.of(...)`.
- **Thêm chữ mới:** chữ giao diện (nút, thông báo, mô tả, mục tiêu nhiệm vụ, câu hỏi) thì ghi `Câu Việt|English` vào một tệp rồi chạy `python3 tuyen/chu_anh.py them TỆP`; lời thoại thì ghi vào tệp `maps/anh/` của nó. Viết thẳng tiếng Anh trong code cũng được. Giữ đúng `%d`, `%s` theo cùng thứ tự.
- **Trước khi đẩy, hai bài này phải đạt:** `python3 tuyen/chu_anh.py` ra `CHU OK`, và `godot --headless --fixed-fps 30 --path . res://main.tscn -- quest chu res://maps/tran-1.json` (mở lần lượt mọi cửa sổ, đọc mọi chữ) ra `RESULT chu OK`.
- **Phông chữ medieval** đã là mặc định: Grenze Gotisch cho tựa, tên và lời thoại (`giao-dien/chu/tua.tres`, `loi.tres`), Texturina cho mọi chữ khác. Đừng đặt phông khác.
- **Khung trò chuyện mới** là `scripts/speech.gd` (tự to nhỏ theo độ dài câu, chữ hiện từng chữ một theo nhịp giọng đọc, chữ lớn, chân dung nhỏ ở góc dưới trái, lựa chọn trượt ra bên phải). Ai cần cho nhân vật nói thì dùng nó, đừng làm hộp chữ riêng.

**Đã vào `main` (24/12, tối):** Quản lý 2 `57785d7`, Quản lý 3 `c72df05`, Quản lý 4 `8b047b0`, Quản lý 1 `b6919e9`. Việc nào trong bảng dưới đã xong thì bỏ qua, làm việc kế. Bài `ally` chạy trên `res://maps/c01-m03.json` (map mẫu mặc định có lối ra quá hẹp, không thuộc game).

# ĐỢT BẢY (24/12, chủ dự án bảo phân công ngay): bảng này mới nhất, đứng trước mọi bảng dưới

Lấy `main` mới nhất trước khi làm. Làm từ trên xuống; xong món nào thì đẩy lên nhánh mình, ghi vào `PHOI-HOP.md`, rồi làm món kế, không chờ hỏi. Chưa làm phim. Không đụng máy SPBoss (chủ dự án đang chơi thử trên đó).

**Chủ Tọa đang giữ, đừng sửa trùng:** `herd.gd`, `folk.gd` (vùng an toàn cho NPC, quái không vào), `hero.gd`, `sheath.gd`, `stride.gd` (Cai đi không trượt chân, tra vũ khí), `loot.gd` và tỉ lệ rớt đồ, 264 bộ áo của quái `nhan-vat/LOÀI-NN.res`, `workplace.gd`. Các phần này sẽ lên `main` ngay sau bảng này.

| Ai | Việc, theo thứ tự | Xong khi |
|---|---|---|
| **Quản lý 1** (trùm) | **1.** Soát mười trùm chương, Kẻ Gác Cổng, Vua Không Tên và mười trùm phụ ở mọi động tác (đứng, đi, chạy, từng chiêu, trúng đòn, ngã, đổi màn): áo, giáp, vũ khí có văng ra, lơ lửng, đâm vào thân hay che mất chiêu không. Gắn lại đúng xương; món nào vướng chiêu thì bỏ. Bỏ mọi vòng sáng, tia chớp, luồng gió **xoay quanh thân**; giữ vòng báo chiêu dưới đất. **2.** Chân trùm có trượt trên đất khi đi và chạy không: đo tốc độ bàn chân lúc chạm đất so với tốc độ thân, sửa cho lệch dưới 0,1 m/giây. **3.** Tinh anh còn mượn thân (`ta_linh_khien`, `ta_cung_gai` trước) | có tấm ảnh từng trùm ở từng chiêu, bài `king` và `rivals` đạt |
| **Quản lý 2** (người) | **1.** Bốn động tác cho Cai: rút kiếm và tra kiếm ở hông phải, lấy và đeo vũ khí sau lưng (`rut_hong`, `tra_hong`, `rut_lung`, `tra_lung`, mỗi cái 0,5 đến 0,8 giây, tay phải). Hiện `sheath.gd` chỉ đưa tay tới chuôi bằng tính toán. **2.** Cai: động tác bắt đầu đi, dừng lại, quay người 180 độ. **3.** Dân làng và chủ tiệm: đo chân trượt khi đi như Quản lý 1, sửa động tác `walk` của ai còn lệch. **4.** Vỏ kiếm, rìu, cung có đâm vào áo choàng hay chân khi chạy, cúi, ngồi không: ghi số cần chỉnh vào `PHOI-HOP.md`. Lò rèn của bạn (`d6ea30f`) trùng với `workplace.gd`: Chủ Tọa gộp, bạn đừng làm tiếp phần này | có ảnh bốn động tác |
| **Quản lý 3** (truyện, nhiệm vụ, cân bằng) | **1.** Sau khi có vùng an toàn: chạy đủ 62 nhiệm vụ phụ và nhiệm vụ truyền thuyết, xem chỗ nhận, chỗ giữ, chỗ quái ra có rơi vào vùng an toàn không, sửa chỗ đặt. **2.** Rương vừa đổi tỉ lệ (`Items.ODDS`, `LATER`, `adventure.gd _fill`): tính người chơi tới mỗi chương có được mấy món mỗi bậc, bao nhiêu vàng, đủ rèn tới cấp mấy; đề nghị số mới nếu thiếu hoặc thừa. **3.** Cai đi bộ chậm lại (2,1 m/giây, chạy vẫn 4,7): đo lại trùm bằng `thu-trum.py`, chỉnh máu và nhịp nghỉ nếu lệch | bảng trước/sau trong `PHOI-HOP.md` |
| **Quản lý 4** (cài đặt, map, âm thanh, kiểm thử) | **1.** Bài `yen` trên đủ 129 map: `godot --headless --fixed-fps 60 --path . res://main.tscn -- yen - c01-m01 c01-m02 …` (quái không vào vùng an toàn, NPC không ra ngoài); map nào hỏng thì sửa chỗ đứng của người trong tệp map. **2.** Bài thử còn thiếu: tệp lưu hỏng hoặc lưu từ bản cũ, tắt game giữa lúc lưu, bấm phím loạn 5 phút, đổi cỡ cửa sổ, rời map lúc đang đánh hay đang nói chuyện. **3.** Âm thanh: rút kiếm, tra kiếm, đeo cung, đeo rìu; tiếng vung của 12 loài quái; bước chân `hon_lanh`, `dom_lua`. **4.** Tám ảnh menu chụp lại không có bảng chữ | mỗi bài thử in ra OK hoặc BAD |
| **Quản lý 5** (hiệu ứng) | Phim vẫn hoãn tới khi game xong. **1.** Soát hiệu ứng chiêu của Cai, quái và trùm khi đánh thật: cái nào quá sáng, quá to, che mất Cai hoặc vòng báo thì làm nhẹ đi. **2.** Chỗ đánh dấu nhiệm vụ và quầy (`legend.gd`, `errand.gd`, `trade.gd`) còn cột sáng: đổi sang sao lấp lánh nhẹ như `shaders/twinkle.gdshader`, vẫn đủ thấy từ 8 m. **3.** Kịch bản và khung hình cho đoạn ra mắt Kỵ Sĩ Quạ, chỉ trên giấy, chờ chủ dự án duyệt | có ảnh trước/sau |


# VIỆC MỚI (24/12, sau khi gộp Quản lý 3 `b6f552e` và Quản lý 4 `92fbb78`) 

**Chủ dự án đổi cây thương của Cai thành thanh kiếm.** Tên tiếng Anh **Tenthbell** (Kiếm Hồi Thứ Mười): kiếm ngắn, chuôi và vỏ gỗ tần bì cha đẽo, quả chuông nhỏ ở chuôi. Vua Không Tên đã làm nó kẹt cứng trong vỏ, **không ai rút ra được**, nên nó chỉ treo bên hông trái (`Gear.own`, vật `vp-kiem_ngu`). Cai đánh bằng vũ khí nhặt được, bắt đầu từ kiếm gỉ Camlann. Kiếm chỉ rời vỏ một lần, khi Vua Không Tên đứng dậy lần thứ hai (`Hero.awaken`), thành `vk-kiem_muoi`, mạnh nhất game. Truyện đúng nằm ở `COT-TRUYEN-MO-DAU.md` mục 2.1. Lời, cảnh, hình mới: đừng nhắc cây thương của Cai nữa; thương vẫn là một loại vũ khí thường.

**Tên vật phẩm, nhiệm vụ, chiêu, nội tại cũng đã là tiếng Anh.** Thêm món mới thì thêm dòng `mã=English Name` vào `THINGS` trong `tuyen/ten_rieng.py` (nhiệm vụ: `QUESTS_`, đúng thứ tự), chạy lại, phải ra `TEN OK`.

| Ai | Việc, theo thứ tự | Xong khi |
|---|---|---|
| Quản lý 1 | **Đã gộp `b6919e9`** (trận mở đầu ở Hắc Thành). Chủ Tọa đã sửa cho hợp thanh kiếm: Vua Không Tên chụp lấy lưỡi kiếm rồi đóng kín vỏ. **1.** Xem lại trận mở đầu trên `main` bằng mắt (`nan/chup_mo_dau.gd`): tay Cai có cầm đúng chuôi kiếm lúc bị chụp không (giây 3 tới 4), kiếm có vào đúng vỏ không; sửa động tác. **2.** Các tinh anh còn mượn thân (`ta_linh_khien`, `ta_cung_gai` trước). **3.** Kẻ Gác Cổng ở `c10-m10`: cánh cổng có chạm cột không. **4.** Hai chỗ nối phim giữ nguyên như bạn đề nghị (phim 1 trước `Prologue.start`, phim 2 thay đoạn `_end()` tới `finish()`), nhưng chỉ làm phim khi game đã xong | bài `mo`, `mo-nga`, `foes`, `blows`, `thrones-11` đạt, có ảnh |
| Quản lý 2 | Thêm trước việc cũ: xem vỏ kiếm bên hông Cai ở mọi động tác (chạy, lướt, cúi, ngồi, ngã, trèo): có đâm vào chân hay áo choàng không, chỉnh `Gear.HIP` | có ảnh từ bên trái |
| Quản lý 3 | **1.** Cân lại độ khó theo chính số đo của bạn (`thu-trum.py --that`): trùm phụ phải lâu 25 đến 40 giây, bot vừa phải thắng 3 đến 4 trong 5; trùm chương thắng 1 đến 3 trong 5, tăng dần theo chương; Vua Không Tên khó nhất. Chỉ chỉnh máu, sát thương, nhịp nghỉ; không bỏ chiêu nào. **2.** Việc tiếng Anh và lời quay lại Lullwave ở bảng dưới | bảng trước/sau trong `PHOI-HOP.md` |
| Quản lý 4 | **Trả lời:** không có việc nào của Chủ Tọa dùng `E:\AI\thu-ql4` và `%TEMP%\ql4-*.txt`; bạn tạo ra thì bạn xóa được, chỉ đúng hai chỗ đó. **Khoan xóa `E:\AI\thu-ql4`:** lúc 18:18 ngày 24/12 `thu-ql4\nhac\tuyen\nhac-ai.py` đang chạy trong đó; chờ nó xong và cất nhạc đi đã. **1.** Đặt cảnh Mari và Carys dìu Cai vào Làng Chài: chạy ngay sau khi Mari hỏi tên, trên đúng bãi cát dốc; Cai không cầm gì, kiếm trong vỏ treo bên hông (`Gear.own(cai, true)`). **2.** Vết nứt đỏ đè lên mặt nước ở c01-m07, c01-m08. **3.** `errand.gd`: phép thử c07-m07 bấm lại một lần. **4.** Hoạt ảnh chết riêng của các loài quái thường còn thiếu | `quest duo`, `quest ten`, `nv` c07-m07 đạt; ảnh cảnh dìu trong làng |
| Quản lý 5 | Như bảng dưới. Trận Vua Không Tên: đoạn sang play 2 phải có khoảnh khắc Tenthbell rời vỏ (`Hero.awaken` gọi ở `King._second`, giây 2,85) | chủ dự án duyệt mẫu |

Đã làm theo đề nghị của Quản lý 4: `herd.gd` `_apart`, `adventure.gd` `_hide`, `sound.gd`. Theo câu hỏi của Quản lý 3: Hắc Thành không còn quái thường, trận cuối chỉ có hai người.

# KIỂM MAP LẦN NỮA (chủ dự án giao 24/12) — mới nhất, đứng trước mọi bảng dưới

**Đủ 100 map chính đã ở `main`** (`maps/cNN-mNN.json`, đúng bản trên máy chủ dự án), cùng toàn bộ đồ họa đã nâng. Không ai phải chép từ SPBoss nữa.

**Quản lý 4: kiểm cả 100 map chính, 20 map ẩn, 6 thị trấn và thành, Làng Chài, Hắc Thành trên bản đồ họa mới.** Làm trước việc LOI-CHUYEN-DONG.
1. **Bằng máy, đủ mọi map:** `python3 tuyen/thu-ket.py` (kẹt, xuyên vật, đi từ cổng vào tới cổng ra), `quest map`, `quest noi` (map nối nhau), `-- nv` ở map có nhiệm vụ; `quest king` ở mười map `cNN-m10`. Map 100 giờ là Kẻ Gác Cổng, cánh rộng khoảng 7 m: xem có đâm vào cột và tượng không.
2. **Bằng mắt, mỗi map ít nhất hai hình** (góc chơi ở chỗ bắt đầu, và giữa map): vật lơ lửng hay chìm đất, vật đâm vào nhau, cầu lệch bờ, cây che kín đường, chỗ quá tối hoặc cháy sáng, đất trống trơ, bóng đổ sai, vật thiếu hình.
3. **Sửa luôn** lỗi thấy được trong tệp map; lỗi ở mã hoặc ở vật thì ghi tên tệp và dòng cho chủ của nó. Sửa xong thử lại map đó. Giữ nguyên thứ tự, tên và số map.
4. Báo trong `PHOI-HOP.md` một bảng: map, lỗi, đã sửa hay chưa. Gửi chủ dự án một tấm ghép mười hình đẹp nhất và mười lỗi trước/sau.
- Làm trước những map không nằm trong danh sách của Quản lý 3 ở dưới. Không đo FPS.

**Quản lý 3: đặt vật riêng của từng chương vào map chính** (các quản lý đã nặn xong mà chưa có chỗ đứng). Gom mọi dòng "Đề nghị cho map chính" trong `PHOI-HOP.md`: `c01_roof` ở c01-m04, c01-m10; `c01_press` c01-m08; `c01_names` c01-m02; `c02_den` c02-m09; `c02_traps` c02-m08; `c02_oath` c02-m10; `c03_lamps` c03-m06; `c03_cocoons` c03-m08; `c03_shrine` c03-m05, c03-m10; `c04_tags` c04-m01; `c04_winch` c04-m04; `c04_hand` c04-m10; `c05_bell` c05-m06; `c05_seven` c05-m04; `c05_book` c05-m09; `c06_anchor`, `c06_names`, `c06_buoy` c06-m08; `c06_buoy` c06-m04; `c07_armour` (4 đến 6) c07-m05; `c07_winch` c07-m02; `c07_crest` c07-m01; `c08_mammoth`, `c08_drum` c08-m08; `c08_knight` (2 đến 3) c08-m09; `c09_nest`, `c09_chain` c09-m08; `c09_crown` c09-m10. Không chắn đường, không đứng trong 6 m quanh chỗ trùm, không lên vách. Xong mỗi map: `thu-ket`, và một hình nhìn bằng mắt.

# ĐỢT NĂM: việc mới cho các quản lý (chủ dự án bảo giao 24/12) 

Lấy `main` mới nhất trước khi bắt đầu. Làm từ trên xuống, xong món nào đẩy món đó lên nhánh mình, ghi vào `PHOI-HOP.md`, rồi làm món kế, không chờ hỏi. Không làm phim, không đo FPS, không đụng máy SPBoss.

| Người | Việc, theo thứ tự |
|---|---|
| **Quản lý 1** | **1.** Năm thân chủ tiệm: `chu_vu_khi`, `chu_giap`, `chu_tro`, `chu_duoc`, `chu_tap_hoa` (nhận từ Quản lý 2). **2.** Tinh anh `ta_linh_khien ta_cung_gai ta_ky_si`: xem lúc chạy, đánh, ngã, cả trong gió bão, rồi sửa. **3.** Sáu map mới đã ở `main`: mở `tran-1..3` (`godot --path . -- play res://maps/tran-1.json`), soi từng góc, sửa chỗ trống, vật lơ lửng, cửa bị che |
| **Quản lý 2** | **1.** Làm nốt Carys. **2.** Năm thân còn lại: `chu_thanh`, `linh_gac`, `chu_trang_suc`, `tre_trai`, `tre_gai`. Không còn phải làm `maps/anh/cu.json` và năm thân ở dòng trên |
| **Quản lý 3** | **1.** `maps/anh/cu.json`: tiếng Anh cho mọi lời đã có trong kho (nhận từ Quản lý 2). **2.** Lời cho mười boss phụ `phu_01..10` và trùm gác cổng `trum_gac`. **3.** Thân `thanh_nien` (nam 18 đến 20 tuổi) cho Dewi, Ivo, Rhun, rồi đổi `who`. **4.** `errand.gd` đã ở `main` (thử tự động: `godot --headless --path . -- nv res://maps/tran-1.json`, thêm `NV_NHU=c01-m02` để giả làm map khác): chơi thử 62 nhiệm vụ, sửa lời, số lượng, tiền thưởng chưa hợp |
| **Quản lý 4** | **1.** Vật chương 8, 9 đứng lên vách đá: `c08_mammoth`, `c08_knight` ở `c08-an1`; `c09_nest`, `c09_crown` ở `c09-an1`. **2.** Sáu map mới đã ở `main`: mở `thanh-1..3`, soi như Quản lý 1. **3.** Các lỗi nặng còn lại trong `nan/LOI-CHUYEN-DONG.md`, trừ thân của họa sĩ. **Gác lại:** cảnh Mari và Carys dìu Cai, chờ Quản lý 2 nặn xong Carys (chủ dự án bảo) |
| **Quản lý 5** | Hai đoạn giới thiệu của mười boss chính: lúc xuất hiện, và lúc đổi từ play 1 sang play 2. Mục "Quản lý 5" ngay dưới |


## QUY TẮC TÊN: TIẾNG ANH TRƯỚC (chủ dự án nhắc lại 24/12, áp dụng cho cả năm quản lý)

- Tên map, vùng đất, NPC, trùm, trùm phụ, quái: **đặt tên tiếng Anh trước**, tên Việt chỉ để tìm trong dữ liệu.
- Sổ tên là `tuyen/ten_rieng.py`. Thêm người, map hay quái mới thì thêm một dòng `Tên cũ=English Name` vào đó rồi chạy `python3 tuyen/ten_rieng.py` (phải ra `TEN OK`). Không cần gọi gì trong code: `scripts/names.gd` tự đổi mọi nhãn, nút, biển; chỉ chữ vẽ bằng `draw_string` mới phải gọi `Names.of(...)`.
- Lời thoại: viết tiếng Anh trước (`maps/anh/*.json`), tên trong câu tiếng Anh phải giống sổ tên. Phụ đề cũng tiếng Anh (quy tắc mới ở đầu tệp).
- **Tên nhân vật chính do người chơi nhập** khi Mari hỏi (`scripts/called.gd`). Chữ hiện trên màn hình không viết "Cai"; trong lời thoại viết `{ten}`. Chữ "Cai" chỉ dành cho lời kể biết tên thật (Bram, Elen, ký ức chương 9).

## VIỆC CỦA NĂM QUẢN LÝ (24/12, sau khi Cai, Mari, Carys xong)

| Ai | Việc | Xong khi |
|---|---|---|
| Quản lý 1 | Lấy `main`. Nặn các tinh anh còn mượn thân (`ta_linh_khien`, `ta_cung_gai` trước). Xem lại kỹ năng của Kẻ Gác Cổng ở `c10-m10`: cánh cổng của nó có chạm cột không | bài `foes`, `blows`, `thrones-11` đạt, có ảnh |
| Quản lý 2 | Nặn tiếp `chu_thanh`, `linh_gac`, `chu_trang_suc`, `tre_trai`, `tre_gai`. Sửa áo choàng Cai xuyên tay trái khi gió thổi từ bên phải; gối Mari lún cát | `thu-chuyen-dong.py` 0 lỗi nặng, có ảnh |
| Quản lý 3 | Đã xong 36 vật (897e5d5, đã vào `main`). Đọc lại toàn bộ câu tiếng Anh trong `maps/anh/`: tên riêng nào khác sổ tên thì ghi danh sách. Viết lời Mari, bà Nesta cho lần quay lại Lullwave sau chương 5 và chương 9 | `thu-nhiem-vu.py` đạt |
| Quản lý 4 | Kiểm 100 map lần nữa trên `main` mới. Sửa dân làng kẹt ở `c07-m02` (15,05; 8,15) và lối nam `c03-m01` (−14,07; 1,82). Sau đó cảnh Mari và Carys dìu Cai với thân mới | `thu-ket.py` đạt cả 100 map |
| Quản lý 5 | Màn ra mắt trùm, làm mẫu Kỵ Sĩ Quạ (tên hiện: The Crow Knight) đưa chủ dự án duyệt trước, rồi mới tới các trùm khác và cảnh đổi play 1 sang play 2 | chủ dự án duyệt mẫu |

## Quản lý 5: video giới thiệu boss (chủ dự án giao 24/12)

**Mới:** có trùm thứ 11, Kẻ Gác Cổng (`trum_gac`, `Foe.make(11, …)`, ngai số 11), đứng cuối map 100. Trong `scripts/entrance.gd` mới có một dòng tạm cho số 11; cảnh vào của trùm này là: cổng cháy đứng một mình giữa đường, ổ khóa sáng lên, rồi hắn bước ra vác cổng lên vai. Đoạn đổi thân: cổng nổ tung thành đôi cánh (động tác `phase`, nổ ở giây 1,3).

Lời chủ dự án: *"khi bước vào bắt đầu đánh boss, sẽ có video giới thiệu boss. Với sự xuất hiện hoành tráng của boss"*, *"cùng với đó là video thay đổi boss từ play 1 đến play 2"*.

**Dựng thẳng trong game** bằng thân, chiêu và ánh sáng có sẵn, không xuất tệp phim, không Blender: phim dựng rời để sau khi xong game.

**Tệp của bạn, người khác không sửa:** `scripts/entrance.gd` (đoạn xuất hiện), `scripts/turning.gd` (đoạn đổi play 2, tệp mới), `nan/chup_vao.gd` (chụp và thử). Ở `foe.gd`, `king.gd`, `world.gd` chỉ sửa đúng dòng móc nối (`Foe._wake`, `Foe._second`, `King._second`, `film` trong `World._camera`).

**Đã có:** Chủ Tọa viết khung đoạn xuất hiện, chạy được cả mười boss (bài thử `VAO OK`), nhưng **chưa ai xem hình**. Bảng `HOW` cho mỗi boss một kiểu: đi ra từ sương, trồi lên từ đất, rơi từ trời, hạ xuống, hiện ra trong sét hoặc băng, tượng đá sống dậy. Có thanh đen trên dưới, bốn góc máy, tiếng gầm, tên và danh hiệu, Space bỏ qua. Được viết lại nếu thấy có cách hay hơn.

| Boss | Kiểu xuất hiện | Play 2 |
|---|---|---|
| 1 Hươu Gác Mộ | bước ra từ sương, cõng nghĩa địa | thân `trum_01_2` |
| 2 Lão Lái Đò | trồi lên từ vũng nước, hồn lơ lửng | `trum_02_2` |
| 3 Hiệp Sĩ Đá | tượng đá nứt vỏ rồi cử động | `trum_03_2` |
| 4 Mãng Xà Hồ Sâu | phá đất trồi lên | `trum_04_2` |
| 5 Viện Trưởng Đỏ | hạ xuống trong ánh đỏ | `trum_05_2` |
| 6 Nữ Vương Sương | bão tuyết tan ra thì đứng đó | `trum_06_2` |
| 7 Thợ Rèn Sấm | ba tia sét, tia cuối trúng chỗ đứng | `trum_07_2` |
| 8 Kỵ Sĩ Quạ | đàn quạ tụ lại rồi rơi xuống | `trum_08_2` |
| 9 Rồng Tro | bầu trời đỏ, rơi xuống rung đất | `trum_09_2` |
| 10 Vua Không Tên | mặt trời tối dần, hiện ra trong lửa đen | `trum_10_2`, đã có đoạn quỳ rồi đứng dậy ở `King._second` |

**Đoạn 1, xuất hiện:** 8 đến 10 giây. Chỗ trống có điềm báo, boss tới theo kiểu riêng, gầm sát mặt, toàn thân với tên lớn, rồi máy trả êm về góc chơi. Chỉ hiện lần đầu gặp; chết rồi quay lại thì đánh ngay.

**Đoạn 2, đổi play 2:** 5 đến 7 giây, khi cạn thanh máu đầu. Máy lại gần, boss khuỵu, hiệu ứng nguyên tố bùng lên, thân cũ đổi sang thân `_2` **ngay lúc chói nhất** để không thấy chỗ nhảy hình, gầm, hiện tên cùng danh hiệu mới, trả máy. Hiện mỗi trận một lần. Không boss nào được giống boss nào.

**Phải đạt**
- Trong lúc chiếu: Cai không mất máu và không điều khiển được, quái khác đứng yên, đồng đội không chen vào khung, thanh máu và mọi chữ khác ẩn đi. Hết hoặc bấm bỏ qua ở giây nào thì mọi thứ trở lại đúng.
- Máy quay không chui vào nhà, đá, cây hay vào thân boss; boss nằm trọn khung ở hình có tên. Thử trên ba map khác nhau.
- Âm thanh: tiếng gầm, tiếng nổ có sẵn trong `Sound`; lời boss qua `Foe._cry`. Bốn boss 1, 3, 4, 9 chưa có lời, chỉ gầm.
- Cốt truyện: danh hiệu không được lộ Cai là ai trước chương 9. Boss 8 chưa chết ở chương 1.
- `quest foes`, `quest king`, `quest thrones-N` vẫn đạt.

**Thứ tự làm**
1. Làm mẫu **một boss, Kỵ Sĩ Quạ**, đủ cả hai đoạn. Chụp 5 hình mỗi đoạn, quay một đoạn ngắn nếu máy cho phép (`--write-movie`), gửi chủ dự án duyệt.
2. Duyệt rồi thì làm chín boss còn lại, hai hoặc ba con một lần, đẩy lên nhánh mình và ghi vào `PHOI-HOP.md`.

Chạy: `CHUP="THƯ_MỤC CHƯƠNG,CHƯƠNG" xvfb-run -a godot --fixed-fps 12 --path . -s nan/chup_vao.gd -- vao res://maps/c03-m01.json`. Số ở đây là **chương**, không phải số boss: chương 1 đến 10 lần lượt gặp boss 8, 1, 4, 7, 5, 2, 3, 6, 9, 10. Bỏ `xvfb-run`, thêm `--headless` thì chỉ thử, mất chưa tới một phút.

**Thân mới (Quản lý 1, 2, 3).** Tính nết và tuổi từng người ở `maps/pho/tran.json`, `maps/pho/thanh.json`. Đủ xương theo `BO-XUONG-NGUOI.md`, có `idle`, `talk`, `walk`, `work`, có bản nhẹ trong `nhan-vat/xa/`, đạt `co_tay` và `soat`. Một thân dùng cho nhiều người, khác nhau bằng `pal`. Người khác giới với thân thì xóa `body` của người đó để game dùng `like`. Có tệp là game tự dùng. Trẻ con: mặc kín, dáng trẻ con bình thường.

**`cu.json` (Quản lý 3).** Khóa là đúng nguyên văn câu tiếng Việt. Nguồn: `maps/loi/*.json`, `maps/ke-an.json`, `Cast.PEOPLE`, `Cast.MAUD`, `Craft.WANTS`, `Memory`, lời đồng đội, lời trùm. Chỉ viết câu chưa có trong bốn tệp `maps/anh/` khác. Kiểm bằng `python3 tuyen/giong.py ai`. Lời của 98 map chính còn nằm trên SPBoss, Chủ Tọa sẽ đưa vào kho sau, thành phần hai.

**Lời boss (Quản lý 3).** Mỗi boss 3 câu mở trận, 2 câu lúc nổi giận, 1 câu lúc ngã, cả Việt và Anh, vào `maps/loi/boss-phu.json`: `{"phu_01": {"mo": [], "gian": [], "nga": []}}`. Con không có miệng người thì để trống. Trước chương 9 không lộ Cai là ai. Chủ Tọa nối vào game và đọc giọng.

---

# ĐỢT BỐN, việc gấp nhất: thị trấn, tòa thành, cửa hàng, nhiệm vụ phụ (chủ dự án giao 24/12)

Lời chủ dự án: *"xây dựng thêm 3 map toà thành và 3 map thị trấn, xen kẽ các map chương. Trong thị trấn và toà thành có các cửa hàng tiện ích bán đồ tuỳ vật phẩm"*, *"thêm danh sách tương tác cho các NPC mới ở các toà thành và thị trấn"*, *"thêm nhiều nhiệm vụ phụ của cốt truyện rải rác khắp tất cả các chương"*, *"chia nhau giao việc cho từng quản lý"*.

**Mục này đứng trước mọi mục khác trong tệp.** Làm nốt món đang dở trên tay, đẩy lên, rồi chuyển sang đây. Riêng Quản lý 2 sửa xong Cai trước đã. Phim để sau khi xong game, không ai làm gì cho phim.

## Sáu map mới

100 map cũ giữ nguyên số. Map mới xen giữa hai chương.

| Tệp trong `maps/` | Tên | Đứng sau map | Dẫn tới | `land` | Dáng vẻ |
|---|---|---|---|---|---|
| `tran-1` | Thị Trấn Ngã Ba Sồi | 10 | 11 | 2 | nhà khung gỗ quanh cây sồi già, chợ của dân chạy cháy, lồng đèn vàng |
| `thanh-1` | Thành Đồng Hoen | 30 | 31 | 4 | thành của thợ đúc: đá nâu đỏ, mái đồng xanh, ống khói, tượng đồng |
| `tran-2` | Thị Trấn Bến Đèn | 50 | 51 | 6 | nhà gạch sẫm và ván bên sông, cầu gỗ, trăm ngọn đèn, thuyền buôn |
| `thanh-2` | Thành Cờ Trắng | 60 | 61 | 7 | thành lính, tường đôi, sân tập, lều của dân tị nạn, cờ trắng |
| `tran-3` | Thị Trấn Chân Núi Khói | 80 | 81 | 9 | nhà đá mái dốc nửa tuyết nửa tro, suối nóng, nhà tắm, lò gốm |
| `thanh-3` | Thành Bạc Cuối Đường | 90 | 91 | 10 | đá trắng mái bạc, vườn táo, tháp chuông im tiếng, bến thuyền sang đảo |

Trong sáu map này không có quái. Mỗi map rộng chừng 38 × 26 m như map chính, đi được từ cổng vào tới cổng ra, cửa hàng xếp quanh quảng trường, đường tới từng cửa rộng ít nhất 1,6 m.

**Cửa hàng.** Thị trấn 5 tiệm, tòa thành 7 tiệm, cộng thợ rèn và người bào chế: `vu_khi` (vũ khí), `giap` (khiên, mũ, giáp, găng, ủng, áo choàng), `trang_suc` (hộ phù; chỉ có ở tòa thành), `duoc` (thuốc, thảo dược), `luong` (đồ ăn, quán trọ), `quang` (quặng, dầu, đá may mắn; chỉ có ở tòa thành), `tap_hoa` (chìa khóa, đồ lặt vặt, mua lại mọi thứ).

## Carys, dì của Mari (chủ dự án giao 24/12) → Quản lý 2, ngay sau khi xong Cai

Lời chủ dự án: *"tạo thêm một nhân vật NPC phụ nữa, đó là gì của Mari, với vóng dáng của đúng một cô gái tầm trung 30 tuổi, đầy đặn và cuốn hút. Mang tiếng người phụ nữ đẹp nhất làng"*.

- **Tệp:** `nhan-vat/carys.res` và bản nhẹ `nhan-vat/xa/carys.res`. Lời, chỗ đứng, tiếng Anh đã có; có tệp thân là cô tự hiện trong Làng Chài.
- **Người:** 30 tuổi, thợ khâu buồm, con gái bà Nesta, dì nuôi của Mari (Mari gọi "dì"). Dáng đầy đặn tự nhiên của phụ nữ trưởng thành, vai và tay khỏe vì kéo vải buồm, nhìn ra ngay là 30 chứ không phải thiếu nữ. Nét mặt hơi giống bà Nesta: gò má cao, mắt sáng tinh nghịch, nụ cười nửa miệng.
- **Đẹp ở:** khuôn mặt, ánh mắt, tóc nâu đỏ dày tết lỏng từng lọn bay theo gió, da rám nắng khỏe, thần thái tự tin. Nặn mặt và tóc kỹ như Cai.
- **Mặc kín đáo, đúng nghề:** áo vải xanh biển cổ vuông vừa phải, áo chẽn da buộc dây, váy dài hai lớp, khăn choàng len, thắt lưng treo kéo, kim và cuộn chỉ. Không hở hang, không tạo dáng gợi dục, máy quay không soi người.
- **Động tác:** `idle`, `talk`, `walk`, `work` (đứng khâu buồm). Đạt `co_tay`, `soat`, thử gió. Gửi ảnh cho Chủ Tọa trước khi làm chi tiết đồ mặc.

### Cảnh hai dì cháu dìu Cai dậy (chủ dự án giao 24/12) → Quản lý 4 làm động tác, SAU KHI Quản lý 2 xong Carys

Lời và từng hình ở `COT-TRUYEN-MO-DAU.md`, mục "Cảnh nối: Đỡ anh dậy". Hiện `nan/diu.py` và `scripts/duo.gd` cho **một mình Mari** đỡ được Cai dậy: đổi thành ba người.
- `diu_thu`: Mari kéo, trượt chân trên cát, cả hai khuỵu xuống. `diu_day`: mỗi người một bên vai, cùng đứng lên theo nhịp đếm. `diu_di`: ba người đi. `diu_ngoi`: đặt Cai ngồi xuống ghế.
- Tay phải bám đúng vai và lưng, không xuyên người, không trượt chân. Đo như bài `quest duo`: tay lệch dưới 16 cm.
- Chờ có `carys.res` rồi mới làm, không dựng tạm. Đây là cảnh chạy trong game, không phải phim.

## Ai làm gì

| Người | Việc | Tệp của mình, người khác không sửa |
|---|---|---|
| **Chủ Tọa** | bộ máy cửa hàng, bảng tương tác, bộ máy nhiệm vụ, nối map, ánh sáng, thời tiết, bản đồ M, gộp và thử | `shop.gd menu_talk.gd errand.gd trade_ui.gd bag_ui.gd world.gd land.gd map_an.py` |
| **Quản lý 1** | nhà phố, **ba thị trấn**, lời của 30 người ở đó | `scripts/pho.gd`, `tuyen/map_tran_ve.py`, `maps/pho/tran.json` |
| **Quản lý 4** | tường thành, **ba tòa thành**, lời của 36 người ở đó | `scripts/thanh.gd`, `tuyen/map_thanh_ve.py`, `maps/pho/thanh.json` |
| **Quản lý 2** | sau Cai: thân các chủ tiệm và người thành; bản tiếng Anh của mọi lời đã có | `nan/` và `nhan-vat/` của các thân dưới đây, `maps/anh/cu.json` |
| **Quản lý 3** | **62 nhiệm vụ phụ cả 10 chương** | `maps/nhiem-vu/c01.json` … `c10.json`, `COT-TRUYEN-PHU.md` |

### Quản lý 1: `scripts/pho.gd` và ba thị trấn
- Lớp `Pho`, theo đúng khuôn của `Haven`: `const KINDS := {tên: [chất liệu, chân, lệch, đèn, 0]}` và `static func make(kind, i) -> Array`. Mỗi loại ba dáng (`i` = 0, 1, 2).
- Các loại cần có: `tiem_vu_khi tiem_giap tiem_duoc tiem_luong tiem_tap_hoa tiem_trang_suc tiem_quang` (nhà hai tầng, cửa mở về +z, quầy hoặc tủ kính bày đúng thứ bán, mái hiên, **biển treo có hình của tiệm**, đèn trong cửa sổ), `nha_pho` (nhà ở), `quan_tro`, `gieng_pho`, `sap_cho`, `cot_den_pho`, `bang_tin`, `cay_soi_gia`.
- `tuyen/map_tran_ve.py`: hàm `ALL(Map, curve, blob, hall, ring)` trả về ba map, viết như `map_an_ve.py`.

### Quản lý 4: `scripts/thanh.gd` và ba tòa thành
- Lớp `Thanh`, cùng khuôn: `tuong_thanh` (dài 4 m, ghép nối được), `cong_thanh` (đi qua được, rộng 2,4 m), `thap_goc`, `thap_chuong`, `dinh_thu` (nhà của chủ thành), `dai_phun`, `tuong_dai`, `bao_cong`, `vong_gac`, `gia_vu_khi`, `co_thanh`, `cot_den_da`. Được dùng lại hàm của `castle.gd`, nhưng không sửa tệp đó.
- `tuyen/map_thanh_ve.py`: cùng khuôn với Quản lý 1. Cửa tiệm thì lấy các loại `tiem_*` của Quản lý 1.

### Quản lý 2, sau khi Cai được duyệt
- Thân mới, mỗi thân đủ xương người như `BO-XUONG-NGUOI.md`, có động tác đứng, nói, làm việc: `chu_vu_khi` (nữ, cụt một tai, tạp dề da), `chu_giap` (to lớn, đeo thước dây), `chu_duoc` (già, đeo kính), `chu_trang_suc` (nhỏ bé, nhiều nhẫn), `chu_tro` (chủ quán trọ), `chu_tap_hoa` (đội mũ rộng, gánh hàng), `linh_gac` (lính gác thành), `chu_thanh` (người cai quản thành).
- Chưa có thân mới thì game mượn `dan_0 dan_1 dan_2 lai_buon tho_ren`, nên không ai phải chờ.

### Quản lý 1 và Quản lý 4: người trong thị trấn và tòa thành
Mỗi người viết cho map mình vẽ: `maps/pho/tran.json`, `maps/pho/thanh.json`: `{"tran-1": {"MÃ": {...}}, …}`. Thị trấn 10 người, tòa thành 12 người.

```json
"vu_khi": {"name": "Hàn Nesse", "title": "Chủ tiệm vũ khí", "body": "chu_vu_khi", "like": "dan_0", "shop": "vu_khi",
  "hello": ["câu chào lần đầu", "câu chào những lần sau"],
  "ask": [["Hỏi về thị trấn", "trả lời", "trả lời tiếp"], ["Hỏi về Kỵ Sĩ Quạ", "…"], ["Hỏi về vết sẹo", "…"]],
  "idle": ["mười câu chuyện phiếm"]}
```
- `like`: thân mượn khi chưa có `body`. `shop`: một trong bảy loại, hoặc `ren`, `thuoc`; không bán gì thì bỏ. `"rest": 20`: cho nghỉ trọ, giá 20 vàng.
- `ask`: mỗi người **3 đến 5 mục hỏi**, mục đầu luôn hỏi về nơi này. Đây là danh sách tương tác hiện trên màn hình; các mục Mua bán, Rèn, Bào chế, Nghỉ trọ, Nhiệm vụ, Tạm biệt thì game tự thêm.

### Quản lý 3: nhiệm vụ phụ, `maps/nhiem-vu/cNN.json`
**Số lượng**: **mỗi chương 5 nhiệm vụ**, rải trên ít nhất 4 map khác nhau của chương; mỗi thị trấn, tòa thành thêm 2 (ghi vào tệp của chương `land`). Tất cả 62.

```json
"c01-tieng-gieng": {"name": "Tiếng gọi dưới giếng", "map": "c01-m04", "who": "dan_2", "npc": "Bà Orla", "pal": {},
  "ask": ["lời kể và lời nhờ, 2 đến 5 câu", "Cai: câu của Cai"], "goal": "Tìm ba mảnh gàu trong Nghĩa Địa Ngoài Làng", "remind": "câu nhắc khi chưa xong",
  "steps": [{"kind": "cham", "map": "c01-m06", "n": 3, "what": "mảnh gàu", "say": ["câu hiện ra khi chạm từng cái"]}],
  "thanks": ["2 đến 4 câu, hé một mẩu của cốt truyện"], "gold": 60, "xp": 40, "give": ["vp-da_may", "vp-thuoc_lon"], "after": ""}
```
- `kind` của một bước: `cham` (chạm n chỗ trên map), `ha` (hạ n con: thêm `"foe": "soi"`; bỏ `map` thì tính trên cả chương), `nhat` (n món rơi từ quái: thêm `"thing": "vp-…"`), `dua` (đưa n món đang có: `"thing"`), `gap` (gặp và nghe một người ở map khác: thêm `"who", "npc", "lines"`), `giu` (đứng giữ một chỗ, hạ hết n con kéo tới). Một nhiệm vụ 1 đến 3 bước, làm lần lượt. Đừng để quá một phần ba là `ha`.
- `who`: thân của người giao. Ở thị trấn, tòa thành thì `who` là `MÃ` trong `tran.json`, `thanh.json`. `after`: nhiệm vụ phải xong trước. Người giao đứng ở đâu thì game tự tìm chỗ trống.
- **Mỗi nhiệm vụ phải thuộc về cốt truyện chính** (`COT-TRUYEN-MO-DAU.md`, `COT-TRUYEN-AN.md`): đêm cháy làng, những cái tên bị cạo, lũ trẻ tu viện, chín hồi chuông, Kỵ Sĩ Quạ, ghế thứ mười. **Trước chương 9 không ai được nói Cai là ai, không nhắc em gái, không nhắc tên Elen là người thân.** Không trùng 10 nhiệm vụ ẩn và 10 việc nhờ `npc_01` … `npc_10` đã có.
- `COT-TRUYEN-PHU.md`: bảng 62 nhiệm vụ và chúng nối với nhau ra sao.

## Lời thoại tiếng Anh, có giọng đọc, cho từng NPC

Lời chủ dự án: *"tạo âm thanh lời thoại tiếng anh cho từng NPC một"*, *"rất nhiều âm thanh lời thoại tiếng anh phải viết ra và đọc nó"*. Trên màn hình vẫn là chữ tiếng Việt, tai nghe tiếng Anh.

**Ai viết câu tiếng Việt nào thì viết luôn câu tiếng Anh của nó**, vào `maps/anh/`: `tran.json` (Quản lý 1), `thanh.json` (Quản lý 4), `nhiem-vu.json` (Quản lý 3), `cu.json` (Quản lý 2: mọi lời đã có: `maps/loi/*.json`, `maps/ke-an.json`, `Cast.PEOPLE`, `Cast.MAUD`, `Craft.WANTS`, `Memory`, lời đồng đội, lời trùm).

```json
{"Qua cầu cẩn thận, con ạ.": "Careful on the bridge, child."}
```
- Khóa là **đúng nguyên văn** câu tiếng Việt, giữ cả tiền tố `Cai: ` và phần trong ngoặc. Câu tiếng Anh không có tiền tố.
- Viết như người Anh kể chuyện cổ: ngắn, mộc, mỗi người một cách nói. Không dịch từng chữ. Không ngoặc, không dấu sao, số viết bằng chữ.
- Người câm (Anselm, sơ Odile): giá trị để rỗng `""`, họ không có giọng.
- **Giọng từng người phải khác nhau: nam khác nữ, già khác trẻ** (lời chủ dự án). Mỗi người trong `tran.json`, `thanh.json` và mỗi người giao việc trong `nhiem-vu` ghi `"sex": "nam"` hoặc `"nu"`, và `"age": 62`. Đừng để cả thị trấn cùng tuổi: có trẻ con (8–13), thanh niên, trung niên, người già (65 trở lên). Giọng cụ thể do `tuyen/giong.py` tự cấp, không hai người nào trùng.

Chủ Tọa đọc: `tuyen/giong.py` chạy mô hình Kokoro 82M (giấy phép Apache 2.0) thành `am/loi/*.ogg` và nối vào game. Không ai khác phải dựng âm thanh.

## Cách ráp
`python3 tuyen/map_pho.py` (Chủ Tọa viết) đọc hai tệp vẽ và viết ra sáu map. Người trong map ghi `["nguoi:MÃ", x, z, hướng, "work"]`. Để ráp được ngay, **mã người theo tiệm** dùng chung cho cả ba bên: `TỆP` + loại tiệm, ví dụ `tran-1` có `nguoi:vu_khi`, `nguoi:giap`, `nguoi:duoc`, `nguoi:luong`, `nguoi:tap_hoa`, `nguoi:ren`, `nguoi:thuoc`; tòa thành thêm `nguoi:trang_suc`, `nguoi:quang`, `nguoi:chu_thanh`, `nguoi:gac`; số còn lại là `nguoi:khach_1`, `nguoi:khach_2`, `nguoi:khach_3`. Ai viết lời hay viết nhiệm vụ đều dùng đúng các mã này.

Nộp từng phần khi xong từng phần, ghi vào `PHOI-HOP.md`. Thử: `quest map`, và mở map lên xem bằng mắt.

---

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
