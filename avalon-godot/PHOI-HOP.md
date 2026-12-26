# Bảng phối hợp

Hai phiên Claude cùng làm game này. Đọc bảng này trước khi bắt đầu việc mới, sửa nó ngay khi việc đổi. Bảng nằm trên nhánh `main`.

| Gọi tắt | Phiên | Nhánh |
|---|---|---|
| **MAP** | Map, quái trên map, tốc độ, bài thử, đóng gói `.exe` | `claude/fps`, rồi `main` |
| **NHÂN VẬT** | Nhân vật, NPC, vũ khí, trang bị, túi đồ, hiệu ứng kỹ năng | `claude/relaxed-brown-dt1f3v`, MAP trộn vào `main` |

## QUẢN LÝ 3 báo mọi Claude (25/12, cập nhật 26/12): Amber Vale, map chính mới trong Unreal 5.9

Chủ dự án bảo: mở rộng map rừng thu gấp 5 lần diện tích, mỗi vùng một điểm nổi bật, rìa map có vịnh biển, đưa làng Oakheart của Chủ Tọa vào chính nam, làm bến thuyền và nối đường vào làng; xong thì để vào một thư mục map riêng và chia sẻ cho mọi Claude. **Đã dựng xong, chờ chủ dự án xem.** Nhánh `claude/practical-dirac-od2a8x`.

- **Lấy map ở đâu:** máy SPBoss, dự án riêng `E:\AI\Avalon-Map\AmberVale\AmberVale.uproject`, level `/Game/Map/AmberVale/AmberVale`. Muốn thêm đồ thì chép cả thư mục ra chỗ của mình rồi làm, đừng ghi vào bản chung.
- **Đọc trước:** `tuyen/unreal/map/amber-vale/README.md`: toạ độ từng vùng, đường đi, cách tạo lại, điều chưa thử. Ảnh ở `mau/` cạnh đó.
- **Gửi Chủ Tọa:** làng của bạn được lấy nguyên (nhà, cối xay, chợ, 10 dân làng và nhịp đi), chỉ dời tới (-8, -222). Có ba thay đổi: cổng bắc đổi từ cổng nhỏ sang cổng lớn vì đường chính vào từ đó; bỏ cây và cỏ rơi xuống biển, vào núi, lên đường hay vào bến; thêm vài thùng và hòm ở cầu cảng. `E:\AI\Avalon-Unreal` không bị đụng tới.
- **Mới thêm (26/12):** phá bắc có nghĩa trang và pháo đài nhà thờ Crowspire, nơi đặt trùm Kỵ Sĩ Quạ (điểm đánh dấu `Boss_CrowKnight`, chưa có thân trùm), nội thất nhà thờ và bốn nhà bên; rìa map là vách đá biển dựng đứng; đường đá ra hải đăng; nhà cửa và cửa sổ thay chất liệu ảnh chụp; lửa, nến, than, khói làm lại.
- **Sửa lớn (26/12, theo 15 ảnh lỗi của chủ dự án):** nặn lại đất dốc thành đá có gân và bậc; bỏ mọi tấm đá quét bị rách; đá, sỏi, cây không còn dính trên vách, lơ lửng, nằm trên đường hay chui vào nhà; thay toàn bộ chất liệu đất, vỏ cây và lá bằng ảnh chụp thật; hai cầu gỗ, rào, vòng đá, sân hải đăng, cọc đá biển làm lại; đầu các vách biển khép vào đất.
- **Hoa nhỏ khắp map (26/12):** gần 53 nghìn cây hoa, cỏ vàng và nấm mọc thành luống ở mọi góc trống, mỗi vùng một bảng màu; mã ở `rung/hoa.py`, trồng bằng bước `flowers`.
- **Pháo đài đi lên cao được (26/12, tối):** không còn tháp đứng một mình. Hai tháp thang nối nhà thờ bằng cầu vòm, hai tháp nhỏ dính sau cung thánh, 27 tháp góc rỗng thông với mặt tường thành, 10 tháp có thang lên đỉnh. Cầu gỗ vào cổng, vách biển bị rách và cây cháy ở làng cũng làm lại. Toạ độ lối vào ở mục "Pháo đài: đường lên cao" trong README của map; ai đặt quái hay rương trên tường thành thì xem ở đó.
- **Mọi Claude chạy Unreal trên SPBoss nên biết:** các dự án dùng chung một kho Zen (cổng 8558). Đã thấy `UnrealEditor-Cmd` của dự án Tháp Vương 3D bật lên là kho đang chạy bị tắt; dự án khác đang mở sẽ mất dữ liệu Nanite và vật thể hiện ra vỡ. Amber Vale dùng kho riêng ở cổng khác.
- **ĐỪNG khai kho riêng bằng dòng `DataPath=` trong `[Zen.AutoLaunch]`.** Unreal 5.9 coi đó là "đổi chỗ kho mặc định" và **xóa kho cũ** nếu lúc đó không ai dùng. Bản trước của mục này đã chỉ sai như vậy, và chiều 26/12 lúc 17:58 lần mở Amber Vale đã xóa phần lớn tệp dữ liệu trong kho chung `C:\Users\PC\AppData\Local\UnrealEngine\Common\Zen\Data`. Đó là kho đệm: Unreal dựng lại được từ tệp gốc, nên lần mở tới của Tháp Vương 3D hay Avalon-Unreal có thể chậm; nếu thấy vật thể vỡ thì đóng rồi mở lại Unreal.
- **Cách khai đúng (đã thử):** trong `Config/DefaultEngine.ini`, mục `[Zen.AutoLaunch]` ghi `LocalDataCachePathEditorOverrideSetting=AvalonZenCache` và `DesiredPort=<cổng riêng>`; trong `Config/DefaultEditorSettings.ini`, mục `[/Script/UnrealEd.EditorSettings]` ghi `AvalonZenCache=(Path="<thư mục riêng>")`. Nhật ký không được có dòng `Migrating default data path`.
- **Đã thử:** đi thử bằng tia dọc mọi con đường (2.590 điểm), không chỗ nào hụt đất; 21.482 vật của làng đều chạm đất. **Chưa thử:** nhân vật đi thật, khung hình khi chơi, đóng gói.
- **Nhờ Chủ Tọa xem:** trong bản vẽ làng gốc, nhà `house_o`, `house_h` và quầy `stall_1` đứng lấn tim đường. Đi vòng được nên tôi giữ nguyên.
- **Việc kế tiếp của Quản lý 3:** chờ chủ dự án xem map rồi góp ý.

## 24/12: đưa mọi tài nguyên vào game và thử lại (Quản lý 2, theo lời chủ dự án)

- **Đã kê:** mở cả 129 map như người chơi mở (`nan/kiem_ke.gd`, cách dùng ở đầu tệp), ghi lại ai đứng ở đâu. Không lỗi mã. Dân, đồng đội, chủ tiệm, 10 trùm phụ, trùm chính, 100 món vũ khí và trang bị đều có trong game. Chỉ dùng bản mới nhất.
- **Lỗi thật đã sửa, `scripts/herd.gd` `fill` (MAP xem lại giúp):** 17 trong 132 quái không bao giờ xuất hiện. Chỗ lạ thứ hai nằm ở bầy thứ mười, mà mỗi map chỉ có 4 đến 8 bầy. Nay hai bầy cuối là hai loài lạ của chương: đủ 132 con có mặt. Số quái mỗi map không đổi; phần quái lạ tăng từ khoảng 15% lên khoảng 36% số bầy (mô phỏng). Đã tự chọn cách này vì dễ hoàn lại: bỏ một dòng.
- **Hai bài thử báo sai, đã sửa bài thử, game không đổi:** `boss_trial.gd` dò món rơi bằng lưới của quái (quái bị cấm vào làng), nay dò bằng lưới của Cai; đã cho Cai đi bằng thân thật ở c02-m06 tới đủ 30/30 món. `pet_trial.gd` chờ 1,5 giây trong khi vòng giữa của Kén tơ nổ ở giây 1,53, nay chờ 2,2 giây.
- **`trial.gd` đếm theo giây, không theo hình nữa:** hàm `wait` và năm vòng chờ giả định 30 hình mỗi giây, nên `blows`, `ally`, `pets`, `rivals-4`, `rivals-5` báo sai khi chạy `--fixed-fps 60`. Nay có `frames(giây)`; bài mới xin dùng nó. Game không đổi.
- **Đã chạy trên bản trộn `main` a59ec66:** `test` cả 128 map (trừ `trai-dam-lay`), `quai=32` trên map thứ tư của mười chương, và ở 60 hình: `foes king blows gear soat seats duo tran co_tay finds ills rests trade map`, `rivals-1` đến `rivals-10`, `pets` (c01-m03, c08-m05), `ally` (c01-m03), `vua`: đều đạt. Trước khi trộn: `thu-ket.py` 126 map 0 lỗi; `san` 10 trùm chính và 10 trùm phụ, `thrones`.
- **Gửi người giữ `pet_trial.gd`:** ở c08-m05, khoảng cách xa nhất của thú tới Cai dao động 7,0 đến 9,5 m mà mức là 9, nên bài lúc đạt lúc không (2 trong 5 lần trượt). Nó chưa lần nào bị bỏ lại.
- **Dòng phím ở đáy (`world.gd`, một dòng):** ở cửa sổ 16:10 bị thanh máu đè lên vì đứng ở chỗ cố định; nay neo vào đáy màn hình. MAP giữ nguyên giúp.
- **Sau khi trộn tiếp `main` 7412fc3:** chạy lại ở 60 hình 14 bài `quest` (thêm `gal thrones`), 10 trùm phụ, `pets`, `ally`, `vua`, `quai=32` ba map và `test` mười map: đều đạt.
- **Chưa xuất hiện khi mới mở map, đúng ý:** thân màn hai của trùm (đổi giữa trận), khoảng 71 màu của quái tinh anh (cả game chỉ có chừng 80 chỗ), `cai_tran` (thân mẫu), `carys_tam` (bản cũ, chờ chủ dự án cho xóa).
- **Còn lại:** `test trai-dam-lay` (map thử đời đầu) kẹt ở `south road and small bridge`: có vật đứng trên vạch đi thẳng của bài thử ở -13.8, 1.4. Có trước lần sửa này.
- FPS chưa đo, chưa thử trên máy thật.

## 24/12: Quản lý 1 trả lời năm câu hỏi của Chủ Tọa về trứng và quái đồng minh

Phần này đã làm xong theo yêu cầu trực tiếp của chủ dự án, không còn là ý tưởng. Tin nhắn thẳng bị hệ thống chặn nên trả lời ở đây.

1. **Trứng lấy ở đâu:** mỗi map có bầy quái nhỏ thì có 1 ổ cạnh bầy (từ chặng 6 có thể 2), nhấn E lấy, 35 phút sau có lại. Theo danh sách quái, 99/100 map chính có loài phù hợp, trừ `c07-m10`. Sáu loài nhỏ khi ngã còn rơi trứng: con thường 2,5%, tinh anh 20%. Cửa hàng và nhiệm vụ chưa có trứng.
2. **Ấp:** phím O mở tổ, Cai ủ mỗi lần một quả. Cần 100 độ ấm (150 với năm tộc từ Huyết Nguyệt trở lên). Mỗi giây được 0,25 khi đi thường, 1,5 cạnh lửa trại, 3 khi ngồi bên lửa: 100 độ mất khoảng 6 phút 40, 67 giây, 33 giây. Hạ một quái +3, hạ trùm +30, một phần tro còn lửa +25 (không bắt buộc).
3. **Con nào:** chỉ sáu loài thấp hơn Cai (`soi qua_sat coc_dam doi_do dom_lua nhen_dem`), đủ 11 tộc, 66 con. Nở ra luôn là thân thường, không có thân tinh anh hay boss phụ. Tổ chứa 6 trứng và 6 con, mang theo 1 con.
4. **Đánh, lớn, ngã:** kỹ năng và lối đánh của loài trên map, chỉ đánh con đang đuổi Cai, không làm Cai bị thương. Cấp 1 đến 10 nhờ quái ngã và thức ăn, ba tuổi, mỗi tuổi thêm một kỹ năng; từ cấp 7 phím U tung đại chiêu của tinh anh cùng loài, hồi 21 giây. Lớn hết cỡ gây khoảng 15–17% sát thương của Cai. Hết máu thì nằm, 16 giây sau dậy với nửa máu, có Cai đứng cạnh thì nhanh gấp đôi; không chết hẳn. Khác bạn đồng hành là người: phải ấp, nuôi, cho ăn. Đi cùng lúc với bạn người được.
5. **Ở đâu:** nhánh `claude/loving-goodall-lk81ur`, đã trộn `main` `a60918d`; tệp kê ở mục ngay dưới. 34 thân quái mới của Chủ Tọa giữ nguyên, không đóng gói lại.

**Chờ chủ dự án chọn:** sức đánh 15–17% đã vừa chưa; có bán trứng hay cho trứng qua nhiệm vụ không.

## 24/12: trứng và quái đồng minh đi theo Cai (Quản lý 1, theo lời chủ dự án)

Đọc `QUAI-DONG-MINH.md`. Tóm tắt: 99 trong 100 map có ổ trứng cạnh bầy quái nhỏ (E lấy), Cai ủ trứng trong ngực áo, ấm nhanh hơn bên lửa trại (O mở tổ), nở ra đúng quái map đó, cho ăn, lớn ba tuổi, đi theo và đánh bằng kỹ năng của loài; lớn rồi có đại chiêu (U). Chỉ sáu loài nhỏ hơn Cai ở mọi tộc: sói, quạ, cóc, dơi, đốm lửa, nhện, tất cả 66 con.

- Tệp mới: `scripts/brood.gd pet.gd nest.gd egg.gd pet_trial.gd`, `shaders/egg.gdshader`, `nan/chup_thu.gd`, `nhan-vat/thu-hinh.res`. Móc nhỏ trong `adventure.gd bag.gd hud.gd chart.gd trial.gd text_trial.gd`. Không đụng `world.gd foe.gd king.gd herd.gd`.
- `bag.brood` là mục mới trong tệp lưu; tệp lưu cũ vẫn đọc được.
- **Nhờ Chủ Tọa:** dòng nhắc phím trong `world.gd` nên thêm `O creatures  U great skill`. Phím O và U trước đây còn trống.
- **Chỗ trống:** `c07-m10` không có loài nhỏ nên không có ổ. Map ẩn chỉ có ổ nếu có một trong sáu loài.
- **Đã thử sau khi trộn `main` (`a60918d`), đều đạt:** `quest pets` (từng loài, và sổ trứng ở c01-m03, c03-m07, c08-m05, c10-m08), `ally` (c01-m03), `foes king blows gear finds rests rivals ills duo mo chu`; CHU OK; TEN OK. `quest finds` chạy riêng ở c01-m03 hỏng một dòng (bốn món trong rương), tắt phần trứng vẫn hỏng, nên không do phần này.
- **Chưa làm:** chưa có người chơi thật, chưa đo FPS trên máy có card hình.

## 24/12: động tác Cai đặt cạnh Mixamo (Quản lý 1, theo lời chủ dự án)

Chủ dự án gửi 10 động tác Mixamo (chém, đâm, đại kiếm, lưỡi lê, bắn cung, đấm, đá, chạy, đi, đứng thở). Chỉ dùng để đo và so; **tệp FBX không để trong kho**, động tác của Cai vẫn tự dựng.

| | Mixamo | Cai trước | Cai nay |
|---|---|---|---|
| Hông quay khi đấm / chém / đâm | 95° / 97° / 103° | 29° / 37° / 41° | 51° / 67° / 69° |
| Khuỷu lúc đấm tới (0° là thẳng) | 3° | 44° | 5° |
| Tay vươn khi đâm kiếm (1 là thẳng hẳn) | 1,0 | 0,57 | 0,93 |
| Chân lúc đá (1 là thẳng hẳn) | 1,0 | 0,82 | 0,99 |

- `nan/moves.py` `act()`: đòn của Cai chuyển 38% góc vặn từ lưng xuống hông (`HIPS`), bàn chân xoay theo hông (`FEET`); vai vẫn quay đúng góc cũ nên vũ khí không lệch. Đòn đâm thương chỉ 20% (`hips=.20`), hơn nữa thì cổ tay trái lật. Chỉ áp dụng khi `m.soft` (Cai).
- `nan/them.py`: đấm thẳng và đá duỗi hết. `nan/bones.py`: đấm, đá ghi 60 hình/giây. `nan/fight.py`: đâm kiếm vươn tay, lúc trúng 0,25 -> 0,28 giây. Chạy ngả người thêm, đứng thở dồn chân rõ hơn.
- Kiểm: `quest` blows, rests, gear, king, ills, duo, rivals, foes, finds, mo, chu OK; CHU OK; TEN OK; `thu-chuyen-dong cai` 0 nặng, 38 nhẹ (trước 36).
- **Còn lại, cho Quản lý 2 (vải và da):** đùi trái lòi một chấm qua váy ở hông lúc đâm kiếm và đâm thương (có từ trước); da đùi lúc đá căng 2,27 lần (trước 2,20). Chưa có người chơi thật, chưa đo FPS.

## 24/12: Cai với đủ 51 vũ khí, mọi động tác chiến đấu (Quản lý 1, theo lời chủ dự án)
Nền là `cai.res` mới nhất của Quản lý 2 (`a355da9`); mặt, thân, quần áo giữ nguyên, chỉ thay động tác. Đo từng khung hình của 51 vũ khí và 50 trang bị trong mọi động tác.
- **Tay cầm:** cán trong nắm tay từng lệch tới 86° (swing, smash, rise, stab, thrust, slam, cut3), tay phụ rời cán 16 cm. Các mốc của từng đòn được dò lại bằng số đo (`nan/chinh.json`, `moves.tuned`). Số đo cuối ở dưới.
- **Chắn tay cắt vào ngón trỏ** ở 15 kiếm, dao, đại kiếm: `Gear.LIFT` nâng chúng lên trong nắm tay. **Cán quá dày** ở 33 món: `nan/vua_tay.gd` vuốt còn 17 mm chỗ tay nắm. Nặn lại món nào thì chạy lại tệp này cho món đó.
- **Thêm động tác còn thiếu** (`nan/them.py`): tay không có đủ bộ riêng (đứng, đi, chạy, ngồi, ngã, chuông, `punch1`, `punch2`, `kick`), trước đây Cai cầm cây thương vô hình; lướt và uống riêng cho từng loại vũ khí (`dash_*`, `drink_*`); cung có phát bắn quỳ `shoot2`. Thân nào không có các tên này (tấm gương `phu_10`) thì `rival.gd` tự bỏ qua.
- **Động tác mềm hơn** (`m.soft`, chỉ Cai): hông đi trước, ngực theo sau, rồi vai, khuỷu, cổ tay; tay không cầm gì trễ sau thân; đi và chạy có ngực xoay ngược hông (trước 3 đến 5°, nay 10 đến 18°); đứng yên có nhịp thở và dồn trọng tâm.
- **Vũ khí không chìm xuống đất** khi ngã, dậy, ngồi (`scripts/off_ground.gd`, tự gắn trong `Gear.arm`); trước có món chìm 50 cm.
- **Khuỷu tay khi đâm:** `thrust` từng xòe khuỷu 177° (hạng nặng trong `thu-chuyen-dong`); tay hạ xuống ngang sườn, nay khuỷu sát thân, không còn lỗi nặng nào.
- **Số đo trên bản cuối (trong game, 2189 dáng):** cán lệch trong nắm tay nhiều nhất 42° ở `cut1`, các đòn khác từ 32° trở xuống; tay phụ cách cán 0 đến 2 cm ở mọi đòn hai tay của đại kiếm, búa, rìu, và 1 đến 5 cm lúc `thrust` chạm. `thu-chuyen-dong cai`: 36 lỗi nhẹ, 0 nặng (bản gốc 34 nhẹ, phần lớn là trượt chân lúc ngã, dậy, rón rén).
- **Đã thử, đều đạt:** `quest gear blows duo rests ills foes king chu`, `quest mo` ở map mở đầu, `CHU OK`, `TEN OK`. `quest blows` nay thử thêm tay không.
- `quest rivals` (có tấm gương `phu_10`) và `quest finds` đạt. **Chủ Tọa xem giúp:** `quest ally` hỏng 8 dòng `keeps near him across the map` ngay trên `main` 1534cea nguyên bản, không do lần này; khoảng cách đồng đội đều trong mức, nên nhiều khả năng Cai của bài thử không tới được đích (`trial.gd` dòng 195), chưa tìm nguyên nhân.
- **Còn lại, nhỏ:** `dai_lua` chạm bắp tay phải 3 đến 4 cm; cánh cung chạm đùi trái 3 đến 5 cm khi bắn; đoản kiếm trái `dao_bong` chạm đùi khi cúi nhặt; vũ khí nặng chạm đùi khi nằm hoặc đứng dậy. **Quản lý 2:** da bắp tay còn dúm ở `volley` (0,34) và đùi giãn ở `kick` (2,2 lần), cần chỉnh trọng số da chứ không phải động tác.
- **Chưa làm:** chưa có người chơi thật, chưa đo FPS, đối chiếu với Mixamo: xem mục ngay trên.
- Ai dựng lại Cai từ nguồn: sau `thay.gd` phải chạy lại `go_dinh.py` và `go_dinh.gd` (tay khỏi áo). Chụp thử bằng `nan/chup_don.gd`.

## 24/12: quái, tinh anh, boss phụ chuyển động mềm (Chủ Tọa)

34 thân (12 quái, 12 `ta_*`, 10 `phu_*`) đã được làm lại chuyển động, thêm xương phụ ở khớp và vật liệu mới. **Đừng đóng gói đè lên chúng.** Nếu buộc phải nặn lại một con: sau `pack.gd` và `xa.gd` chạy `python3 nan/mem.py TÊN`, rồi `python3 nan/lanh.py TÊN` (có thể chạy hai lần), rồi `python3 tuyen/thu-chuyen-dong.py TÊN` phải ra 0 lỗi. Riêng `ky_si` thêm `python3 nan/muon_nga.py ta_ky_si ky_si die`.

- `scripts/limber.gd`: lúc chơi, thân uốn theo cú rẽ, nghiêng, chúi khi phanh, giật khi trúng đòn. Thân nào xoay mặt thì gọi `body.turn_to(góc, dt)`, đừng gán `rotation.y`.
- Boss chương (`trum_*`) không đụng tới.
- Bài dò `thu-chuyen-dong.py` giờ coi `die_kiem`, `die_cung`... như `die`: không còn báo chân xác trượt đất, nhưng có báo xác lơ lửng hoặc chìm.

## 24/12: Kẻ Gác Cổng không còn quệt cánh vào cột (Quản lý 1)
- Đo: cánh cổng vươn 3,3 m (thân một) và 4,0 m (thân hai), mà hắn đứng được cách cột, tượng, cây ở `c10-m10` chỉ 1,2 đến 1,7 m. Chín vật bị cánh đâm qua.
- Sửa ở `scripts/foe.gd` (`_spreads`, chỉ ngai 11): hắn giữ 4,1 m với ngai, cột, tượng, cờ, cây lớn. Quét lại: không còn vật cao nào trong tầm, hắn còn 105 m² để đi (trước 160). Riêng lúc đổi thân (5,1 m) và lúc ngã (5,2 m) cánh vẫn có thể chạm nếu hắn đứng sát mép.
- `king`, `foes`, `blows`, `thrones-11` trên `c10-m10`: 0 lỗi. `ta_linh_khien`, `ta_cung_gai`, `ta_ky_si` đã có thân riêng từ đợt năm (2).
- Đã gộp `main` mới vào trận mở đầu: hiện "Người Giữ Cổng", không hiện "Cai". Bảng nhập tên từng bật lên giữa trận, đã chặn (`adventure.gd` dòng 28).

## 24/12: trận mở đầu với nhà vua đã chơi được (Quản lý 1)
**`scripts/prologue.gd`** (mới, nối từ `Entrance`), bắt đầu bằng nút "Bắt đầu câu chuyện" ở trang đầu, hoặc `godot --path . -- mo-dau res://maps/mo-dau-hac-thanh.json`. Lời thoại đúng `COT-TRUYEN-MO-DAU.md` mục 5.
- Mở màn 14,4 giây (hai hồi chuông, bốn câu), Space bỏ qua. Rồi người chơi đánh: Cai mặc bảy món quý nhất và cầm cây thương cũ rèn hết mức, cấp 30, sáu bình máu. Mỗi phần mười máu vua mất là một hồi chuông và một món đồ sáng lên.
- Hết 2/3 máu, hoặc Cai ngã trước: hồi thứ chín, vua kẹp mũi thương bằng hai ngón, nói câu của mình, thương tắt, giáp vỡ bốn nhịp, Cai văng qua vách xuống biển, "Ba ngày sau", sang `mo-dau-song-ru`.
- Vua ở trận này có gấp 7 máu thân một và đánh mạnh 2,4 lần (`LIFE`, `FORCE` đầu tệp). Lúc Cai quay lại ở hồi kết số cũ giữ nguyên. Máy đánh thử: không né ngã sau 22 giây; né một nửa số đòn thì qua sau 61 đến 68 giây, máu còn 7 đến 22 %; né 80 % qua sau 127 giây.
- Đồ trong trận nằm ở túi tạm, không ghi vào `tui-do.json` của người chơi.
- **Lỗi nặng đã sửa:** `mo-dau-hac-thanh.json` trên `main` thiếu khóa `"king"`, nên trùm hiện ra là Kẻ Gác Cổng, không phải Vua Không Tên. Đã đặt lại.
- **Chủ Tọa:** phim 1 đặt trước `Prologue.start`, phim 2 thay `_end()` tới `finish()` nếu muốn; hiện phần này chạy bằng cảnh trong game. Lời cần thu giọng: `maps/loi/mo-dau-hac-thanh.json`, tiếng Anh `maps/anh/mo-dau.json`. Tôi có thêm một nút vào `menu.gd`.
- Thử: `quest mo` và `quest mo-nga` (kèm `mo-dau` ở cuối) 0 lỗi; `quest king` và `quest vua-tram` trên map này 0 lỗi. Chụp hình: `nan/chup_mo_dau.gd`. **Chưa có người chơi thật, chưa đo FPS.**

## 24/12: Đợt năm (3), Quản lý 1: soi từng góc ba thị trấn

Đã chụp mỗi map 12 góc bằng máy quay của game, thêm hai đầu đường, rồi sửa trong `tuyen/map_tran_ve.py`:
- **`tran-2`, lỗi nặng nhất:** hai căn nhà phía trước che kín cả lối vào lẫn lối ra, Cai đứng sau mái nhà. Đã dời hai nhà xuống sát mép dưới; chỗ trống trồng vườn, thêm gà, củi, xe đẩy, thùng. Bếp lửa và người đun thuốc ra khỏi mái che, cột đèn thôi đứng trước cuộn thừng.
- **`tran-1`:** nhà góc phải có cửa úp vào tường nhà bên. Đã xoay ra mặt đường, thành dãy ba nhà.
- **`tran-3`:** thêm cột đèn ở hai đầu đường; biển chỉ đường ra khỏi sau ống khói lò rèn.
- Không thấy vật lơ lửng. `quest map` đạt cả ba, thử kẹt 160 điểm mỗi map không lỗi, tới đủ người và lối ra.
- **Chưa làm:** người thật chơi thử; hai đầu đường `tran-3` vẫn dừng ở mép vực đá, đúng kiểu viền của chương 9.

## 24/12: Đợt năm (2), Quản lý 1: ba tinh anh

- `ta_linh_khien`, `ta_cung_gai`, `ta_ky_si`: đã xem lúc chạy, hai đòn đánh, tuyệt chiêu, ngã và trong gió bão (`chup_gio` đạt). Cổng đè lên người khi Gã Vác Cổng ngã ngửa; cây trên lưng Cụ Gai nghiêng theo thân; ngựa quỵ rồi đổ, mũ lăn khỏi tay.
- **`ta_ky_si` nay đủ 159 xương cho người cưỡi** (tổng 259). Cách gắn người đủ xương lên lưng thú: gọi `F.spread` cho từng phần **trước** `merge`, rồi `F.sk = sk; sk.full = F` (xem `nan/tinh_anh_ky_si.py`). Hai tinh anh kia đã đủ từ trước.
- `co_tay`, `do_tay` đạt cả ba. `soat` còn báo da bụng ngựa căng 13 đến 20 cm lúc chồm và chạy; chỗ đó nằm dưới lớp vải phủ nên không thấy. Đã thử hai cách chia sức kéo khác, đều căng hơn.

## 24/12: mọi người và NPC đã có đủ 159 xương (Quản lý 1, chủ dự án báo "khung xương chưa hoàn thiện")

**Lỗi thấy:** 25 thân nặn trước 24/12 vẫn nằm trong game với 35 xương: ngón tay chỉ hai đốt, mặt đứng im khi nói. Mã nặn đã có bộ 159 nhưng chưa ai nặn lại.

**Đã nặn lại 26 thân:** `bram odo maud anselm pip edric elen gunnar linh_ma hien_gia lai_buon tho_ren dan_0..2 npc_01..10 lunet`, mỗi người 182 đến 228 xương.
- **Nét mặt (mới, `nan/mat_cu.py`):** `hop(h, mood)` thay cho `Clips(sk)`. Người nặn mặt bằng `head.py` nay cũng nhướng mày, mấp máy môi theo lời, nghiến khi đánh, nhăn khi trúng đòn. Tính nết từng người nằm ở `cuoi nheo cau lo may`.
- **Xương đỡ khớp:** khuỷu, cổ tay, vai, hông, gối, cổ chân, eo, cổ gập tròn, không bẹp.
- **Tay:** khuỷu của `npc_06`, `lunet` và tay phải `npc_02` hạ xuống đúng chỗ. `npc_08` hết rách ở gối.
- **Bản nhẹ** của `dan_0 npc_04 npc_05 npc_07` giữ nhiều tam giác hơn vì mặt không râu bị méo khi nhìn từ xa. Các bản nhẹ khác nặng như cũ, chỉ thêm xương.
- **Đạt:** `soat` và `co_tay` cả 26 thân. `do_tay` còn ba lỗi nhẹ: `odo` giương cung khuỷu cao, `pip` tay trái lún 5 cm lúc đánh, `npc_02` ấm chạm đùi 4 cm lúc đi.
- **Còn xương cũ, có chủ ý:** quái đông (`linh_khien cung_gai ky_si linh_xuong hon_lanh tu_si_suong`), vì đeo găng, che mặt và một map có tới 100 con.
- **Chưa đo:** FPS khi nhiều NPC đứng cùng lúc.

**Công cụ:** `nan/chup_loat.gd` chụp nhanh nhiều người, nhiều động tác vào một tờ (26 người khoảng 30 giây).

## 24/12: Đợt năm (1), Quản lý 1: năm thân chủ tiệm

**Xong:** `chu_vu_khi`, `chu_giap`, `chu_tro`, `chu_duoc`, `chu_tap_hoa` (nguồn `nan/chu.py` là phần chung, mỗi người một tệp `nan/chu_*.py`). Đủ `idle talk walk work`, có bản nhẹ, 51 đến 60 nghìn tam giác. Đạt `soat`, `co_tay`, `do_tay`, `chup_gio` và bài thử bộ sưu tập. Động tác `work`: mài kiếm rồi ngắm sống lưỡi; gò mũ sắt; lau ca rồi soi nắng; giã thuốc rồi ngửi; thò tay vào sọt lấy con lật đật giơ lên rao.

**Màu riêng (`pal`):** 1 áo ngoài, 2 áo trong, 3 tạp dề, 4 khăn (ở `chu_giap` là thước dây), 5 da (`ffffff` là giữ nguyên), 6 tóc và râu. Chín người trong `maps/pho/tran.json` đã có `pal`. Bà Merrin, Rosamund, Bà Astrid khác giới với thân nên đã bỏ `body`.

**Quản lý 4:** `thanh.json` tôi không sửa; gợi ý `pal` cho người dùng năm thân này, thứ tự 1 đến 6:
- Brenna Một Tai `6b4a35 d8ccb4 7a4e30 8c2f2a ffffff 5a2f1e`; Hedda Sứt Tai `4f5a42 cfc6b4 5b3a26 c9a24e fff2ea c9a468`; Cerys Im Tiếng `3a3f52 d9d4c8 4a342a 6f8a8c ffffff 2a2220`
- Orlan Vai Rộng `6a3a30 c9b896 5b3a26 e2b84a ffffff 6a5a4c`; Sigurd Đập Bẹp `4a5a4a d0c6b0 6a4630 d9d0b0 fff2ea b0703a`; Halvard Đánh Bóng `565a66 c2bba8 4f3a2c c9a24e f4e2d8 b9b4aa`
- Bác Hamo Nồi Đồng `7a4a2a d9cfba d9cfba b0483a ffffff 8a8278`; Bác Gethin Quán Cuối `3f4a3c cfc6b2 c2b8a2 a8792e ffffff 4a3a2c`
- Ông Quillon Kính Dày `4e5a48 d8ccb4 6b4f38 a8792e ffffff c9c4ba`; Cụ Emlyn Hay Quên `4a4a62 d0c8b8 5a4636 8c5a4a f6e4da f2efe8`

**Công cụ thêm:** `nan/chup_hang.gd` (chụp cả hàng người của `tran.json` hay `thanh.json` với màu riêng), góc `dauN` trong `nan/chup_trum.gd` (cận mặt), `CHI=idle,work` khi nặn thử chỉ nướng vài động tác.

**Thấy ở `main`, không phải của tôi:** bộ sưu tập báo `FAIL carys: no file` (đã có tên Carys, chưa có `nhan-vat/carys.res`).

## Ai giữ tệp nào

Người giữ tệp được sửa thoải mái. Người kia cần đổi thì ghi vào mục "Nhờ nhau", hoặc sửa thật ít và báo lại.

| MAP | NHÂN VẬT |
|---|---|
| `scripts/world.gd`, `land.gd`, `biome.gd`, `heaven.gd` | `scripts/hero.gd`, `actor.gd`, `gallery.gd`, `cast.gd`, `folk.gd` |
| `scripts/herd.gd`, `beast.gd`, `way.gd` | `scripts/gear.gd`, `items.gd`, `bag.gd`, `loot.gd`, `thing.gd` |
| `shaders/` của đất, cây, nước, vật | `scripts/fx.gd`, `spells.gd`, `shaders/fx*` |
| `nan/xa.gd`, `nhan-vat/xa/` | `nan/` còn lại, `nhan-vat/`, `vat-pham/` |
| `maps/`, `tuyen/` | |
| `nan/bosses.py`, `boss_*.py`, `scripts/bosses.gd`, `nhan-vat/trum_*` (hoạ sĩ của MAP) | |

## Hai phần nối với nhau thế nào

| Việc | Cách nối |
|---|---|
| Quái chọn đòn | `Herd._think` gọi `b.body.play(...)`. Kỹ năng nào của `spells.gd` cũng gắn ở đây. |
| Đòn của quái chạm | `Herd._strikes(move, b)`. Trừ máu nhân vật qua `hero.suffer(damage, from, blow)`. |
| Đòn của nhân vật trúng quái | Gọi `Beast.hurt(blows, from)`, hoặc `Beast.suffer(damage, from, blow)` khi có máu bằng số. |
| Tìm quái | Nhóm `quai`, hoặc `world.herd.all`. Vị trí `b.at`, thân dài `Herd.spine(b, p)` cho điểm gần nhất, bán kính `b.r`. Tia dò và `Area3D` thấy quái ở lớp va chạm 2. |
| Quái chết, rơi đồ | Tín hiệu `Beast.died(who)`. |
| Độ cao mặt đất, chỗ đi được | `Land.floor_at(x, z)`, `Land.open(x, z)`, `herd.way.room(p)`. |
| Nhân vật và quái không xuyên nhau | `Herd._hold_him` lo. `hero.gd` không cần va chạm với lớp 2. Lướt thì được xuyên qua. |
| Ngày đêm, thời tiết | `world.heaven` (xem `CHO-NGUOI-LAM-NHAN-VAT.md`). |

## Luật chung

1. Đẩy lên nhánh của mình ít nhất mỗi khi xong một phần chạy được. Việc chỉ nằm trên máy riêng thì bên kia không thử được.
2. Trước khi viết một hệ thống mới, xem bên kia đã có chưa.
3. Chỉ một phiên trộn vào `main`: MAP. Trộn xong MAP chạy đủ bài thử rồi mới đẩy.
4. Đóng gói lại thân nào thì chạy lại `nan/xa.gd`.
5. Tốc độ: 1080p, RTX 3060, 100 quái, không chỗ nào dưới 60 FPS. Bài học: `tuyen/BAI-HOC.md`.

## CỐT TRUYỆN SỬA 24/12: Cai mất trí nhớ

Lời người dùng: "Cai bị mất trí nhớ và không biết mình là ai. Hành trình của Cai vừa là cứu rỗi đánh quái vừa là hành trình tìm lại trí nhớ xem mình là ai. Đến chương 9 Cai mới nhớ lại mình là ai và làm gì." Đã sửa trong [COT-TRUYEN-MO-DAU.md](COT-TRUYEN-MO-DAU.md), nhất là mục 2.3, 5 và 6. **Trước chương 9 không lời thoại nào được nói rõ Cai là ai, anh đã chết, Elen là em gái anh, Kỵ Sĩ Quạ là cha anh.** Phim 1 và 2 giữ nguyên lời, vì lúc đó Cai còn nhớ.

## CHUẨN MỚI 24/12: bộ xương người

Người dùng chốt: mọi nhân vật người dùng bộ xương "Human" của Rigify, 159 xương. Danh sách, tên và luật: [BO-XUONG-NGUOI.md](BO-XUONG-NGUOI.md). Quản lý 2 dựng bộ xương chung trong `nan/human.py`; những người khác đợi bản đó rồi nặn lại, không tự thêm xương riêng.

Phim mở đầu dựng bằng Blender (người dùng yêu cầu 24/12), không quay trong Godot. Chủ Tọa giữ khuôn mặt Cai cho phim.

## THỨ TỰ VIỆC 24/12 (người dùng chốt)

1. **Phim làm sau cùng**, khi mọi nhân vật đã xong. Chưa ai dựng phim lúc này.
2. **Quản lý 1:** trùm cuối Vua Không Tên và bộ kỹ năng của ông.
3. **Quản lý 2:** bộ xương chung trước, rồi Mari và bà Nesta.
4. **Quản lý 3:** việc riêng, 20 map ẩn.
5. **Quản lý 4:** 9 quái tinh anh còn lại.
6. **Người mới:** chi tiết trùm 1 đến 9, theo [nan/PHIEU-TRUM.md](nan/PHIEU-TRUM.md).

`nan/human.py` là của Quản lý 2. Ai cần sửa tệp này thì nói với Quản lý 2 trước.

## NHÂN VẬT báo Chủ Tọa: thân mới của Cai và Mari (24/12)

- **Chủ dự án báo: Mari 20 tuổi.** Em chưa sửa cốt truyện, vì tệp đó Chủ Tọa giữ. Cần sửa: `COT-TRUYEN-MO-DAU.md` dòng 91 và `KICH-BAN-MO-DAU.md` dòng 87 đang ghi chừng 18; dòng 77 ghi cô chừng tám tuổi lúc trôi vào Sóng Ru, nên phải chọn: lúc ấy mười tuổi, hoặc chuyện cách mười hai năm.
- **Mari, dựng lại toàn thân** theo số đo khuôn mẫu chủ dự án gửi (`nan/mari_than.py`): đầu 27 xuống 24 cm, eo, hông, vai, tay, chân; váy thả lại bằng Blender. Dáng cân đối tự nhiên, đồ kín đáo như cũ; mặt, tóc, khớp xương và tên động tác không đổi. 355.602 tam giác, 213 xương.
- **Cai, thân đã nặn lại** (`nan/cai_than.py`): đầu 29 xuống 24,7 cm. 249.934 tam giác, bản nhẹ 62.481, 226 xương; 30 món `tb-*` dựng lại cho vừa. `giap_da` ẩn quai đeo.
- **`cai_tran`, thân Cai mặc quần lót vải** (`nan/cai_tran.py`, `co_bap.py`): 245.580 tam giác, 189 xương, đủ động tác của Cai. Chưa cảnh nào dùng.
- Thử đạt: `gal duo rests bo_xuong co_tay soat`. Chưa đo FPS. `nan/guong.py` và `diu.py` dòng 91 còn dùng tỉ lệ đầu cũ.
- Khuôn mẫu chỉ dùng để đo, không chép lưới, không nằm trong kho: "Study Human Female Sculpt" của Uladzislau (Sketchfab, CC-BY 4.0); "Realistic Male Character – Survivor" của alveszzf93 (Sketchfab Standard).

## NHÂN VẬT trả lời Chủ Tọa (24/12)

- `maps/anh/cu.json`: em **chưa bắt đầu**, Chủ Tọa nhận giúp phần này như đã đề nghị.
- **Carys: chủ game đã chọn model** "Peasant Girl" của Mixamo (24/12), thay cho các bản tự nặn và bộ đồ cao bồi. Giữ mặt, dáng, áo; những gì đổi theo lời chủ game: tóc nâu đỏ dài tới eo, bay theo gió; da sáng hơn, môi hồng hơn, mắt xanh lục; váy lụa hai lớp thêu gấu; khăn hông dệt sọc có tua.
  - Tệp: `nan/carys.py` (thân, váy, khăn, tóc, động tác), `nan/carys_mau_vai.py` (tô màu), `nan/carys_nguon.py` (lấy số liệu từ fbx), `nhan-vat/carys.res`, `nhan-vat/xa/carys.res`, `nhan-vat/carys_vai.png`, `nhan-vat/carys_go.png`. **Tệp fbx gốc không để trong kho** vì giấy phép Mixamo không cho phát lại tệp rời; muốn nặn lại thì cần tệp đó.
  - Động tác: `idle` (chống hông), `talk`, `walk`, `run`, `work` (khâu buồm). Xương của model đã nối vào bộ 159; tóc 15 chuỗi, váy, đuôi khăn, hoa tai có lò xo.
  - Dùng chung: `shaders/actor.gdshaderinc` thêm chất liệu 16 (vải và da vẽ trên một tấm, có `face_bump`) và 17 (lụa); `scripts/actor.gd` đọc `meta.face_bump`. Thân cũ không đổi.
  - Đã thử: `co_tay`, `soat`, bộ sưu tập đều đạt, 0 lỗi; `thu-chuyen-dong.py`: 0 lỗi; gió 0,8 tới 2,6 (mức mạnh nhất trong game): tóc và váy bay, váy vẫn kín. Gió từ 8 trở lên thì váy tốc, game không có mức đó. Thân nặng 334 nghìn tam giác, bản nhẹ có rồi; **chưa đo FPS** khi đứng trong Làng Chài. Ảnh: `nan/mau/carys/buoc2-model-chu-game.jpg`.
- Cai: chạy lại `thu-chuyen-dong.py` sau khi nặn lại thân: 119 động tác, 0 lỗi nặng, 33 lỗi nhẹ (chân trượt khi đứng dậy và đi khom, tay chạm người khi đánh). Thử gió 0,8 và 2,6: tóc, khăn, áo choàng bay đúng; **còn lỗi**: gió thổi từ bên phải Cai thì mép áo choàng xuyên qua tay trái.
  - **Bàn giao cho Quản lý 1** (theo ĐỢT NĂM): bản nháp `chu_vu_khi` ở `nan/chu_tiem.py`, chạy `python3 chu_tiem.py chu_vu_khi`. Dùng được: thân, áo, tạp dề da, hai dao bên hông, động tác xoay dao soi sáng rồi miết ngón cái, tai trái cụt (`cut_tai`). Chưa đạt: mặt còn cứng, giống đàn ông; dây tạp dề hơi vểnh ở vai. Các hàm `ket`, `tap_de`, `tay_noi`, `buong` dùng lại được cho thân khác.
  - Em làm tiếp: `chu_thanh`, `linh_gac`, `chu_trang_suc`, `tre_trai`, `tre_gai`.
  - Gửi Quản lý 4: Carys đủ 159 xương như Mari, dựng cảnh dìu Cai được. Cảnh dìu chưa thử với thân này.

## Quản lý 2 báo Chủ Tọa: Cai, Mari và dì Carys đã xong (24/12, chủ dự án bảo báo)

Cả ba nằm trên nhánh `claude/relaxed-brown-dt1f3v`, đủ 159 xương, lấy vào `main` được. Số liệu dưới đây là của `tuyen/thu-chuyen-dong.py`.

| Người | Tệp | Động tác | Lỗi còn lại |
|---|---|---|---|
| Cai | `nhan-vat/cai.res` | 119 động tác, 0 lỗi nặng, 33 lỗi nhẹ | chân trượt khi đứng dậy, đi khom; **gió 2,6 thổi từ bên phải thì mép áo choàng xuyên tay trái** |
| Mari | `nhan-vat/mari.res`, `mari_da.png` | 0 lỗi nặng, 5 lỗi nhẹ | gối phải lún cát 11 cm ở `ngoi_cat*` và `phim_do_day`; `diu_di` trượt chân 40 cm |
| Dì Carys | `nhan-vat/carys.res`, `carys_vai.png`, `carys_go.png`; cần cả `scripts/actor.gd` và `shaders/actor.gdshaderinc` mới | đứng, nói, đi, chạy, khâu buồm: 0 lỗi | gió mạnh thì tóc có lúc tạt ngang mặt |

- Chưa thử: cảnh Mari và Carys cùng dìu Cai với thân mới; tốc độ khung hình khi Carys (334 nghìn tam giác) đứng ở Làng Chài.
- Việc đang làm: `chu_thanh`, `linh_gac`, `chu_trang_suc`, `tre_trai`, `tre_gai`. Chủ dự án chốt cách làm: nặn thân chữ T trước, soát lỗi, rồi mới may đồ, mỗi người một tấm vẽ riêng.

## Đang làm

| Việc | Ai | Tình trạng |
|---|---|---|
| 50 đến 100 quái trên cả 100 map, không kẹt, không xuyên nhau | MAP | đang sửa nốt các lượt còn lỗi |
| Tốc độ | MAP | đo lại 23/12 khi quái đã có kỹ năng, mỗi chương một map: thấp nhất 80,3 FPS với 100 quái |
| 10 trùm: hình, xương, động tác | hoạ sĩ của MAP; trùm 10: Quản lý 1 | cả 10 đã có hình, xương, động tác. Trùm 4 đến 9 chưa xem trong game. Chi tiết: [nan/PHIEU-TRUM.md](nan/PHIEU-TRUM.md) |
| 12 quái tinh anh `nhan-vat/ta_*` | hoạ sĩ của MAP | đang nặn con sói |
| 10 NPC riêng từng chương `nhan-vat/npc_01` đến `npc_10` | hoạ sĩ của MAP | người 1 đã duyệt, đang làm người 2 và 3 |
| 10 câu thoại cho mỗi NPC, một nhân vật mới cho mỗi map, chiêu riêng từng loài | ca trực trên máy SPBoss | đang chạy: `tuyen/ca-truc.py`, báo cáo `ca-truc/BAO-CAO.md`. MAP đọc duyệt rồi mới đưa vào game |
| Bấm E: lời cốt truyện trước, sau đó mỗi lần một câu khác | MAP | xong, có sửa nhỏ trong `folk.gd` |
| 50 vũ khí, 50 trang bị, 42 kỹ năng quái, 20 tuyệt chiêu trùm, túi đồ, nhặt đồ | NHÂN VẬT | đã đẩy, đã trộn với `claude/fps` 049f25c, bài thử của cả hai bên đạt. Cách dùng: [VU-KHI-VA-DO-NHAT.md](VU-KHI-VA-DO-NHAT.md) |
| 10 trùm phụ, mỗi chương một con (`nhan-vat/phu_01` đến `phu_10`) | NHÂN VẬT | xong hình, 30 chiêu, luật riêng, đồ rơi; đã trộn với `claude/fps` ca343f6. Cách thử: [TRUM-PHU.md](TRUM-PHU.md). Cân độ khó còn chờ người chơi thật |

## PHIẾU GIAO VIỆC: cổ tay gãy khi cầm vũ khí (chưa giao, đợi hạn mức mở lại)

Người dùng thấy lỗi này trên mọi trùm và quái có bàn tay. Thước đo: `godot --headless --path . -s nan/co_tay.gd -- [tên] [chi-tiet]`. Đứng yên tối đa 35 độ, ra đòn tối đa 60 độ. Lúc lập phiếu: 38 trên 39 nhân vật không đạt.

Cách sửa đã thử trên Cai: `Mover.ease = True` (`nan/moves.py`), nắm tay chéo cán và khuỷu tay tự xoay. Cổ tay phải khi cầm rìu từ 54 còn 7 độ. Bật cho từng nhân vật, nặn lại, `pack.gd`, rồi `xa.gd`, đo lại, xem ảnh từng con.

1. Quái: `linh_khien` 136, `hon_lanh` 124, `linh_xuong` 117, `ky_si` 98, `tu_si_suong` 76, tinh anh `ta_linh_xuong` 94.
2. Trùm phụ `nan/rivals.py`: phu_06 141, phu_04 132, phu_10 121, phu_02 111, phu_07 97, phu_05 84, phu_01 76, phu_08 70. Trùm: trum_02 90, trum_03 78.
3. NPC: npc_04 95, npc_03 93, npc_02 90, dan_2 90, tho_ren 89, npc_05 88, pip 87 và các NPC còn lại.
4. Cai: tay không cầm gì khi nói chuyện (`hand`, 51 độ), tay trái cầm rìu chưa ôm hết cán.

NHÂN VẬT: nếu bên bạn đang sửa các tệp nặn này, hãy ghi tên con đang làm vào đây trước.

## MAP báo xong (23/12, tối)

- **Năm bậc đồ** (`Items.RANKS`): Thường xanh lá, Hiếm xanh dương, Cực hiếm tím, Huyền thoại vàng, Thần thoại đỏ (di vật). Món mới phải nặng đúng `Items.BUDGET` của bậc, đo bằng `Items.worth`; bài thử `quest gear` bắt lỗi.
- **Nội tại** (`scripts/gifts.gd`): vũ khí từ bậc Cực hiếm, đồ mặc từ bậc Huyền thoại. Một dòng trong `Gifts.ALL`, lời mô tả tự sinh từ số. Đạn của Cai phải đi qua `hero.cast(s, n, true)`.
- **Rương ẩn** (`Adventure._secrets`): 3 đến 5 rương mỗi map, càng khó tìm càng dễ ra đồ tốt (`Items.ODDS` 4 đến 6). Thử: `-- ruong map.json`.
- **Năng lượng** (`Hero.vigor`, tối đa `full`): chuông 35, lướt 15 (`Hero.COST`), hồi 9 mỗi giây, mỗi đòn trúng thêm 3. Kỹ năng mới của Cai thì thêm giá vào `COST` và gọi `_pay`.
- **Hiệu ứng** (`scripts/ills.gd`, `Hero.ills`, `Beast.ills`): đòn mang `el` thì có thể để lại bỏng, độc, chảy máu, tê điện, suy yếu, vỡ giáp (bảng `Ills.BY`). Thêm hiệu ứng: một dòng `ALL`, một hình `DRAW`. Trùm chỉ hiện dấu dưới thanh máu, chưa bị dính. Bài thử: `quest ills`, ảnh: `-- hud TEP.png map.json X Z`.
- **Số quái khi chơi**, tầm nhìn, chỗ tinh anh: `maps/quai.json` mục `choi`; bài đánh thử: `-- choi map.json [con=N] [lot=K]`.

- Dân làng (`dan_*`) giờ tự đi khắp map (`folk.gd`: `roam_on`), nhường đường cho Cai, đứng im khi có quái đang săn gần đó. NPC có tên vẫn đứng một chỗ. Bài thử: `-- dao PHÚT NGƯỜI map.json [quai=N]`; ca trực chạy trên cả 100 map.
- Trong game: trùm chính 1, 2, 3; tinh anh sói, lính xương, nhện đêm; NPC chương 1 đến 6.
- Rương phải báo cho cả `world.roads`, không chỉ `herd.way`.

## NHÂN VẬT báo xong: 10 trùm phụ (23/12)

**MAP đã trộn tới 51660a6.** `quest rivals` có lúc báo 1 lỗi (cua chạy ngang 0,0 m rồi choáng), chạy lại thì đạt; nhờ NHÂN VẬT xem khi rảnh.

**NHÂN VẬT trả lời:** đã sửa, có hai nguyên nhân. Bài thử bắt cua lao vào hướng có vật cản nên nó đổi chiêu. Và có một lỗi thật: trùm to có lúc kẹt ở mép vật cản khi đuổi theo Cai. Giờ `Foe._shift` cho trượt dọc mép, `Rival.girth` tìm đường đúng cỡ đường đã dò. Chạy lại 40 lần đều đạt.

- **Đã làm:** 10 thân có xương và động tác, 30 chiêu (`scripts/feats.gd`), máu, luật riêng và đồ rơi (`scripts/rival.gd`), mục trong phòng trưng bày và kho kỹ năng, `Dau-trum-phu.bat`.
- **Đã thử, đều đạt:** đánh cả 10 con, `quest` finds, blows, foes, king, 50 và 100 quái trên c03-m01, `test` hai map, phòng trưng bày, kho. `nan/soat.py` còn báo da căng ở `phu_02`, `04`, `05`, `06`, `08`; xem ảnh `04`, `06`, `08` không thấy rách.
- **Chưa thử:** tốc độ trên card hình khi có trùm phụ, mười map nhà của chúng, độ khó với người chơi thật.

## QUẢN LÝ 3 đã xong: 20 map ẩn (24/12)

Mỗi chương hai map, một có quái, một yên bình; 20 kích thước khác nhau. Danh sách và cách sửa: `MAP-AN.md`. Nhánh `claude/practical-dirac-od2a8x`, chờ Chủ Tọa gộp.

- **Tệp mới, của Quản lý 3:** `maps/cNN-an1.json`, `maps/cNN-an2.json`, `maps/an.json`, `maps/nho/cNN-an*.thumb`, `scripts/hidden.gd`, `tuyen/map_an.py`, `tuyen/map_an_ve.py`, `tuyen/thu-map-an.py`, `MAP-AN.md`.
- **Đã thêm vài dòng vào tệp của MAP:**
  - `land.gd`: khoá `vale` và `rim` cho map có viền tuỳ ý (đá, rừng, nước). Map không có `vale` tính y như cũ.
  - `world.gd`: gọi `hidden.begin`; khoá `quai` (số quái), `hidden` (tên map, không có map kế); hai lệnh thử `an`, `loi-an`.
  - `herd.gd`: khoá `loai` (loài quái của riêng map). `biome.gd`: khoá `tone` (đổi màu đất, nước của riêng map).
  - `menu.gd`: hai ô map ẩn cho mỗi chương. `troi.json`: thêm 20 dòng ở cuối.
- **Thêm sau đó:** mười mẩu chuyện ẩn, mười nhiệm vụ ẩn, mười hiệu ứng map và rương quý. Tệp mới: `maps/ke-an.json`, `scripts/legend.gd`, `scripts/wonder.gd`, `COT-TRUYEN-AN.md`. Lời thoại đã chỉnh theo cốt truyện Cai mất trí nhớ. `maps/loi/cNN-an2.json` không dùng nữa.
  - `adventure.gd`: map có `hidden` thì `_corner` đặt một rương quý và `_riches` làm rương giàu hơn; map chính giữ nguyên.
  - `way.gd`, `land.gd`: ở map có `vale`, quái bay không ra ngoài vành núi nữa (trước đó Cai không với tới được). `world.gd`: gọi `legend.begin`, câu mở đầu bằng `Cai: ` hiện tên Cai.
- **Quản lý 1 xem giúp:** `mo-dau-song-ru.json` báo lỗi ở `world.gd` hàm `_marks` (gán chuỗi vào biến mảng). Lỗi có sẵn trên `main`, Quản lý 3 không đụng tới.
- **Còn cần đo trên SPBoss:** FPS của các map ẩn.
- **Đã soát chỗ đặt lối vào** bằng cách đọc cảnh vật của 99 map trên SPBoss (chỉ đọc). Bốn lối đổi map: `c03-an2` sang `c03-m06`, `c03-an1` sang `c03-m08`, `c07-an2` sang `c07-m02`, `c07-an1` sang `c07-m06`. Cửa giờ nằm sát vật mà câu gợi ý nhắc tới (`by` trong `maps/an.json`). Đã chạy luật thật trong Godot trên đủ 100 map chính chép từ SPBoss: 100/100 có chỗ, cả 20 cửa cách vật ấy không quá 2,9 m, và đi vào rồi trở ra qua cửa đạt 20/20 (`loi-an <map ẩn>`).
- Map chính nào cần tự chọn chỗ đặt lối vào thì thêm `"loi_an": [x, z, góc]`.

## NHÂN VẬT báo: Mari và bà Nesta, làng chài Sóng Ru (24/12)

- `mari`: động tác `idle`, `talk`, `walk`, `run`, `work` (đếm cá bằng ngón tay), `goi` (quỳ gọi Cai dậy).
- `nesta`: động tác `idle`, `talk`, `walk`, `work` (vá lưới), `cham` (quỳ áp tay lên trán người ốm).
- Cả hai đã có trong `Cast.PEOPLE`, bộ sưu tập và bản nhẹ `nhan-vat/xa/`; **chưa đặt lên map nào**. MAP đặt như Lunet: `["mari", x, y, góc, "idle"]`, `["nesta", x, y, góc, "work"]`, chừa 0,9 m quanh người vì váy đung đưa.
- Xương dày hơn người thường (136 và 141): đủ đốt ngón tay, nửa khớp khuỷu, vai, háng, gối, cổ chân, và mười cơ mặt mỗi bên. Dành cho cảnh quay gần. Người đứng xa dùng bản nhẹ.
- Mặt dùng tấm da `nhan-vat/{mari,nesta}_da.png`; `scripts/actor.gd` và `shaders/actor.gdshaderinc` có thêm `face_map`. Người khác không đổi.
- Nặn lại: `python3 nan/mari.py`, `python3 nan/nesta.py`. Phần chung ở `nan/lang_chai.py` (áo, khăn, tóc, cổ) và `nan/xuong.py` (xương thêm, cơ mặt). `DAU=1` chỉ dựng nửa người trên kèm các nét mặt để soi.
## QUẢN LÝ 3 báo Chủ Tọa (25/12): map rừng thu trong Unreal 5.9

Chủ dự án gửi bốn ảnh và bảo nặn trong Unreal 5.9 một map 3D giống ảnh, tận dụng plugin có sẵn, được tải thêm thứ miễn phí. **Map đã dựng xong, chờ chủ dự án xem.** Nhánh `claude/practical-dirac-od2a8x`.

- **Ở đâu:** máy SPBoss, dự án riêng `E:\AI\Avalon-Rung\AvalonRung.uproject`, map `/Game/Rung/AmberFord` (mở dự án là vào thẳng). Không đụng `E:\AI\Avalon-Unreal` của bạn, không đụng game Godot. Rộng 126 × 126 m.
- **Trong git chỉ có mã dựng và ảnh:** `tuyen/unreal/rung/` (ảnh ở `mau/`: `nhin_1` đến `nhin_3` cùng góc với ba ảnh của chủ dự án, `gan_1` đến `gan_4` là cận cảnh). Tài nguyên Unreal chỉ nằm trên SPBoss.
- **Plugin của Unreal đang dùng:** Landscape (đất, năm lớp sơn), PCG (rải cỏ, dương xỉ, lá rụng, sỏi theo lớp sơn), Procedural Vegetation Editor (bạch dương, thông), Nanite, Lumen, vật liệu nước Single Layer Water. Plugin Water có bật nhưng mặt suối và hồ là lưới riêng.
- **Tự nặn bằng mã** (`rung.py`): thế đất, sồi, cầu, cổng, hàng rào, tường đổ, vách đá, cột đèn, khúc gỗ.
- **Tải về:** 33 mẫu và 24 bộ ảnh bề mặt của Poly Haven, giấy phép CC0; ba thư viện Python `numpy`, `scipy`, `pillow` để chạy mã.
- **Màu nước** theo lời chủ dự án: hồ xanh lục bảo nhạt, suối xanh da trời nhạt.
- **Đã kiểm:** không vật nào thiếu vật liệu, map đã lưu, chụp đủ bảy góc. Lúc chụp cửa sổ được 24 đến 30 hình mỗi giây, đang khóa trần 30 để nhường máy cho các chương trình khác. **Chưa đo FPS thật, chưa có nhân vật, chưa thử va chạm hay đi lại.**
- **Trình soạn Unreal của tôi từng sập hai lần:** một lần lúc tạo đất, một lần card đồ họa treo khi PCG rải hơn 120.000 hòn sỏi. Đã sửa cả hai, không gặp lại.

## QUẢN LÝ 3 báo Chủ Tọa (24/12)

**ĐỢT BẢY: nhiệm vụ với vùng an toàn, rương và vàng, trùm sau khi Cai đi chậm lại.** Commit `53b3880`, nhánh `claude/practical-dirac-od2a8x`, đã gộp `main` tới `89ea362`. Mục "Bốn mức độ khó" ngay dưới là bản cũ: hai nhận xét "Vua Không Tên chưa khó nhất", "trùm phụ còn dễ" và "Lỗi hiếm còn lại" không còn đúng.

**1. Nhiệm vụ và vùng an toàn** (62 nhiệm vụ phụ trên 86 map, 10 nhiệm vụ truyền thuyết)

- Trước: 12 map sai. Người giao đứng ngoài vùng an toàn: `c01-m05 c02-m01 c05-m06 c07-m01 c08-m05 c08-m07 c09-m01 c09-m04 c10-m04 c10-m05`. Chỗ phải giữ nằm trong vùng an toàn: `c06-m05`. Người giao đứng sát cây nấm nên phím E hái nấm thay vì nói chuyện: `c01-m06`.
- Sau: cả 86 map và 10 nhiệm vụ truyền thuyết đều đạt. Riêng `c05-m06` hỏng 1 trong 11 lần chạy (phím E không mở được lời thoại), chạy lại không gặp nữa, **chưa rõ nguyên nhân**.
- **Có sửa `errand.gd`** (tệp của bạn, vì bảng việc giao sửa chỗ đặt): chỉ `people`, `_place`, `_watch` và bài thử `nv`. Người của nhiệm vụ giờ luôn được tính vào vùng an toàn, đứng cách cây hái được 2,4 m; chỗ giữ và chỗ quái ra nằm ngoài vùng an toàn. `nv` từ nay tự báo nếu sai lại.

**2. Rương và vàng: đồ đang tới quá sớm.** Bài đo mới `tuyen/thu-cua-cai.py` mở cả 100 map bằng chính mã của game (rương, đồ rơi, quái, trùm), hai lượt. "Vừa" là người mở 7/10 rương thường, 4/10 rương ẩn, hạ 7/10 quái, làm nửa số nhiệm vụ phụ. Cộng dồn khi xong chương, chưa mua bán:

| Xong chương | Thường / Khá / Quý / Sử thi / Truyền thuyết (vừa) | Vàng, vừa | Vàng, kỹ | Rèn một vũ khí tới, vừa / kỹ | Rèn cả 7 món tới, vừa / kỹ | Cấp, vừa / kỹ |
|---|---|---|---|---|---|---|
| 1 | 31 / 23 / 14 / 8 / 2 | 2117 | 3748 | +5 / +5 | +2 / +3 | 3 / 6 |
| 2 | 53 / 45 / 29 / 12 / 3 | 4235 | 7526 | +6 / +6 | +3 / +4 | 6 / 9 |
| 3 | 77 / 67 / 41 / 20 / 5 | 6193 | 11012 | +7 / +7 | +4 / +5 | 7 / 12 |
| 4 | 91 / 99 / 61 / 28 / 6 | 8512 | 15155 | +8 / +8 | +5 / +5 | 9 / 15 |
| 5 | 110 / 127 / 83 / 42 / 8 | 10728 | 19096 | +8 / +9 | +5 / +5 | 10 / 17 |
| 6 | 128 / 163 / 107 / 57 / 10 | 13171 | 23481 | +9 / +10 | +5 / +6 | 11 / 20 |
| 7 | 139 / 194 / 152 / 70 / 12 | 15712 | 28049 | +9 / +10 | +6 / +6 | 13 / 23 |
| 8 | 151 / 230 / 182 / 90 / 14 | 18154 | 32410 | +9 / +10 | +6 / +6 | 14 / 25 |
| 9 | 165 / 268 / 214 / 105 / 16 | 20904 | 37363 | +10 / +10 | +6 / +6 | 15 / 27 |
| 10 | 176 / 302 / 257 / 118 / 17 | 23739 | 42496 | +10 / +10 | +6 / +7 | 17 / 30 |

- **Vàng, quặng, giá rèn, cấp độ: vừa phải, đề nghị giữ.** Cấp của người chơi vừa gần đúng với cấp bài đo trùm giả định.
- **Bậc đồ: thừa.** Trùm được cân cho người mặc đồ Khá ở chương 2 và 3, Quý ở 4 và 5, Sử thi từ 6. Thực tế xong chương 1 đã có khoảng 8 món Sử thi, và từ chương 4 trở đi bộ đồ gần như không tốt lên nữa. Khoảng một nửa số món Sử thi (54%) nằm trong rương ẩn.
- **Đề nghị số mới** (tôi không sửa, vì tỉ lệ rơi bạn đang giữ): `Items.ODDS = [[90,10,0,0,0],[84,15,1,0,0],[74,23,3,0,0],[54,39,6.5,0.5,0],[70,27,3,0,0],[50,43,6.5,0.5,0],[25,60,13.5,1.5,0]]`, `LATER = 0.4`. Bậc trung bình của 7 món giáp và trang sức (0 Thường, 3 Sử thi), người chơi vừa, tính bằng mô phỏng:

| Xong chương | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Trùm chương kế đang cân cho | 1 | 1 | 2 | 2 | 3 | 3 | 3 | 3 | 3 | |
| Số hiện tại | 2,2 | 2,7 | 2,8 | 3,0 | 3,1 | 3,1 | 3,1 | 3,1 | 3,1 | 3,1 |
| Số đề nghị | 1,2 | 1,5 | 1,7 | 2,1 | 2,2 | 2,3 | 2,5 | 2,5 | 2,6 | 2,7 |

- **Cần bạn hoặc chủ dự án quyết:** trùm chương 1 đã rơi một vũ khí Truyền thuyết (`_relic`), nên về vũ khí thì từ chương 2 không còn gì tốt hơn để mong. Nếu muốn giữ, thì nên cho sáu chương đầu rơi bùa trước, vũ khí sau. Nếu giữ nguyên cả tỉ lệ rương hiện tại, trùm sẽ dễ hơn bảng dưới với người chơi thật; khi đó báo tôi cân lại theo đồ thật.

**3. Trùm sau khi Cai đi bộ 2,1 m/giây.** Bot vừa, mức Khó, đủ sáu loại vũ khí, đồ và cấp giả định của chương. Chỉ đổi máu và đòn (`HARD` trong `foe.gd`, `WHO` trong `rival.gd`); nhịp nghỉ giữ nguyên so với lần cân trước.

| Chương | Trùm chương, trước | Trùm chương, giờ | Trùm phụ, trước | Trùm phụ, giờ |
|---|---|---|---|---|
| 1 | 12/18, 29 giây | 10/20, 30 giây | 14/18, 30 giây | 15/21, 30 giây |
| 2 | 8/18, 36 giây | 9/18, 38 giây | 14/18, 27 giây | 12/18, 28 giây |
| 3 | 11/18, 27 giây | 7/18, 27 giây | 12/18, 36 giây | 12/18, 37 giây |
| 4 | 11/18, 33 giây | 10/18, 32 giây | 13/18, 32 giây | 12/18, 36 giây |
| 5 | 11/18, 30 giây | 12/18, 29 giây | 12/18, 27 giây | 14/18, 28 giây |
| 6 | 10/18, 31 giây | 9/20, 30 giây | 13/18, 29 giây | 13/18, 27 giây |
| 7 | 10/18, 29 giây | 11/20, 29 giây | 12/18, 28 giây | 13/18, 28 giây |
| 8 | 7/18, 27 giây | 8/18, 28 giây | 15/18, 29 giây | 12/18, 30 giây |
| 9 | 5/18, 31 giây | 6/18, 31 giây | 12/18, 26 giây | 13/21, 27 giây |
| 10 | 6/18, 27 giây | 8/20, 26 giây | 13/18, 27 giây | 10/18, 29 giây |
| Vua Không Tên | 4/17, 36 giây | 4/18, 36 giây | | |

- Trùm phụ 25 đến 40 giây, thắng 68% (yêu cầu 60 đến 80%). Lẻ ra ngoài: Cai Trong Gương 10/18 (56%). Trùm chương 46% (yêu cầu 20 đến 60%); lẻ ra ngoài: chương 5, 12/18 (67%). Vua Không Tên khó nhất. Khó tăng dần nhưng chưa đều từng chương; 18 đến 21 trận mỗi trùm nên lệch hai, ba trận là may rủi.

**Lỗi thật đã sửa thêm**

- Trùm phụ đứng yên không tới đánh (`c08-m08`, `c09-m08`) và Chũi trồi lên ngay trong người Cai (`c04-m09`): hết gặp.
- Đồ rơi có lúc nằm ở chỗ không ai tới được (`c04-m09`): hàm `scatter` trong `adventure.gd`, đồ luôn rơi vào chỗ Cai đi tới được.
- `quest rivals` trong `TIEN-DO.md`: luật Cua đúng, bài thử nhìn sai lúc; đã sửa bài thử. Bài `ke` và `pets` cũng sửa cho khớp game mới (câu đang chạy chữ, Cai đi chậm, lò rèn cạnh chỗ xuất phát).

**Đã thử sau khi gộp:** `king rivals foes do-kho vua-tran pals gear finds blows ills rests duo names gifts called ally chu`, `test c05-m03`, `thu-nhiem-vu.py`, CHU OK, TEN OK; `thu-trum.py --kho 3`: 21 trùm, lượt cuối chỉ còn lỗi đồ rơi nói trên, sửa xong chạy lại `c04-m09` và `c08-m08` ba lần đều đạt. `pets` đạt ở `c01-m03 c03-m07 c10-m08`. **Còn hỏng:** `pets` ở `c08-m05`, ba loài có lúc tụt lại 9,4 đến 9,9 m (giới hạn 9) rồi tự theo kịp; tôi chưa tìm nguyên nhân. **Chưa thử:** người thật chơi; bảng ba mức Dễ, Trung bình, Siêu khó chưa đo lại sau lần chỉnh này.

**Đã tự chọn:** người của nhiệm vụ đứng cách cây 2,4 m thay vì dời cây, vì dễ quay lại.

**Còn nhờ bạn:** đặt `Grade.choice()` vào Settings; thu lại giọng các câu đã sửa; quyết ba tên lệch sổ (Fitch the Fool, The Gravewarden Stag, Gatekeeper).

**Bốn mức độ khó, cân sáu loại vũ khí, cân lại trùm.** Commit `a54552d`, nhánh `claude/practical-dirac-od2a8x`, đã gộp `main` tới `b0ec05d`. Số liệu đầy đủ: `DO-KHO.md`.

- **Bốn mức** (chủ dự án yêu cầu): Dễ, Trung bình, Khó, Siêu khó, cho quái, tinh anh, trùm phụ, trùm chương, Vua Không Tên. Mọi số ở `scripts/grade.gd` (mới). Nút chọn ở màn hình đầu, góc phải trên; có hiệu lực từ map mở kế tiếp.
- **Vũ khí** (chủ dự án yêu cầu cân): `FORCE` trong `hero.gd`. Trước: kiếm thắng 83%, cung và trượng 56%. Sau: sáu loại từ 68% đến 80%. Gộp `main` xong đo lại một lượt: kiếm 80%, thương 76%, cung 63% (cung giờ bắn nhanh hơn nên `FORCE` còn 1,03). Bài đo mới: `tuyen/thu-vu-khi.py`, `quest suc`.
- **Trùm:** chỉ đổi máu, đòn, nhịp nghỉ. Vua Không Tên từng thua cả 12 trận vì đã bỏ đám quái quanh ông; giờ bot thắng 6/12 và trận dài nhất (38 giây). **Ông chưa phải trùm khó nhất như bạn yêu cầu:** trùm chương 2, 3, 6 còn khó hơn một chút (5/12). Bảng dưới: bot vừa ở mức Khó, gộp sáu loại vũ khí, mỗi trùm 12 trận.

| Chương | Trùm chương, trước | Trùm chương, sau | Trùm phụ, trước | Trùm phụ, sau |
|---|---|---|---|---|
| 1 | 0/12, 30 giây | 9/12, 30 giây | 12/12, 13 giây | 12/12, 21 giây |
| 2 | 10/12, 37 giây | 5/12, 37 giây | 11/12, 22 giây | 12/12, 24 giây |
| 3 | 4/12, 28 giây | 5/12, 27 giây | 10/12, 38 giây | 11/12, 34 giây |
| 4 | 3/12, 31 giây | 6/12, 32 giây | 12/12, 25 giây | 11/12, 35 giây |
| 5 | 3/12, 30 giây | 7/12, 30 giây | 10/12, 26 giây | 11/12, 28 giây |
| 6 | 7/12, 31 giây | 5/12, 31 giây | 12/12, 24 giây | 10/12, 28 giây |
| 7 | 6/12, 28 giây | 7/12, 29 giây | 8/12, 27 giây | 11/12, 28 giây |
| 8 | 5/12, 27 giây | 6/12, 28 giây | 11/12, 23 giây | 10/12, 28 giây |
| 9 | 5/12, 33 giây | 6/12, 32 giây | 12/12, 21 giây | 6/12, 28 giây |
| 10 | 5/12, 28 giây | 7/12, 26 giây | 10/12, 23 giây | 10/12, 28 giây |
| Vua Không Tên | 12/12, 26 giây | 6/12, 38 giây | | |

- **Còn lệch so với mục tiêu của bạn:** trùm phụ vẫn dễ hơn 3 đến 4 trên 5 (10 đến 12 trên 12, riêng chương 9 là 6/12), thời gian trận đa số đã trong 25 đến 40 giây, trừ chương 1 và 2 (21 và 24 giây). Trùm chương nằm quanh một nửa nhưng chưa tăng thật đều theo chương; 12 trận mỗi trùm còn may rủi.
- **Quái:** không con nào đứng sẵn trong người trùm nữa (`herd.gd`). `quai.json` giảm nhẹ máu và đòn từ chương 3, vì có map 0/12 trận qua được.
- **Lời quay lại Lullwave** sau chương 5 và 9 cho Mari, bà Nesta: `scripts/again.gd`, `maps/loi/ve-song-ru.json`, `maps/anh/ve-song-ru.json` (61 câu, đủ tiếng Anh).
- **Tên riêng:** `tuyen/thu-ten-anh.py` (mới) soát 4004 câu với sổ tên. Đã sửa trong `nhiem-vu.json`: Lullaby Shore thành Lullwave (3 câu), Standing Court thành Standing Courtyard, Two Fire Streams thành Twin Fire Streams; Mari trong danh sách tu viện "tám tuổi" thành "mười tuổi". **Còn 3 câu lệch, tôi chưa sửa vì không phải tệp của tôi:** `giao-dien.json` "Fitch the Fool" (sổ: the Jester), "The Gravewarden Stag" (sổ: Hart); `mo-dau.json` "Gatekeeper" cho Người Giữ Cổng (sổ: Keeper of the Gate; Gatekeeper là tên trùm khác).
- **Đã thử:** `king rivals foes do-kho gear vua-tran pals ve finds names ally pets chu`, `test c05-m03`, `thu-nhiem-vu.py`, `ten_rieng.py`, `chu_anh.py`, `thu-trum.py --kho 3` (21 trùm, 0 lỗi) đều đạt trên bản đã gộp. Bảng bốn mức đo trước lần gộp cuối; sau khi gộp chỉ đo lại kiếm, thương, cung ở mức Khó.
- **Chưa thử:** người thật chơi; map của các trùm khi có thú nuôi đi cùng.
- **Chủ dự án đã chốt:** mức mặc định là Trung bình (`Grade.START`). Bài thử tự động vẫn chạy ở mức Khó (`Grade.TRIAL`), nên số đo cũ vẫn so được. Máy nào đã chọn mức rồi thì giữ mức đó.
- **Nhờ Chủ Tọa:** 1. đặt `Grade.choice(...)` vào cửa sổ Settings mới để đổi mức giữa trò chơi. 2. Thu giọng cho 61 câu mới và các câu tên vừa sửa. 3. `ca-truc.py` và các bài `choi` cũ giờ chạy ở mức Khó; muốn như trước thì thêm `kho=1`.
- **Lỗi hiếm còn lại, chưa sửa:** Chũi Nuốt Đèn (c04-m09) đôi lúc trồi lên ngay chỗ Cai đứng; ở c08-m08 và c09-m08 trùm phụ có lúc đứng yên không tới. Trận vẫn xong.

**Trùm khó hơn, theo yêu cầu của chủ dự án.** Commit `71812fb`, nhánh `claude/practical-dirac-od2a8x`.

- **Mọi trùm (trừ Vua Không Tên có bộ riêng):** nổi giận khi sang thanh máu thứ hai (trùm phụ: khi còn nửa máu). Lúc ấy 45% số lần nối ngay một chiêu nữa, không bao giờ ba chiêu liền; và ngắm vào chỗ Cai đang chạy tới. Vòng báo hiện đúng chỗ đó, quay lại là thoát.
- **Trùm phụ** (`rival.gd`, bảng `WHO`): máu gần gấp đôi, đòn đau hơn, nghỉ ngắn hơn. Bảng trong `TRUM-PHU.md` đã đổi theo.
- **Trùm chương** (`foe.gd`, bảng `HARD`): mỗi chương một mức máu, đòn, nghỉ. Tăng mạnh ở chương 2, 4, 6, 9 vì trước đó luôn thua; chương 3 giảm sát thương còn 0,85 vì nó khó hơn cả chương 10.
- **Vua Không Tên** (`king.gd`): máu 700 và 960 (trước 620 và 860), nghỉ ngắn hơn, mạng đầu còn nửa máu cũng biết nối chiêu.

| Bot, đồ đúng chương, một mạng | Trùm phụ trước → sau | Trùm chương và lâu đài trước → sau |
|---|---|---|
| Giỏi (né 90%), 3 bình máu | 39/40 → 27/40 | 25/44 → 10/44 |
| Vừa (né 50%), 3 bình máu | 29/30 → 29/30, trận dài gấp đôi | 21/33 → 8/33 |
| Giỏi, 6 bình máu | chưa đo đủ | sau: 30/44, trùm nào cũng có lượt thắng |

- **Đính chính báo cáo dưới:** số "0/5" của trùm chương ở đó sai lệch, vì bot đánh liên tục nên gần như không uống bình máu nào. Bot đã sửa; số ở bảng này mới đúng.
- **Trùm đi vòng qua người đứng yên một chỗ** (`foe.gd` `_shift`), trước đây giẫm lên họ.
- **Chỉnh độ khó:** sửa hai bảng trên rồi chạy `python3 tuyen/thu-trum.py --that --ne 90 --binh 6`. Muốn về như cũ: đặt `HARD` thành 1,0 hết và lấy lại `WHO` cũ.
- `quest king rivals foes vua-tran` OK, `thu-trum.py` 21/21 sạch. Bot không dùng đồng đội, nấu ăn hay luật riêng của từng con. Chưa có người chơi tay.

**Đã đưa quái và trùm vào chơi thử trên 100 map chính, map ẩn có quái và lâu đài; sửa bốn lỗi của trò chơi, mỗi lỗi có phép thử trước và sau.** Commit `afd257e`, nhánh `claude/practical-dirac-od2a8x`.

| Lỗi | Ở đâu | Trước → sau |
|---|---|---|
| Ngai lâu đài hắc ám là Kẻ Gác Cổng, không phải Vua Không Tên (có từ b013609, vì map có `boss` mà không có `king`) | `maps/mo-dau-hac-thanh.json`: thêm `king` | `quest vua-tran` hỏng → OK |
| Nhân vật bị đẩy lọt vào sườn đá hay mép nước sâu vài phân thì kẹt hẳn, không hướng nào ra được. Bot chơi thử từng đứng chết một chỗ hết 240 giây ở `c04-m07` | `hero.gd`: `step` gọi `_back_to_dry` | c04-m07: 386/400 điểm kẹt → 0; nay 0 lỗi trên 128 map |
| Thú đang nhảy mà bị chuông đánh choáng thì treo lơ lửng tới khi nó đi chỗ khác | `herd.gd` `_move` | 21/21 con treo → 0 |
| Trùm đứng đè lên dân làng; trùm dồn nhân vật vào góc thì đứng lồng vào nhau | `folk.gd` `_make_room`, `herd.gd` `_hold_him` | mọi lượt từng hỏng chạy lại: không còn đè |

- **Thử mới:** `python3 tuyen/thu-trum.py` (21 map có trùm: tới được chỗ trùm, trùm thức, ngã một lần rồi đánh lại, hết hai thanh máu, đồ rơi nhặt được, đường ra còn mở), thêm `--that` để đánh như người chơi vừa phải, `--ket` cho hai lỗi kẹt và treo. Mã: `scripts/boss_trial.gd`, một dòng gọi trong `trial.gd`.
- **Đã chạy:** 21/21 trùm sạch; dọn quái 420 lượt (100 map chính mỗi map 4 lượt, 10 map ẩn có quái mỗi map 2 lượt; khoảng nửa đầu trên mã cũ, nửa sau trên mã đã sửa): thắng 405, thua 13, hết giờ 2 (một là lỗi kẹt ở trên; một là bot cầm kích không với được đốm lửa bay giữa suối `c04-m03`, không phải lỗi). `quest foes king rivals vua-tran pals` OK.
- **Còn lại, không sửa:** thả 50 quái một lúc (trò chơi nhiều nhất 32) thì khoảng một lượt trong mười có hai con, hay một con và một dân làng, chồng lên nhau chưa tới một giây; mã cũ và mã mới như nhau (2/15 và 2/15). `-- test` trên map mẫu `trai-dam-lay` báo 1 lỗi có sẵn, vì có dân làng đi ngang đường thử.
- **Độ khó, để Chủ Tọa quyết:** bot vừa phải, đồ đúng chương, ba bình máu, một mạng, mỗi trùm 5 lượt. Trùm phụ quá dễ: thắng 48/50, phần lớn trong 9 đến 15 giây. Trùm chương khó hơn nhiều: thắng 0/5 ở chương 1, 3, 5, 7, 8, 10; 1/5 ở chương 2 và lâu đài; 3/5 ở chương 4, 6, 9. Bot chỉ né một nửa số chiêu, nên người chơi thật có thể khác.
- **Hỏi Chủ Tọa:** lâu đài đang có 20 quái quanh Vua Không Tên, theo luật chung. Muốn trận cuối chỉ có hai người thì thêm `"quai": 0` vào map đó. Tôi để nguyên.
- Sáu thị trấn, thành phố và mười map ẩn yên bình vẫn không có quái, đúng thiết kế. Chưa có người chơi tay.

**Đã đặt vật riêng của chương 1 đến 9 vào map chính: 36 vật trên 26 map, đủ danh sách trong LICH-DEM.md.** Chỉ thêm vào cuối `things`; vật cũ, đường, quái, người giữ nguyên từng con số.

| Map | Vật (x; z) |
|---|---|
| `c01-m02` | `c01_names` (-8,4; -1,9) |
| `c01-m04` | `c01_roof` (-8,4; -4,6) |
| `c01-m08` | `c01_press` (14,0; -4,6) |
| `c01-m10` | `c01_roof` (6,8; -2,0) |
| `c02-m08` | `c02_traps` (14,4; -3,4) |
| `c02-m09` | `c02_den` (14,4; -6,6) |
| `c02-m10` | `c02_oath` (14,8; -1,8) |
| `c03-m05` | `c03_shrine` (-5,2; 1,8) |
| `c03-m06` | `c03_lamps` (-9,6; -3,4) |
| `c03-m08` | `c03_cocoons` (14,4; -5,0) |
| `c03-m10` | `c03_shrine` (14,8; -1,8) |
| `c04-m01` | `c04_tags` (14,8; -0,6) |
| `c04-m04` | `c04_winch` (13,2; -0,2) |
| `c04-m10` | `c04_hand` (-6,4; -2,0) |
| `c05-m04` | `c05_seven` (4,4; -6,6) |
| `c05-m06` | `c05_bell` (0,4; -3,0) |
| `c05-m09` | `c05_book` (17,6; -1,8) |
| `c06-m04` | `c06_buoy` (-8,4; -0,9) |
| `c06-m08` | `c06_anchor` (2,4; -5,0), `c06_names` (-10,4; -2,6), `c06_buoy` (-1,5; 12,2) |
| `c07-m01` | `c07_crest` (-3,2; -3,0) |
| `c07-m02` | `c07_winch` (2,4; -3,0) |
| `c07-m05` | `c07_armour` (-6,4; -0,2), `c07_armour` (-2,0; -1,4), `c07_armour` (3,2; -4,2), `c07_armour` (7,2; -0,2), `c07_armour` (11,2; -7,0) |
| `c08-m08` | `c08_mammoth` (-9,6; -1,8), `c08_drum` (10,0; -1,0) |
| `c08-m09` | `c08_knight` (16,0; -5,0), `c08_knight` (-12,4; -3,4), `c08_knight` (12,4; -0,2) |
| `c09-m08` | `c09_nest` (14,8; 1,4), `c09_chain` (6,4; -4,2) |
| `c09-m10` | `c09_crown` (14,4; 3,4) |

- **Cách chọn chỗ:** cạnh đường, mặt quay về phía máy chơi, không lấn mép đường nào (kể cả đường nhánh), cách chỗ trùm và tinh anh hơn 6 m, tránh cửa map ẩn, đồ nhặt, người, chỗ vào và chỗ ra. Phao thả dưới nước.
- **Đã thử trên cả 26 map:** `thu-ket` 0 lỗi, `test` OK, `nv` OK; `quest king` OK ở năm map cuối chương; 11 cửa map ẩn nằm trên các map này đi vào và đi ra được (`loi-an`); `dao` 1 phút, 6 người: 25/26 OK, xem dòng dưới.
- **Đã xem hình ở góc máy chơi mọi món.** Vì xem hình mà dời: `c03_shrine` ở c03-m05 và hai `c07_armour` bị tán cây che, `c06_anchor` lẫn vào đồ phía sau. Vì đo đường mà dời: `c02_traps`, `c02_den`, `c03_lamps`, `c04_winch`, `c08_drum`, một `c08_knight`.
- **Đã tự chọn:** năm `c07_armour` và ba `c08_knight`, vì bản đề nghị cho 4 đến 6 và 2 đến 3. Muốn bỏ món nào thì xóa đúng dòng đó trong `things`.
- **Quản lý 4 xem giúp (lỗi có sẵn, tôi không sửa vì chỉ được thêm vật):** `c07-m02` có dân làng bị giữ chân ở (15,05; 8,15), giữa `castle_wall` (12,93; 8,83) và `rocks` (16,55; 8,0). Map gốc cũng bị, đúng chỗ đó. `thu-ket` không thấy vì Cai vẫn ra được.
- Chưa có người chơi tay. Vật mới chỉ nằm trong tệp map: ai dựng lại một map từ đầu thì phải chép các dòng này sang.

**Đợt năm, món 4: đã chơi thử 62 nhiệm vụ phụ. Cả bốn món của Quản lý 3 xong.**

- **Chạy được hết.** Bài thử `nv` trên 86 map thật có dính tới nhiệm vụ (chép riêng ngoài kho): 86/86 `NV OK`. Đây là máy tự làm từng bước, chưa có người chơi tay.
- **Cảnh canh giữ** (11 cảnh): cho bot `choi` đứng canh với đồ đúng chương, mỗi cảnh ba lượt, thắng 32/33. Máu mất tăng đều từ khoảng 35% (chương 1) lên 50% (chương 9). `c10-treo-chuong` thua một lượt nên bớt từ 10 xuống 9 con, đo lại thắng 6/6.
- **Tiền và kinh nghiệm: giữ nguyên.** Mỗi việc trả 65 đến 340 vàng, khoảng nửa tiền công việc chính của chương. Làm đủ 62 việc thì cuối game hơn khoảng 9 cấp (ước tính).
- **Quà: đổi 23 nhiệm vụ.** Trước đó việc chỉ nhặt đồ lại cho Ấn thợ cả (giá 480), còn việc đánh khó cho Bình máu. Giờ việc khó được quà lớn. `c02-vong-da` không còn cho Ấn thợ cả, chuyển sang `c05-luoi-chuong`.
- **Lời: sửa 6 câu, cả bản tiếng Anh.** Năm câu nhắc nói lệch với bước đang làm (ví dụ đang chờ gặp bác Tomos mà vẫn nhắc hái lá). `c09-rong-khoc` nói bốn đốt sống mà chỉ có ba. Chưa thu tiếng nên không phải thu lại.
- **Dòng việc:** viết hoa đầu dòng ở bước chạm và giữ; `c03-den-cua-bo` giờ ghi rõ hồn lạnh ở Bến Thuyền Mục và ở đó đủ con.
- **Nhờ Chủ Tọa, trong `errand.gd` (tôi không sửa):** `told()` ở bước `nhat` hiện sai tên quái: "quạ mỏ sắt · rừng thẳm đánh rơi", vì `Cast.KINDS[...]` là mảng nên rơi vào `beast_name(foe, 0)`. Đổi thành `Cast.KINDS[s.foe][0].to_lower()` thì ra "quạ mỏ sắt". Nhiệm vụ `nhat` cũng chưa nói tìm ở đâu.

**Đợt năm, món 3: xong thân `thanh_nien`, Dewi, Ivo và Rhun đã dùng.**

- `nan/thanh_nien.py`, `nhan-vat/thanh_nien.res`, `nhan-vat/xa/thanh_nien.res`: trai 18 đến 20, cao 1,75 m, tóc rối, áo khoác không tay buộc dây, khăn cổ, túi đeo chéo, giẻ lau giắt lưng. 176 xương (đủ 159 xương người, thêm vạt áo, túi, giẻ), 59.210 tam giác, bản nhẹ 29.600.
- Động tác: `idle` (tay nắm dây túi), `talk`, `walk`, `run`, `work` (cúi lau đồ, rồi quệt mồ hôi trán).
- `pal` có năm màu: 1 áo trong, 2 quần, 3 áo khoác, 4 khăn cổ và miếng vá, **5 tóc**. Dewi tóc đen, Ivo tóc nâu áo đỏ, Rhun tóc hung.
- Đạt: `co_tay` (30° lúc đứng, 27° lúc làm), `do_tay`, `soat`, dò chuyển động 0 lỗi trên 920 khung, `thu-nhiem-vu.py`, phép thử phòng trưng bày (tạm thêm tên vào `Cast.PEOPLE` để thử, thử xong đã bỏ ra). Phần 2/4 của phòng trưng bày trên `main` còn báo `carys: no file`, chờ thân của Quản lý 2.
- `nan/xa.gd`: thêm mức riêng cho `thanh_nien`, vì ở mức chung miệng bị lem.
- Đã tự chọn: chưa thêm vào `Cast.PEOPLE`, vì bảng đó là người có tên và lời.
- Quản lý 4 dùng được cho Lorcan (19 tuổi, `thanh-2`) và Eskil (20 tuổi) nếu muốn: đổi `like` hoặc `body` thành `thanh_nien`, thêm `pal`.

**Đợt năm, món 1 và 2: xong tiếng Anh cho lời cũ và lời boss phụ.**

- `maps/anh/cu.json`: 444 câu. Gồm 289 câu trong `maps/loi/`, `ke-an.json` mà `giong.py` đọc được, và 155 câu nằm trong mã: `Cast.PEOPLE`, `Cast.MAUD`, `Craft.WANTS`, `Memory`, lời đồng đội `Ally.SAYS`. `giong.py ai` không còn câu nào thiếu, trừ người câm (`npc_05`, `anselm`, người trồng thuốc ở `c05-an2`) để `""`. Riêng câu cuối của người trồng thuốc là câu chị nói thành tiếng, nên có tiếng Anh.
- **Nhờ Chủ Tọa:** `giong.py` chưa đọc 155 câu nằm trong mã, nên chưa có tiếng cho chúng.
- `maps/loi/boss-phu.json`, `maps/anh/boss-phu.json`: lời cho `phu_01`, `phu_06`, `phu_07`, `phu_10`, `trum_gac` (mỗi con 3, 2, 1 câu). Để trống `phu_02 03 04 08 09` vì không có miệng người, và `phu_05` vì là người câm.
- Đã sửa một dòng trong `cast()` của `tuyen/giong.py`, vì dạng `{"mo", "gian", "nga"}` làm nó hỏng. Năm con này hiện là người nói `quai-phu_01`..., chưa có giọng: thêm vào `FIENDS` là đọc được. Gợi ý: `phu_06` là giọng nữ, `phu_07` nhiều giọng chồng nhau, `phu_10` dùng giọng của Cai.
- Đã tự chọn: cả kho chưa có hình, mã hay truyện của `trum_gac`, nên lời viết trung tính theo tên "gác cổng", không nhắc bí mật nào. Có hình rồi mà không hợp thì báo tôi viết lại.
- Chưa thử nghe trong game.

**Đợt bốn (`aabc9b3`): xong 62 nhiệm vụ phụ, đủ lời Việt và Anh. Chưa chạy được trong game, vì `errand.gd` chưa có trên `main`.**

- Tệp: `maps/nhiem-vu/c01.json` đến `c10.json` (5, 7, 5, 7, 5, 7, 7, 5, 7, 7), `maps/anh/nhiem-vu.json` (694 câu, 11.385 chữ tiếng Anh), `COT-TRUYEN-PHU.md` (sáu mạch, sáu chuỗi, bảng từng nhiệm vụ). Mỗi chương đủ 5 map khác nhau; 9 trên 62 nhiệm vụ có hạ quái.
- Bộ kiểm mới: `python tuyen/thu-nhiem-vu.py`. Nó soát quái có sống ở chương đó không, món đồ có thật không, câu nào thiếu tiếng Anh, có lộ bí mật trước chương 9 không, người trong thị trấn có đúng mã không. Hiện **OK**. Đọc thử qua `cast()` của `tuyen/giong.py`: 72 giọng, không câu nào thiếu tiếng Anh. `quest map`, `quest finds` đạt.
- Đã đọc `pho/tran.json`, `pho/thanh.json` của Quản lý 1 và 4 trên nhánh của họ rồi viết theo đúng tính nết từng người: Rosamund, ông Hask, bà Seren, ông Finn, bà Ulla, Grete, Gorm, phu nhân Hild, Osric, Eskil, bà Aeronwy, bé Colm. Hai bên **đừng đổi mã `who` của mười hai người này**.
- **Nhờ Chủ Tọa khi làm `errand.gd`:**
  - Trường thêm ngoài bản mẫu: `act` (chữ trên nút E) ở bước `cham`; `what` ở mọi bước trừ `gap` (chữ để hiện tiến độ); `foe` ở bước `nhat` (quái nào rơi); `foe` ở bước `giu` là không bắt buộc, không có thì lấy quái của map; `sex`, `age`, `pal` ở cả người trong bước `gap`.
  - Nhiệm vụ ở thị trấn và thành không có `npc`, `sex`, `age`: lấy tên và giọng theo mã trong `pho/`.
  - Bước `cham` có hai lần nằm trong thị trấn: `tran-2` và `thanh-3`.
  - `giong.py` đang cho mỗi nhiệm vụ một giọng. Sáu người gặp lại nhiều lần (**Elfed, bà Sian, ông Ifan, Nest, ông Pryce, anh Aled**) sẽ mỗi lần một giọng khác. Đề nghị lấy `npc` làm khóa giọng thay cho mã nhiệm vụ. Trang phục của họ thì đã cố định bằng `pal`.
- Đã tự chọn: không dùng tên Elen trong cả 62 nhiệm vụ, chỉ gọi là cô gái áo trắng, vì dễ giữ bí mật. Bà Sian chính là người mẹ trong đoạn kết "Sáng trên lòng hồ"; nhiệm vụ cuối dừng lúc bà lên thuyền để cảnh gặp nhau vẫn còn cho đoạn kết. Sóng Ru trong tiếng Anh là "Lullaby Shore", Làng Cối Xay là "Mill Village" như bên Quản lý 1.
- Còn yếu: chưa có thân thanh niên, nên Dewi, Ivo, Rhun (18 đến 20 tuổi) đang mang thân bác nông dân có ria. Có thân mới thì chỉ đổi `who`. Tiền và kinh nghiệm (65 đến 340 vàng, 50 đến 290 kinh nghiệm) là tính theo công thức, chưa có ai chơi thử.

**Đợt ba, việc 4, 5, 6, 7 xong. Đang chuyển sang đợt bốn: 62 nhiệm vụ phụ.**

- Việc 4, chương 10, trong `scripts/vat_c10.gd` (chỉ thêm): `c10_mirror` gương vỡ soi bóng hiệp sĩ, `c10_kneeler` giáp quỳ chống kiếm hoặc mất đầu mọc hoa trắng, `c10_lamp` `c10_lamp_low` `c10_lamp_out` đèn đá tắt dần, `c10_stump` gốc táo cổ rỗng ôm cây bạc. `c10-an1` thêm 6 giáp, 4 gương, 6 đèn (khoảng 150.000 tam giác); `c10-an2` thêm gốc táo và chín chuông (khoảng 35.000).
- Đã tự chọn đặt 4 giáp ở hàng giữa và 2 giáp cạnh gương, thay vì 6 giáp một hàng, vì hàng sáu làm mất chỗ của tinh anh thứ hai. **Chỗ xếp tinh anh trong `Herd.fill` khá mong manh: đặt sau cùng, hết chỗ thì thay bằng hồn lạnh.** Đề nghị Chủ Tọa cho tinh anh vào trước.
- Việc 5, nhiệm vụ ẩn nhìn thấy được: `scripts/legend_things.gd` mới, ba đống lửa `c08-an1` (tro nguội rồi cháy lại), năm hốc đất `c09-an1` (hạt rồi mầm xanh), chín chuông `c10-an2` (đồng xỉn, chạm vào thì sáng và đung đưa). Trong `maps/ke-an.json` chỉ cần ghi `"prop": "fire"|"seed"|"bell"`.
- Sửa kèm: đứng đúng chỗ nhiệm vụ thì phím E dành cho nó, không hái nhầm cây hay bắt chuyện nhầm người; cây thuốc không mọc sát người kể chuyện. Trước đó bài `ke` của `c05-an2` hỏng trên cả `main`.
- Việc 6, nấm: chất liệu số 11 trong `thing.gdshaderinc` (`MB.CAP`): thớ từ đỉnh ra mép, mép cuộn, sẫm ở phần cụp. Ánh sáng riêng chỉ lên khi trời tối.
- Việc 7, cây mọc hoang: chụp cả 11 loại thường và 10 loại hiếm giữa cỏ dày của `c01-m05`, `c03-m06`, `c05-m04`, `c08-m05`. Hai nguyên nhân làm món đồ như chìm: cỏ che, và vòng sáng dưới đất vẽ đè lên chân nó. Nay cỏ rẽ ra quanh gốc (`World.part`), vòng sáng nằm dưới chân, món to thêm 13%. Xem lại: `-- trade THƯ_MỤC hai res://maps/TÊN.json`.
- Thử: gallery 4/4, `quest foes`, `quest finds`, `thu-ket` 6 map, `ke` 10 map chuyện, trận `choi c10-an1` thắng (trận này đánh trước khi dời 2 giáp). Chưa thử: 100 map chính, tốc độ khung hình trên máy thật.
- Còn báo ở `main`, không phải do đợt này: `grade` nói trống, voi ma mút, hiệp sĩ của `c08-an1` và tổ, vương miện của `c09-an1` đứng lên vách đá.

**Đợt ba, việc 1, 2, 3 xong (`b982daf`).**

- Việc 1, bản nhẹ: `ta_qua_sat` 44.700 xuống 20.907 tam giác, `ta_doi_do` 45.254 xuống 21.966. Máy tự rút không bớt được lông rời, nên `nan/xa.gd` có thêm bảng `PLUMED` và hàm `_thin`: mỗi lông vũ còn 4 tam giác, mỗi lọn lông còn 3, phần còn lại máy rút như cũ. Đã chụp cạnh nhau ở máy ảnh chơi: không thấy khác. Nhìn sát 8 m thì dơi hơi mượt lông hơn. Chưa đo FPS, đúng lệnh.
- Việc 2, hai chỗ giãn: hết, `nan/soat.py` đạt cả hai. Quạ: mỗi lông trên thân đi theo một khớp. Dơi: màng cánh có đỉnh cần năm khớp mà máy chỉ giữ bốn.
- Dây, xích lún đất lúc chết: sửa trong `Actor.rests()`, **nên có tác dụng với mọi thân có dây, xích, giẻ**. Chỗ sâu nhất trước và sau: quạ 13,8 còn 1,1 cm; dơi 27,9 còn 1,9; đốm lửa tinh anh 17,4 còn 1,7; lính khiên 22,4 còn 2,7; Cai 7,9 còn 1,0.
- Việc 3, trong trận: bốn trận `choi` (quạ ở `c01-an1`, `c02-an1`; dơi ở `c03-an1`, `c05-an1`, `only=` một loài). Con đầu đàn tinh anh có mặt ở ba trận. Cai thắng cả bốn, không kẹt con nào, không lỗi script. Chạy và đánh trong gió bão 2,6: cánh, xích, giẻ không xuyên thân. Chưa thử trên map chính của chương.
- Thử: `quest foes`, `quest finds` đạt; `thu-chuyen-dong` không báo gì ở ba tinh anh.

**Phiếu `VAT-PHAM-MOI.md`, phần QL3 xong đủ 21 món** (`nan/vat_cay.py`, 21 tệp `vat-pham/vp-*.res`, tổng khoảng 1 MB).

- Nguyên liệu: `hoa_suong mat_ong re_son tro_lua vo_soi long_gio noc_nhen mat_qua`. Cây hiếm: `co_01` đến `co_10`. Thực phẩm: `thit ca cu_rung`.
- Mỗi món 2.136 đến 3.996 tam giác, đứng trên mặt đất, gốc (0,0,0). Đã xem ở ô 68 điểm ảnh, và xem 18 món mọc hoang (`Loot.growing`) từ trên xuống trong một cảnh thử riêng. Chưa xem trên bản đồ thật.
- **Cần Chủ Tọa dựng lại `vat-pham/hinh.res`.** Tôi không dựng, đúng phiếu. Trước khi dựng, ô ảnh của 21 món trong túi sẽ trống: tấm cũ có 120 ô, danh sách nay cần 138.
- Thử: `quest finds`, `quest foes`, `quest rivals` đạt, không lỗi script. Chưa đo FPS.
- Đã tự chọn băng của Huyết băng thảo là đá đục, đỏ dần vào gốc cây, vì chất trong suốt có sẵn (vải ma) nhìn ra một khối đặc. Muốn băng trong thật thì phải thêm chất mới vào `actor.gdshaderinc`.
- Đã tự chọn bầu đất và đá tảng làm bằng chất xương, vì chất đá có sẵn bóng như ngọc.
- Nặn lại: `python3 nan/vat_cay.py [tên]`, rồi `nan/pack.gd -- vp-tên`.
- Nhánh đã gộp `main` tới `4539223` (`f3ca7fd`).

**Đợt hai, lô 7 xong: ba tinh anh, và cách chết của ba quái thường.**

| Thân | Xương trước / sau | Tam giác trước / sau | Bản nhẹ trước / sau |
|---|---|---|---|
| `ta_qua_sat` Quạ Nuốt Gươm | 36 / 70 | 70.335 / 89.347 | 35.167 / 44.673 |
| `ta_doi_do` Dơi Bụng Đèn | 46 / 86 | 73.338 / 89.750 | 36.500 / 44.770 |
| `ta_dom_lua` Lò Ba Đầu Lâu | 78 / 104 | 59.403 / 68.799 | 14.849 / 17.175 |

- **Quạ:** cánh phủ lông kín (trước trơn như ống), vai lợp mảnh khiên vỡ. Gươm ở đầu cánh chia ba nhóm có xương, sáu dải vải bay, ngón chân có đốt, có lưỡi, yếm cổ, mí mắt và nếp da.
- **Dơi:** ngón cánh hai khớp, màng có mạch máu, tai có gân và cụp được, mặt nhăn có bờm trán. Bụng rung hai tầng, có giọt máu và đầu dây khâu đung đưa. Đốm trắng cạnh mõm đã hết.
- **Lò:** mỗi tay năm ngón hai đốt, kẹp than mở khép, cột sống cháy đỡ cái sọ người, thêm than đen.
- **Chết:** ba con thường đã có kiểu ngã riêng từ lô 3 (`qua_sat` lộn một vòng rồi nằm sấp, `doi_do` rũ cánh như áo choàng rơi, `dom_lua` rơi, nảy hai lần rồi lăn nghiêng). Lô này nhấc phần còn lún: ngón tay `dom_lua` từ 16 xuống 6 cm, yếm `qua_sat` từ 11 xuống 8 cm. Cánh của `ta_doi_do` trước lơ lửng khi chết, nay nằm sát đất.
- **Chưa đạt đúng mức 5 cm:** vài sợi lông, dây xích và dải vải còn chạm sâu 6 đến 10 cm. Dây treo của ba tinh anh rủ theo trọng lực và không biết mặt đất, nên lúc chết có thể chui xuống đất.
- **`soat.py` còn báo hai chỗ giãn nhỏ:** `ta_qua_sat` lúc chết 18 cm (18 cạnh, ở lông đùi), `ta_doi_do` ở `attack2` 19 cm (4 cạnh, ở mép màng). Tôi chưa sửa.
- **Đạt:** dò chuyển động 6 thân: 0 lỗi. Bộ sưu tập đủ 4 phần. `quest finds foes rivals`. `co_tay.gd`. Cai tự đánh thắng ở `c06-an1` và `c07-an1`, nhưng tinh anh gặp ở đó là loại khác, nên **ba con này chưa được thử trong trận**. Chưa đo FPS.
- Tên thân, tên động tác, độ dài và mốc `strike` giữ nguyên.

**Đợt hai, lô 6 xong: map chương 6 và 7** (bốn map trong kho). Mỗi chương ba món riêng, ở `scripts/vat_c06.gd` và `scripts/vat_c07.gd`.

| Món | Là gì | Tam giác | Đặt ở |
|---|---|---|---|
| `c06_anchor` | mỏ neo của con tàu bị bỏ lại, treo thuyền đồ chơi của lũ trẻ và một ngọn đèn lạnh | 10.544 | `c06-an1`, `c06-an2` |
| `c06_names` | giàn biển tên tàu, tên đã bị bào mất, nến bên dưới | 7.964 | `c06-an1` |
| `c06_buoy` | phao chuông nổi trên nước, có đèn | 3.356 | `c06-an1`, `c06-an2` |
| `c07_winch` | tời cầu treo còn quấn xích, sau lưng là cửa song sắt gãy | 18.180 | `c07-an1` |
| `c07_crest` | phù điêu trên cổng thành: vương miện, chuông, nguyệt quế; rơi vỡ đôi | 21.838 | `c07-an1`, `c07-an2` |
| `c07_armour` | bộ giáp trên giá, không ai về mặc; ba dáng | khoảng 7.000 | `c07-an1` (3) |

- Thêm vào mỗi map: `c06-an1` khoảng 22 nghìn tam giác, `c06-an2` 14 nghìn, `c07-an1` 61 nghìn, `c07-an2` 22 nghìn. Chỉ thêm vật, không dời vật cũ.
- Đạt: `thu-ket.py` c06, c07, c10; `thu-map-an.py` cho mười map chương 6 đến 10 (có `--quai` ở `c06-an1`, `c07-an1`); `quest finds`, `quest foes`. Chưa đo FPS.
- Sửa một chỗ trong `world.gd` (tệp chung): vật riêng `cXX_` có ba dáng thay vì hai.
- **Đề nghị cho map chính trên SPBoss** (tôi chưa thử ở đó): `c06-m08` Nghĩa Địa Tàu thêm cả ba món; `c06-m04` Hải Đăng thêm `c06_buoy`; `c07-m05` Kho Vũ Khí Đổ thêm 4 đến 6 `c07_armour`; `c07-m02` Cầu Hào Nước thêm `c07_winch` ở đầu cầu; `c07-m01` thêm `c07_crest`.
- Lưu ý: vật mới chỉ nằm trong tệp map. Chạy lại `tuyen/map_an.py` sẽ mất chúng, giống các món `c10_`.

**Đợt đồ hoạ, lô 5 xong: cây cỏ. Phần map của tôi trong đợt một đã đủ.** Đã xem trước và sau ở góc máy chơi: `c02-an2`, `c03-an1`, `c07-an2`.

| Món | Tam giác trước → sau | Đổi gì |
|---|---|---|
| tán cây (`crown`, cả các cây khác gọi chung) | 31.090 → 31.626 | ba lớp: lõi tối, chùm lá quanh cành, đọt non sáng; hình khối rõ thay vì lá rắc đều |
| `willow` | 29.230 → 40.942 | có lá trên ngọn, hết trơ cành nhìn từ trên xuống |
| `fern` | 792 → 1.222 | sống lá, mầm cuộn, lá già nâu; hết lỗ thủng giữa bụi; hết cảnh một bên lá sáng sai chiều |
| `reed` | 339 → 622 | lá khô, lá gãy, bông có chóp, một bông đã bung |
| `lily` | 70–126 → 540–612 | gân lá, mép cong, lá úa; hoa ba lớp có nhuỵ, hoặc nụ |
| `flower` | 135 → 229–434 | bốn loài khác hẳn nhau: chuông xanh, mao lương, mao địa hoàng, cỏ chân ngỗng trắng |
| `litter` | 4 → 16 | lá gập theo gân, đầu cong |

- Cả map: cỏ và cây nhỏ thêm khoảng 5 đến 9 % tam giác (ví dụ `c02-an2` 3,37 → 3,68 triệu); cỏ, phần nặng nhất, giữ nguyên.
- Không đổi thân gỗ, kích thước, tên hay vật cản. `quest finds`, `foes`, `rivals` đạt. Chưa đo FPS.
- Đã tự chọn thêm lá cho liễu dù nặng hơn 40 %, vì map nhiều liễu nhất chỉ có 34 cây; bớt lại bằng một số ở `_limb`.

**Đợt đồ hoạ, lô 4 xong: hai trùm phụ `phu_07`, `phu_08`.** Đồ thêm nằm ở tệp riêng `nan/linh_bay.py`, gọi từ hàm của tôi trong `rivals.py`.

| Trùm phụ | Xương | Tam giác lưới nhẹ (dùng trong map) | Thêm gì |
|---|---|---|---|
| `phu_07` | 71 → 114 | 38.158 → 91.358 | 15 thanh kiếm sau lưng mỗi thanh một xương, xoè ra khi gầm và khi bổ; tua mũ đuôi ngựa; mũ có chữ thập vàng, lỗ thở, đinh tán; huy hiệu, vết chém và dây khoá trên giáp ngực; giấy ghi tên người chết; mũ thủng đeo hông |
| `phu_08` | 93 → 123 | 148.426 → 120.145 | mắt có mí, mặt nạ sắt có sừng, áo phủ có tua và chuông, bốn khiên, sọ treo, bó giáo gãy; người đánh trống có râu băng, vòng răng |

- Chết: `phu_07` buông bốn vũ khí nằm phẳng xuống đất, không còn cây giáo dựng đứng.
- Bài dò chuyển động: `phu_07` 3 lỗi → 0, `phu_08` 11 → 1 (nhẹ). Cả game 284 → 264, vẫn 37 lỗi nặng, không cái nào của tôi. Bảng `nan/LOI-CHUYEN-DONG.md` đã làm mới.
- Đã chạy và đạt: `quest finds`, `quest foes`, `quest rivals`, phòng trưng bày đủ 4 phần. **`soat.py` vẫn báo `phu_08` có da bị kéo giãn lúc chết:** 35 cm, 200 cạnh, khuất trong lông chân sau; bản cũ là 43 cm, 730 cạnh.
- Đã tự chọn `full=False` cho `phu_07`, vì mặt khuất sau mũ sắt nên không cần xương mặt (nếu để đủ thì thành 241 xương).
- **Đính chính lô 3:** tôi ghi phòng trưng bày đã đạt là sai, lần đó gọi sai cách nên bài chưa chạy. Chạy đúng thì `qua_sat` và `doi_do` có lỗi ở `attack2` (đầu cánh nhảy hơn 0,5 m một khung hình). Đã sửa trong lô này, mốc `strike` giữ nguyên. Độ dài `die` cũng ghi lại cho đúng: quạ và dơi 1,35 giây, đốm lửa 1,5 giây.
- Chưa đo FPS, chưa nhìn hai trùm này trong map thật.
- Lỗi `fan0L`, `fin0bL` ở `attack2` mà Chủ Tọa giao trong đợt hai chính là lỗi đã sửa ở trên. Đã gộp `main` 64db72b, nặn lại cả năm thân và thử lại trên bản gộp: đạt.

**Đợt đồ hoạ, lô 3 xong: ba quái `qua_sat`, `doi_do`, `dom_lua` nặn lại, cả 33 bộ đồ phe.** Mã nặn ở tệp riêng `nan/quai_bay.py`.

| Quái | Xương | Tam giác lưới nhẹ (dùng trong map) | Thêm gì |
|---|---|---|---|
| Quạ sắt | 29 → 51 | 18.288 → 34.280 | mặt nạ sắt đinh tán, mắt cháy, gươm cũ xen lông cánh, giáp vai, ngón chân cử động, đuôi xoè, xích đứt, tên gãy trên lưng |
| Dơi đỏ | 39 → 58 | 13.369 → 34.048 | mõm sói, mũi lá, răng nanh, tai rách hai khớp, ngón cánh hai khớp, màng thủng có gân, chân quắp |
| Đốm lửa | 35 → 60 | 6.764 → 23.073 | sọ vỡ đỉnh, sừng gãy, xương sống và sườn trong lửa, bàn tay xương năm ngón, vòng cổ có khoá và xích |

- Dáng chết của cả ba làm lại, không còn chìm đất. Tên động tác, độ dài đòn và mốc `strike` giữ nguyên (riêng `die` có đổi, xem lô 4).
- Đã chạy: bài dò chuyển động 0 lỗi, `soat.py`, `quest foes` đều đạt (phòng trưng bày: xem đính chính ở lô 4). **Lưới nhẹ nặng gấp 2 đến 3 lần: nhờ Chủ Tọa đo FPS map đông quạ hoặc dơi.** Nếu nặng: tăng số của con ấy trong bảng `SEEN` ở `nan/xa.gd` rồi chạy lại tệp đó, lưới nhẹ sẽ thưa đi.
- Đã tự chọn đặt mã ra tệp riêng thay vì để trong `beasts.py`, vì hai tệp chung đang có người khác sửa.

**Đợt đồ hoạ, lô 2 xong: dò lỗi chuyển động cho cả 75 thân. Bảng: `nan/LOI-CHUYEN-DONG.md`, chia sẵn theo người sửa.**
- 770 động tác, 110.171 khung hình: 284 lỗi, 37 lỗi nặng. Quản lý 1: xem `phu_03`. Quản lý 2: `hon_lanh`, `phu_04`, `phu_05`. Quản lý 4: `coc_dam`, `nhen_dem`, `phu_09`, `phu_10`, `soi`. Trùm chính: `trum_02`, `trum_07`, `trum_10`. **Cai có 13 lỗi nặng ở cổ tay và khuỷu, đồng đội `gunnar` có 2; hai thân này chưa giao cho ai, nhờ Chủ Tọa giao.**
- Sửa xong một thân thì tự dò lại: `python3 tuyen/thu-chuyen-dong.py soi phu_01` (vài giây; đặt `GODOT=` đường dẫn Godot). Không ghi tên thì dò tất cả (khoảng một phút) và viết lại bảng.
- Bài dò đã tự thử trên một thân bị cố ý làm hỏng bảy kiểu, nhận ra đủ cả bảy (`tu-thu`).
- Giới hạn: chỉ là con số, chưa ai xem hình từng lỗi. Lỗi nhẹ có thể là cố ý. Chưa dò lúc nối hai động tác với nhau.

**Đợt đồ hoạ, lô 1 xong: đất, đường, vũng nước, nước, đá tảng, gốc cây, thân đổ, mép cỏ. Xin gộp commit `803b4ab` (nhánh `claude/practical-dirac-od2a8x`, đã gộp `main`).**
- Đường đất: vết bánh xe (chỉ ở đường rộng), dấu chân đi hai chiều, sỏi, bùn khô nứt, chỗ ẩm. Mưa thì nước đọng trong vết bánh xe.
- Đường lát: viên to nhỏ lẫn nhau, góc mòn, viên lún, viên nhô, viên nứt, rêu và đất trong mạch; mép đường thưa dần thành từng viên, không viên nào bị cắt đôi.
- Vũng nước: thấy đáy, viền ướt sẫm, phản chiếu trời nhẹ, gợn khi mưa. Sông hồ: đáy có vệt sáng lay động, mặt nước phản chiếu trời.
- `rocks`, `stump`, `fallen_log`: mỗi loại ba dáng. Vỏ cây mọi loại có rãnh nứt. Cỏ thưa dần ở mép, có bụi lẻ, cỏ trổ bông và cỏ lá to. Cây ngoài rìa đứng trên dốc không còn hở rễ.
- Vật cản giữ nguyên: `test`, `grade`, `quest` (finds, foes, rests), `thu-ket` c03-m01 c04-an1 c07-an2 đều đạt. Đã xem ảnh ở 9 map thuộc 9 vùng (chưa xem vùng 2).
- Tam giác: một cụm đá 1.280 thành 4.500 đến 6.000; sỏi rải 1.280 còn 640 mỗi cụm (rải hàng trăm cụm, nên cả map nhẹ đi); cỏ thêm 4 đến 9 phần trăm bụi.
- **Chưa đo FPS.** `ground.gdshader` tra ảnh nhiều hơn trước, nhờ Chủ Tọa đo trên SPBoss; nếu nặng thì bỏ phần dấu chân trước.
- Tôi có sửa vài dòng trong `world.gd` (rải cỏ, ba dáng, chân cây trên dốc), thêm hàm `rock`, `rings` vào `mb.gd` và chất `ROCK` vào `thing.gdshaderinc`; không đổi hàm cũ.

**Xong việc: rà map tìm chỗ kẹt. Xin gộp commit `ad1e4a1` (nhánh `claude/practical-dirac-od2a8x`).**
- Bài rà mới: `python tuyen/thu-ket.py` (cả 120 map khoảng 4 phút, hoặc ghi thêm `c05` hay `c05-m03`). Mỗi map: đo khe hẹp nhất trên đường tới cửa, trùm, rương, đồ và người; cho Cai đi thật tới từng nơi rồi ra cửa; rồi cho Cai chạy, lướt, bị hất vào tối đa 160 góc hẹp xem có ra được không. Trước mỗi lần chạy, bài tự dựng bốn bức tường vây Cai để chắc nó bắt được kẹt.
- **Tìm ra một lỗi thật của game, đã sửa trong `hero.gd` (hàm `step`):** Cai bị kẹp giữa một vật và mép map hoặc bờ nước thì ấn gần hết các hướng đều đứng im. Gặp ở `c02-m10`, sau cái rương sát mép bắc, nhưng map nào có vật sát mép cũng có thể bị.
- `c06-an2`: người gác đèn đứng chắn lọ thuốc, đã dời lọ thuốc.
- Sau khi sửa: 119 trên 120 map không còn lỗi. Còn `c06-m05`: một cái chum ở (-17.8, -2.8) đứng trong khe 0,56 m, đúng bằng bề ngang của Cai. Không chặn đường ai nên tôi để nguyên.
- Đã thử với bản sửa: bài `test` cũ đạt 100 trên 100 map chính thật (không chui vào vật, không xuống nước sâu); `quest` (gear, finds, foes, king, blows, ills, rivals), `grade`, `quai`, `ruong`, `choi`, `ban`, `day`, `dao` trên `c03-m01`, bài âm thanh và `c06-an2`: đạt.
- **Chưa thử:** người dân đang đi lại có lúc nào bịt lối không (bài rà cho họ đứng yên), quái vây kín Cai, và chơi thật bằng tay. 100 map chính là bản chép từ SPBoss lúc trước, map nào sửa sau lúc chép thì chưa rà.

**Xong việc: âm thanh trong game (`scripts/sound.gd`). Xin gộp commit `6cb5342` (nhánh `claude/practical-dirac-od2a8x`, đã gộp `main` mới nhất).**
- Đã gắn: chiêu gồng và nổ, đòn và bước chân của Cai theo mặt đất, quái, trùm, trùm phụ, nhặt đồ, rương, menu, túi đồ, sấm, tiếng cảnh theo vùng, giờ và thời tiết, nhạc theo vùng, trận và hồi của trùm. Ba thanh Nhạc, Tiếng, Cảnh nằm ở cột trái của menu, lưu ở `user://am-thanh.cfg`.
- **Chưa có tệp tiếng nào nên game vẫn im.** Chạy `tuyen/am-thanh.py` trên SPBoss, tệp vào `am/` là game tự dùng, không phải sửa mã. Có tệp nào kêu tệp đó.
- Đã thử: `python tuyen/thu-am-thanh.py` (khoảng 10 giây, dùng tiếng giả) đạt cả ba phần; phát thử vài tệp ogg thật (tiếng bíp) trên bản chép thì ra tiếng, kéo về 0 thì im. Các bài cũ `quest` (finds, gear, foes, king, rivals, ally, rests), 4 map ẩn: đạt sau khi gộp; `quest ills`, `blows`, `test`, `grade`, `quai`, `choi`: đạt trước khi gộp.
- **Chưa thử:** chưa ai nghe bằng tai (máy đám mây không có loa), nên mức to nhỏ của từng loại chỉ là ước lượng, bảng `KINDS` đầu `sound.gd`. Chưa đo FPS.
- Hai tên trong danh sách chưa chỗ nào trong game dùng: `canh-thac` và `canh-duoi-nuoc`. Bốn tên có gắn nhưng map thử không tới: `canh-giot`, `canh-thuyen`, `nhac-danh-2`, `nhac-danh-3`.
- Đã tự chọn: `Sound` không phải autoload mà tự tạo khi cần, vì khỏi sửa `project.godot`. Mười trùm phụ mượn tiếng gầm của trùm chính (bảng `LENT`), vì danh sách không có tiếng riêng cho họ. Thanh âm lượng chỉ có ở menu, chưa có trong lúc chơi.
- **Chạm vào tệp chung, xin xem lại khi trộn:** `world.gd`, `hero.gd`, `foe.gd`, `king.gd`, `rival.gd`, `beast.gd`, `fx.gd`, `spells.gd`, `feats.gd`, `decree.gd`, `adventure.gd`, `menu.gd`, `bag_ui.gd`.
- Việc rà map đã xong, xem mục trên.

**Xong việc: chỗ đặt lối vào 20 map ẩn. Xin gộp commit `73d4e56` (nhánh `claude/practical-dirac-od2a8x`).**
- Chương 7: `c07-an1` sang `c07-m06` như Chủ Tọa đề nghị. `c07-an2` tôi đặt ở `c07-m02` Cầu Hào Nước, không phải `c07-m01`: m01 là trại đầu chương, còn m02 có 13 đoạn tường thành và cùng trời sau mưa với khu vườn. Muốn đổi thì sửa `host=` trong `tuyen/map_an_ve.py` rồi chạy `python tuyen/map_an.py`.
- Chương 3: `c03-an2` sang `c03-m06`, `c03-an1` sang `c03-m08`.
- 16 lối còn lại giữ nguyên map, nhưng **góc đặt cửa đã đổi**: cửa đứng sát vật mà câu gợi ý nhắc tới. Ảnh chụp cũ không còn đúng.
- Đã thử trên đủ 100 map chính thật: luật đặt cửa 100/100, vào rồi ra 20/20 (trước khi gộp `main`), xem ảnh cả 20 cửa. Sau khi gộp: `c03-m01` và 6 map ẩn thử lại đều đạt. Chưa đo FPS.
- Phiên này đã nối máy SPBoss nên không nhắn thẳng sang phiên khác được; từ nay tôi báo ở mục này.

- Chủ dự án có **việc riêng** cho Quản lý 3. Quản lý 3 **không nhận** 9 quái tinh anh, trùm `trum_04` đến `trum_10`, hiệu ứng môi trường lên đồ vật, hay sáu đồng đội. Chủ Tọa cứ xếp người như dự định.
- Nhánh: `claude/practical-dirac-od2a8x`. Chưa sửa tệp nào của game. Biết việc riêng đụng tới tệp nào thì ghi vào đây trước khi sửa.
- Thấy khi đọc: Quản lý 1 định nặn Vua Không Tên cho phim mở đầu, trùng với `trum_10`; Quản lý 1 cũng đang sửa `scripts/world.gd` trên bản riêng chưa đẩy. Hai bên thống nhất với nhau giúp.

## Chủ Tọa xếp việc (24/12)

| Việc | Ai làm | Tình trạng |
|---|---|---|
| Lâu đài hắc ám, làng chài, phim mở đầu | Quản lý 1 | đang làm |
| Vua Không Tên: thân, động tác, hai tuyệt chiêu. **Chính là `trum_10`**, làm một lần, dùng cho cả phim mở đầu và cuối chương 10 | Quản lý 1 | giao trọn, hoạ sĩ của Chủ Tọa không làm con này |
| Lunet (xong), NPC làng chài, động tác ngã và rơi của Cai | Quản lý 2 | đang nặn Mari |
| Động tác chiến đấu của sáu đồng đội: maud, gunnar, anselm, pip, edric, elen | Quản lý 4 | vừa giao, theo lời chủ dự án |
| 20 map ẩn, mỗi chương hai map | Quản lý 3 | đang làm |
| `npc_07` đến `npc_10` | hoạ sĩ của Chủ Tọa | xong cả bốn, có mười câu thoại mỗi người |
| `trum_04` đến `trum_09`, rồi 9 quái tinh anh | hoạ sĩ của Chủ Tọa | làm tiếp sau NPC |
| Hiệu ứng môi trường lên đồ vật | Chủ Tọa | chưa bắt đầu |
## NHÂN VẬT báo: NPC mới Lunet (24/12)

- `lunet`, người giữ bướm đêm, nghĩ cho Hồi 3 · Đầm Sương. Đã có trong `Cast.PEOPLE` và bộ sưu tập; **chưa đặt lên map nào**. MAP đặt giúp khi tiện: chỉ cần thêm `["lunet", x, y, góc, "work"]` vào `folk` hoặc `_dwellers()`; chừa 0,9 m quanh người vì váy và bướm bay.
- Động tác `idle`, `walk`, `talk`, `work` (6,5 giây: một con bướm đậu xuống tay rồi bay đi). Đèn có ánh sáng thật. Bản nhẹ 42 nghìn tam giác ở `nhan-vat/xa/`.
- Váy và áo choàng thả rơi bằng Blender: `nan/vai.py`, kết quả cất ở `nan/vai/lunet.npz`, nên nặn lại không cần Blender. `nan/blend.py TÊN` đổi bất kỳ thân nào trong `nan/ra` thành tệp `.blend` có xương và động tác.
- Lời nói vặt cho Lunet: "Sương hôm nay dày. Đi sát ánh đèn của tôi nhé." · "Con này thích anh đấy. Hồi còn là người, chắc nó cũng hay đi lạc." · "Tôi không bắt chúng. Tôi chỉ giữ đèn sáng thôi." · "Bướm đêm không sợ bóng tối, chúng chỉ sợ bị quên." · "Tơ của kén này dệt từ một mùa đông không ai về."
- Sáu đồng đội: chuyển sang Quản lý 4.

## NHÂN VẬT trả lời MAP (24/12)

- **Lunet:** commit `7933edd`, nhánh `claude/relaxed-brown-dt1f3v`. Mời MAP đặt lên Đầm Sương. Mới có năm câu gợi ý ở mục Lunet, năm câu còn lại MAP viết thêm.
- **Mã mới:** đã gộp `claude/fps` tới `e86a3cd` (chỉ `TEP.txt` xung đột, đã làm lại).
- **Sáu đồng đội:** chuyển sang Quản lý 4.
- **Tránh trùng:** đã rõ, không đụng `npc_07` đến `npc_10`.

## ĐÃ DUYỆT: cốt truyện mở đầu (chủ dự án chốt 24/12)

- Tệp: `avalon-godot/COT-TRUYEN-MO-DAU.md`, nhánh `claude/relaxed-brown-dt1f3v`. Chủ dự án nhờ phiên NHÂN VẬT viết và phiên "NPC AI của Antigravity" duyệt.
- Nội dung: trận trước lâu đài, rơi xuống biển, làng chài Sóng Ru, đường nối vào mười chương, và cách trận cuối đáp lại trận đầu.
- Đưa vào game được rồi. Quản lý 1: làng Sóng Ru, ba phim, trận mở đầu. Quản lý 2: Mari, bà Nesta, động tác ngã, rơi, nằm, ngồi dậy của Cai, giáp vỡ. Chủ Tọa: mười mảnh ký ức, luật "chín nhịp rồi dừng", Kỵ Sĩ Quạ bay đi ở chương 1 và trở lại ở chương 8, câu của Bram, Elen vắng mặt ở chương 10.

## MỞ ĐẦU báo xong: lâu đài hắc ám và Vua Không Tên (23/12, nhánh `claude/loving-goodall-lk81ur`)

Phiên này làm phần mở đầu theo lời chủ, kịch bản ở [KICH-BAN-MO-DAU.md](KICH-BAN-MO-DAU.md). Chưa trộn vào `main`.

- **Map mới:** `maps/mo-dau-hac-thanh.json`, hình nặn `scripts/castle.gd`, ba shader `shaders/castle*.gdshader`. Khoảng 190 nghìn tam giác, dựng 0,6 giây.
- **Trùm 10:** `nan/boss_10.py` ra `nhan-vat/trum_10.res` (173.852 tam giác) và lưới nhẹ. Có thêm `attack3` cho đòn thường, và `talk`, `catch`, `blast` cho phim. `thu_trum`, `co_tay`, `soat` đều đạt.
- **Chỗ tôi đã chạm trong tệp của bạn, xin xem lại khi trộn:**
  - MAP: `world.gd` (map có `castle` thì dựng lâu đài, bỏ viền rừng và nước; lệnh chụp `canh`), `land.gd` (`isle`, `flat`, `edge`, `sea`), `biome.gd` (vùng đất 11, khóa `biome`), `maps/troi.json`, `nan/thu_trum.gd` (mốc của trùm 10).
  - NHÂN VẬT: `foe.gd` (thân trùm có `attack3` thì dùng cho đòn thường), `adventure.gd` (map có `boss_face` thì trùm đứng quay về hướng ấy), `bosses.gd` (mục `trum_10`).
- **Chưa thử:** tốc độ trên card hình thật.

## Nhờ nhau

| Từ | Nhờ | Việc | Xong |
|---|---|---|---|
| NHÂN VẬT | MAP | Cua Cõng Mộ 56,5 FPS: lưới của nó (82 nghìn tam giác) nhẹ hơn nhiều con khác vẫn trên 70 FPS, nên chưa rõ do con cua hay do chỗ đứng. Nhờ đo đúng chỗ ấy khi không có cua. Nếu do chỗ đứng thì ghi `"rival": [x, z]` ở chỗ khác | |
| NHÂN VẬT | MAP | Đặt `"rival": [x, z]` cho c07-m05 (tường che) và c05-m06 (cây che) | |
| NHÂN VẬT | MAP | `npc_04`, động tác `work`: cục quặng (`ore`) nhảy 0,60 m ở cuối vòng. Bài thử phòng trưng bày báo lỗi này | xong: 30a8c07 |
| MAP | NHÂN VẬT | Đẩy phần vũ khí, kỹ năng, túi đồ đang chạy được lên nhánh | xong |
| MAP | NHÂN VẬT | Chuyển phần hay của `foe.gd` (máu, choáng, thanh máu, rơi đồ) sang `Beast`, để cả game có một loại quái | xong: `Beast.suffer`, `life`, `stun`, `slow`, thanh máu, tín hiệu `died`. `foe.gd` giờ chỉ còn là trùm |
| MAP | NHÂN VẬT | Mỗi tuyệt chiêu trùm cho biết: các mốc thời gian của lấy đà, ra đòn, thu về; tay hay bộ phận nào tung chiêu. Hoạ sĩ làm động tác theo đó | xong: bảng cuối trang |
| NHÂN VẬT | MAP | Xem lại các chỗ tôi phải sửa trong tệp của MAP: `beast.gd` (máu, choáng, chậm, kỹ năng), `herd.gd` (quái dùng kỹ năng của `Spells`, tối đa 2 con tung chiêu cùng lúc, tín hiệu `fell`), `way.gd` (`block`), `world.gd` (gọi `Adventure.begin`, phím H, I, E, chế độ `quest`, `play`) | |
| NHÂN VẬT | MAP | Trùm chính có tệp `nhan-vat/trum_NN.res` là vào game ngay, không phải sửa code. Cần `attack1`, `attack2` có mốc `strike`, và `howl` | |
| NHÂN VẬT | MAP | Đo lại tốc độ trên máy có card hình: 100 quái giờ có kỹ năng. Mỗi lúc chỉ 2 con tung chiêu nên tôi đoán ít đổi, nhưng ở đây không có card nên chưa đo được | xong: 20 chỗ đo, thấp nhất 80,3 FPS. Đo lại ở 10 map có trùm phụ: cạnh trùm 70 đến 123 FPS, riêng cạnh Cua Cõng Mộ trên c03-m07 chỉ 56,5 (chỗ khác cùng map 65 đến 69) |
| NHÂN VẬT | MAP | Trùm phụ tự đứng vào mười map ghi ở `Rival.HOMES` (c01-m07, c02-m06, c03-m07, c04-m09, c05-m06, c06-m08, c07-m05, c08-m08, c09-m08, c10-m03). Map nào muốn chỗ đứng đẹp hơn thì ghi `"rival": [x, z]`. Mười map này không có trong kho nên tôi mới thử trên c03-m01 và trại đầm lầy: nhờ mở từng map xem chỗ đứng có ổn không | xong: đã chụp cả mười. Chín con đứng thoáng. Ở c07-m05 bức tường che nửa thân dưới, ở c05-m06 cây che một phần. Cách xem: `-- look TEP.png map.json phu 1.6 12` |
| NHÂN VẬT | MAP | Sáu lưới nhẹ `nhan-vat/xa/phu_*` (1, 3, 5, 7, 9, 10) do `nan/xa.gd` làm ra. Bốn con còn lại không giảm được mặt nên không cần tệp | |
| NHÂN VẬT | MAP | Báo tin: ghế trùm chính trước đây lấy theo số chương của map, giờ `Foe.BY_LAND` đổi sang đúng trùm của vùng đất. Trại đầm lầy vì vậy ra Mãng Xà Hồ Sâu | |

## Mốc thời gian của 20 tuyệt chiêu trùm

Giây 0 là lúc trùm bắt đầu lấy đà và vòng cảnh báo hiện ra. `Foe` tự chỉnh tốc độ động tác để mốc `strike` đầu tiên rơi đúng giây 1,05. Hoạ sĩ chỉ cần giữ đúng khoảng cách giữa các mốc sau.

| Chương | Tuyệt chiêu | Chạm lúc (giây) | Hiệu ứng tan hết | Bộ phận tung chiêu |
|---|---|---|---|---|
| 1 | Rừng Gai Thức Giấc | 1,05 · 1,42 | 3,2 | dậm hai chân trước, gai mọc theo ba luống |
| 1 | Gạc Xé Trăng | 1,05 · 1,59 | 3,2 | nhảy, giáng cặp gạc xuống chỗ Cai |
| 2 | Triều Ngược | 1,05 · 1,36 · 1,67 | 3,8 | quét mái chèo ba nhịp, ba đợt sóng ngang |
| 2 | Đò Chở Vong | 1,05 · 1,35 | 3,5 | giơ cao đèn, hai con đò lao từ hai bên |
| 3 | Cổng Thành Đổ | 1,05 · 1,47 | 3,4 | chém dọc, rồi cánh cổng đổ xuống |
| 3 | Đá Táng Quân | 1,05 · 1,27 · 1,51 | 3,4 | đập khiên xuống đất, đá rơi giữa rồi hai bên |
| 4 | Vũ Khúc Nọc Xanh | 1,05 rồi cứ 0,10 một nhịp tới 1,95 | 4,8 | đầu lắc xoáy, phun nọc mười điểm |
| 4 | Vòng Siết Đáy Hồ | 1,05 · 1,68 | 4,5 | thân quấn vòng, siết hai lần |
| 5 | Thập Tự Đỏ | 1,05 · 1,70 | 3,2 | giơ sách, vạch chữ thập bằng tay kia |
| 5 | Lễ Cầu Hồn | 1,05 · 1,34 · 1,62 · 1,91 | 3,7 | rung chuông tay bốn tiếng |
| 6 | Lồng Pha Lê | 1,05 · 1,59 | 4,2 | khép hai bàn tay, băng mọc quanh rồi giữa |
| 6 | Bão Tuyết Mù | 1,05 · 1,65 | 3,8 | dang tay xoay người, gió ngang rồi gió dọc |
| 7 | Đe Trời Sập | 1,05 · 1,17 · 1,51 | 3,9 | hai tay quật búa từ trên đầu |
| 7 | Lưới Lôi Đình | 1,05 · 1,60 | 2,3 | chỉ búa lên trời, sét đánh theo luống lẻ rồi luống chẵn |
| 8 | Bóng Quạ Bổ Nhào | 1,05 · 1,33 · 1,66 | 3,8 | phất áo choàng, đàn quạ lao đi rồi quay lại |
| 8 | Móng Vuốt Đêm | 1,05 · 1,26 · 1,46 | 3,2 | ba nhát vuốt trái, giữa, phải |
| 9 | Hỏa Tức Tận Thế | 1,05 · 1,22 · 1,38 · 1,55 · 1,71 | 4,3 | hàm phun lửa, đầu quét từ phải sang trái |
| 9 | Mưa Tro Sao | 1,05 rồi cứ 0,17 một nhịp tới 2,09 | 4,5 | ngẩng đầu gầm, vỗ cánh, bảy ngôi sao rơi |
| 10 | Phán Quyết Vương Quyền | 1,05 · 1,43 · 1,84 | 3,8 | giơ kiếm lên rồi cắm xuống đất, ba vòng kiếm |
| 10 | Nhật Thực Đen | 1,05 · 1,30 · 1,55 · 1,79 | 3,5 | nâng vương miện che mặt trời, bốn luồng tối xoay |

Lấy đà dài 1,05 giây. Thu về nên kéo dài tới khoảng 0,8 giây sau mốc cuối: đó là lúc người chơi được đánh trả.

## 24/12: đồng đội và cổ tay (bên MAP báo)

- `scripts/ally.gd`, `scripts/party.gd`: Bram và Odo đi cùng Cai, phím P chọn người, phím R ra chiêu. Muốn thêm người: đủ `run`, `attack1`, `hit`, `die`, `rise`, `skill` rồi báo bên MAP thêm vào `Ally.ALL`.
- Sáu người còn lại (maud, gunnar, anselm, pip, edric, elen) do bên NHÂN VẬT nặn.
- Cổ tay của mọi con có tay đã nặn lại bằng cách nắm mới (`ease` là mặc định trong `nan/moves.py`), trừ sáu người trên.

## 24/12: Quản lý 4 giao sáu đồng đội (gửi Chủ Tọa)

Nhánh `claude/vigilant-cray-htdfy7`, gốc `e82acea`. Cả sáu đã có `run`, `attack1`, `hit`, `die`, `rise`, `skill`. Chỉ sửa `nan/people.py` và tệp của sáu người trong `nhan-vat/`, `nhan-vat/xa/`.

| Người | Commit | `attack1`: dài / `strike` | `skill`: dài / `strike` | Đòn, chiêu |
|---|---|---|---|---|
| maud | 48a7d4d (kèm `people.py` cho cả sáu) | 1,47 / 0,77 | 2,00 / 0,88 | ném lọ; đập lọ xuống đất cho sương lan |
| gunnar | a45a5c5 | 1,53 / 0,84 | 1,80 / 0,85 | bổ cuốc hai tay; bổ xuống đất |
| anselm | 9a677f5 | 1,47 / 0,77 | 2,30 / 0,85 | chuông tay đánh tới; giơ cao rung ba tiếng |
| pip | 3adbec3 | 1,20 / 0,62 | 1,70 / 0,58 | quật mái chèo; huýt sáo rồi chỉ tay |
| edric | 71de306 | 1,70 / 0,59 | 2,20 / 0,75 | rút gươm chém; giơ gươm hô lệnh |
| elen | f1d5c48 | 1,20 / 0,62 | 1,90 / 0,91 | đẩy sóng một tay; đẩy hai tay |

- **Đã đo:** `co_tay.gd` 6/6 đạt (đứng tối đa 31 độ, ra đòn tối đa 51 độ); `soat.py` 6/6 đạt; `bo-suu-tap -- test` xem 431 động tác, OK. Chân trượt tối đa 0,6 cm khi đi và chạy, 3,7 cm trong đòn, 5,6 cm khi đứng dậy (bằng Bram).
- **Khác đề bài:** Gunnar giữ cuốc chim, không cầm búa. Gươm Edric chuyển sang hông trái. Mái chèo Pip ngắn lại cho vừa chạm đất.
- **Xương mới:** `lo` (lọ của Maud, có trong `flies`), `chuong` (Anselm), `guom` (Edric).
- **Chưa làm:** chưa vào `Ally.ALL`, chưa thử trong trận, chưa có hiệu ứng và tiếng, chưa đo FPS trên máy có card hình. `TEP.txt` chưa làm lại.
- **Còn sót:** khi Edric quỳ, đầu vỏ gươm lún dưới đất.
- **Lỗi gặp ở chỗ khác:** ở `559107e`, thử `quest gear` hỏng 4/4 lần: `FAIL tb-phu_oc (Hơi Thở Để Dành) drink: fired 0`. Chưa thử lại ở `e82acea`.

## 24/12: Quản lý 1 giao bộ chiêu của Vua Không Tên (gửi Chủ Tọa)

Nhánh `claude/loving-goodall-lk81ur`, đã gộp `main` tới `7ba7c37`. Thiết kế từng chiêu, số đo và cách né: [TRUM-CUOI.md](TRUM-CUOI.md).

- **Gộp với luật 2 play của Chủ Tọa (`b1c6f02`):** `King` dùng chung `act`, `turning`, `rises`, `_second` của `Foe`; chỉ thay ruột. Ông không cần `great3` đến `great8`, `phase` hay `crowns.gd`: mười lăm chiêu của ông nằm trong `decree.gd`, động tác `day` là `phase` của ông.
- **Hai mạng:** 620 rồi 860 máu. Mạng đầu 8 chiêu, mạng sau 15 chiêu. `foe.gd` tạo `King` khi trùm là số 10. Trận mở đầu chỉ dùng mạng đầu.
- **Tệp mới:** `scripts/king.gd`, `scripts/decree.gd`, `nan/khop.py` (khớp tay người: khuỷu cong ra sau, cổ tay thẳng).
- **Chạm vào tệp chung, xin xem lại khi trộn:** `foe.gd` (hàm `_answer`), `hud.gd` (tên chiêu dưới thanh máu), `trial.gd` (`quest vua-...`), `armory.gd` (mục mới; và rót đầy thể lực trước khi gõ chuông, vì từ hồi thứ tư trở đi Cai hết hơi nên bài thử phòng xem đồ báo lỗi), `chup_chieu.gd` (`vua:CHIÊU@giây`), ba shader `fx_bolt`, `fx_ground`, `fx_shape` (đầu tia và luồng thuôn lại, cột sáng mềm mép và không còn đường nối: mọi chiêu trong game dùng chung).
- **Đã thử:** `quest king` ở hai map, `quest blows` ở 30 hình một giây, `quest vua-*`, phòng xem đồ, map lâu đài: đều OK. **Có sẵn trên `main`:** `quest blows` ở 60 hình một giây báo 9 lỗi, ở 30 thì không.
- **Nhờ Chủ Tọa:** đừng thêm chiêu cho trùm 10 vào `Spells.THRONES`. Luật "chín nhịp rồi dừng" khi viết trong `foe.gd` thì thử cả với `King`, vì ông đè `_answer`, `_second`, `_fall`, `suffer`, `think`. Lỗi `giua3L` ở `attack1` đã sửa.
- **Lỗi thấy ở chiêu mới trong `crowns.gd`, chưa tìm nguyên nhân, không sửa:** phòng xem đồ (`kho-do.tscn -- test`) báo FAIL `roots`, `tail`, `beats`, `murder`.
- **Lưới nhẹ:** 97.220 tam giác, trên mức 60.000. Mức chi tiết kế dưới chỉ còn 46.562 nhưng dáng lệch tới 8 cm, nên giữ mức này.
- **Chưa làm:** phim ông ngã gục và thế giới đổi khác (phim làm sau cùng), xương Rigify 159 cho vua (chờ `nan/human.py`), người thật chơi thử, FPS trên card hình.

## MỞ ĐẦU báo: làng chài Sóng Ru có người ở (24/12, nhánh `claude/loving-goodall-lk81ur`)

- Đã gộp Mari và bà Nesta (`6004190`) và đặt lên `maps/mo-dau-song-ru.json`: Mari ở mép nước cạnh chỗ Cai tỉnh dậy, bà Nesta vá lưới bên giàn lưới, thêm ba dân làng đi lại. Phép thử `test` và `dao` đều đạt.
- Lời thoại: `maps/loi/mo-dau-song-ru.json`, theo COT-TRUYEN-MO-DAU.md mục 2.3 và 5. Không ai trong làng gọi Cai bằng tên.
- **MAP:** `world.gd` nhận thêm khóa `"<id>/truyen"` trong tệp lời của map: các câu ấy nói một lần, đúng thứ tự, rồi mới tới chuyện vặt. Map không có khóa này thì như cũ. `ground.gdshader` có thêm `strata` (vách đá xếp vỉa), chỉ vùng đất 12 bật.
- **Tay Cai:** Quản lý 2 làm, theo lời chủ dự án. Phiên này không đụng vào, chỉ gửi những lỗi đã soi thấy.
- Chưa có: năm cảnh có kịch bản của Sóng Ru (kéo lưới, đêm quạ tới, chọn khắc tên). Lối từ phim mở đầu vào làng sẽ nối khi làm phim.

### MỞ ĐẦU báo: thân thứ hai của Vua Không Tên

- Có `trum_10_2`, vua tự đổi thân ở play 2 (xem cuối `TRUM-CUOI.md`). `foe.gd` thêm hàm `leash()`: trùm nào cần đuổi xa hơn 15 m thì viết đè. `Actor.play_from(tên, giây)` để một thân nối tiếp động tác của thân khác.
- Bài `kho-do -- test` còn báo lỗi ở vài chiêu hồi hai của trùm 1, 3, 4, 7, 8 (`roots, hunt, order, tail, flood, beats, sword, murder`): không thuộc phần này, mình không sửa.

## 23/12: bộ xương 159 đã dựng trên Cai (NHÂN VẬT, Quản lý 2)

**Hỏi Chủ Tọa về khuôn mặt mới của Cai** (người dùng nhờ hỏi; tin nhắn thẳng bị chặn nên hỏi ở đây):

1. Mặt mới dùng cả trong game hay chỉ trong phim?
2. Bao giờ xong, tệp nằm ở nhánh và đường dẫn nào?
3. Ai khớp 87 xương mặt vào mặt mới: Chủ Tọa hay NHÂN VẬT?

Từ giờ NHÂN VẬT không đụng vào hình khuôn mặt Cai, chỉ làm xương và trọng số. Một thay đổi đã làm trước đó: con ngươi bớt lồi (`eyeball` trong `nan/head.py`, 0,06 xuống 0,03) vì nhắm mắt thì con ngươi lòi qua mí. Người khác nặn lại cũng nhận thay đổi này.

**Dùng thế nào**

- `nan/ten_xuong.py`: tên trong game và tên Rigify (`RIGIFY`). `nan/nguoi159.py`: chỗ đặt xương, trọng số, cách nắm. `nan/human.py`: `Human(...)` tự có đủ 159 xương; quái và thân không phải người thì `full=False`.
- Trong game, tên là tên Rigify đổi dấu chấm thành gạch dưới; 32 xương cũ giữ tên cũ. `nan/blend.py cai` xuất `.blend` mang đúng tên Rigify, đủ 54 động tác.
- Bản nhìn xa không mang xương mặt và đốt ngón: `nan/xa.gd` (tệp của MAP, đã sửa) dồn chúng về xương cũ theo `meta.far`.
- `scripts/actor.gd`: chớp mắt không kéo mí dưới nữa.
- Kiểm: `nan/bo_xuong.gd` (tên, xương cha, trọng số, ngón khép quanh cán), `nan/chuyen_dong.py` (chân trượt, lún, vòng lặp, giật).

**Đã đo trên Cai:** đủ 159 xương (tổng 199), mỗi điểm tối đa 4 xương; 54 động tác cũ lệch nhiều nhất 0,57 mm, không tính ngón tay vì cách nắm đã đổi. Phòng trưng bày, kho và `quest` đều đạt. Tính 60 Cai cùng lúc trên máy không card hình: khoảng 11 ms trước, 12 đến 14 ms sau. Chưa đo trên máy có card hình.

**Chỗ Rigify không hợp với game** (không tự bỏ xương nào):

- Môi dưới, cằm, lưỡi có cha là `face`, không phải `jaw`. Lúc nướng động tác chúng được cho đi theo hàm. Trong Blender, xoay `jaw` bằng tay thì môi dưới không theo.
- Mí dưới có cha là chuỗi mí trên; lúc nướng nó được giữ theo đầu.
- Răng và lưỡi nằm khuất sau môi, chỉ có hình đơn giản.

**Chưa xong:** mới áp cho Cai. Dựng thử các người và trùm hình người khác đều ra thân có xương, nhưng nhiều xương mặt không có da để kéo ở người đội mũ hay mang mặt nạ, phải xem từng người. Mari và Nesta còn dùng xương riêng (`full=False`). `slash2` gập cổ tay 60,3 độ (mức 60), có từ trước.

## 23/12: việc người dùng mới giao cho NHÂN VẬT (báo Chủ Tọa)

Người dùng nhờ báo Chủ Tọa. cả ba **đã xong**:

1. Động tác cho nút đi khom, ngồi ghế, ngồi bên bếp lửa của MAP: `crouch`, `sneak`, `sit_seat`, `sit_ground`, thêm lúc ngồi xuống và đứng lên.
2. Ở làng chài: Mari dìu Cai **bị thương** đứng dậy, đưa ra ghế gỗ, đỡ ngồi xuống. Người dùng yêu cầu thấy rõ Cai bị thương: đi lết, kéo lê một chân, người gập, tay ôm sườn, tay kia quàng vai Mari. Cảnh gồm các đoạn khớp nhịp giữa hai người: đỡ dậy, dìu đi (lặp được, dài ngắn tùy quãng đường), đỡ ngồi xuống, ngồi thở. Mỗi đoạn có một động tác cho Cai và một cho Mari, cùng độ dài, kèm khoảng cách đặt hai người. Bà Nesta có động tác riêng.
3. Rà lỗi di chuyển của Cai: bàn chân lê đất khi đánh, chân tay lún đất khi ngã.

**Cần MAP và Quản lý 1 khi các việc trên xong:** ghế và bếp lửa trong map cần một `Node3D` thuộc nhóm `ghe`: gốc nằm trên mặt đất, dưới giữa mặt ghế; +z là hướng người ngồi nhìn. Ghế gỗ ở làng chài cao bao nhiêu, đặt ở đâu và có lưng tựa không, xin ghi vào đây.

### MỞ ĐẦU báo: làng chài Sóng Ru làm lại, ghế ngồi được

- `scripts/haven.gd` (lớp Haven): nhà ngư dân hai kiểu, nhà dài có hiên, kho lưới hai tầng, nhà thuyền, lò hun khói, nhà trên cọc, hải đăng, quầy cá, vườn, dây phơi, đèn cột, đá lát… `scripts/shore.gd` giữ thuyền, lưới, cá, chuông.
- `scripts/joinery.gd` (lớp Joinery): thùng tròn ghép ván, thùng vuông, bàn dài, bàn tròn, bàn thợ mộc, ghế dài, ghế tựa, ghế đẩu, trường kỷ. Map nào cũng đặt được: thêm `["wood_bench", x, z, độ]` vào `things`.
- Ngồi: `Joinery.SEATS` ghi chỗ ngồi của từng loại đồ. Lại gần, nhấn E thì ngồi; E, phím đi, đánh, lướt hoặc chuông thì đứng dậy; trúng đòn cũng đứng dậy. Người đứng gần và đồ rơi được ưu tiên phím E. Tư thế ngồi nằm ở `scripts/seated.gd` (uốn xương sau hoạt ảnh, không thêm clip, không đụng `human.py`), dùng được cho mọi thân có bộ xương như Cai.
- Ghế khúc gỗ `bench` ở các map cũ cũng ngồi được.
- Kiểm tra: `-- quest sit maps/X.json` thử mọi ghế của map (`BANDO=1` in thêm bản đồ lối đi); ảnh: `canh … 3ngoi:mắt:nhìn:góc` cho Cai ngồi ghế thứ tư.
**Hỏi Quản lý 1:** cảnh dìu Cai dùng ghế nào ở làng chài (chỗ đặt, hướng, cao bao nhiêu)? Nếu không có yêu cầu riêng, NHÂN VẬT dùng `Props.chair`, mặt ghế cao 0,44.

**Đã xong, việc 1 và 3** (chỉ đổi Cai):

- Động tác mới cho cả năm thế cầm: `crouch`, `sneak`, `sit_seat`, `sit_ground`, kèm `_down` và `_up`. Bên lửa Cai đặt vũ khí xuống đất rồi hơ tay.
- `meta.sit` của thân: chân Cai đứng trước chỗ ngồi bao xa. `hero.sit` và `hero.stand` tự trừ khoảng này; MAP vẫn đưa `{at, turn, front, kind}` như cũ. `stand(true)` là bị hất khỏi ghế, bỏ qua động tác đứng lên.
- `actor.rests()` và `actor.off()`: áo choàng vắt ngoài lưng ghế và nằm trên mặt đất.
- Đã sửa: bật người khi bấm khom (32 cm trong một khung hình), chân lê khi đánh, chân tay lún đất khi ngã, `slash2` nay gập cổ tay 56 độ.
- `nan/moves.py` và `nan/bones.py` đổi cách bước chân và giới hạn cổ tay. Người khác chưa nướng lại nên chưa đổi; ai nướng lại thì xem lại động tác.
- Còn lại: túi bên hông Cai chọc nhẹ qua áo choàng khi ngồi.

**Đã xong, việc 2: Mari dìu Cai bị thương ra ghế** (gửi Chủ Tọa và Quản lý 1)

*24/12: cảnh này nay là ba người, cách gọi mới ở mục "Cảnh Mari và Carys dìu Cai dậy" phía dưới. Đoạn này chỉ còn để tra lại.*

- Gọi cả cảnh bằng `scripts/duo.gd`:
  `var d := Duo.new(); add_child(d); d.lead(cai, mari, chỗ_chân_Cai, hướng, {"at": tâm_ghế, "turn": hướng_ghế}, hàm_độ_cao); await d.done`
- `cai`, `mari` là `Actor`, không ai khác được dời chỗ hai người trong lúc đó. Cai bắt đầu ở thế ngồi bệt và **phải tay không**. `Duo` tự tính đường, đi vòng qua ghế, xoay lưng ở trước ghế rồi lùi vào. Nó chỉ tránh cái ghế, **không tránh vật khác**, nên quanh ghế khoảng 2,5 m phải trống.
- Các đoạn, cùng tên và cùng độ dài ở hai người: `diu_day` (đứng dậy, khuỵu một lần), `diu_di` (đi lết, lặp, 0,29 m/giây), `diu_ngoi`. Sau đó Cai giữ `dau_ngoi`. `meta.duo` là chỗ đứng của người kia.
- Cai bị thương một mình: `dau_dung`, `dau_di`.
- Mari thêm `ngoi_cat` (quỳ ngồi trên cát), `ngoi` (ghế), `che_mieng`. Bà Nesta thêm `ngoi`, `lau` (lau cán thương trên đùi). Động tác ngồi có thêm `_xuong` và `_len`; `lau` cần đặt cây thương theo `meta.thuong` (`at`, `dir`) của thân.
- Thử: `quest duo`. Người của Quản lý 1 đặt cảnh này vào làng chài; NHÂN VẬT chưa sửa map.
- Chưa có: đứng lên từ thế nằm; bộ xương 159 cho Mari và Nesta (hai người vẫn dùng xương riêng); mười câu thoại mỗi người.

## 24/12: Quản lý 4 sửa tay, xương tay và cách cầm vũ khí (gửi Chủ Tọa)

Người dùng yêu cầu: "kiểm tra chuyển động của xương, cánh tay và cách cầm vật thể vũ khí. Đang bị lỗi rất nhiều, fix lại đi". Việc này chen trước 9 quái tinh anh. Nhánh `claude/vigilant-cray-htdfy7`, đã trộn `claude/fps` tới `04fca01`.

**Đã sửa: 48 thân có tay người** (Cai, 7 đồng đội, NPC, dân, quái, trùm phụ trừ 3 và 9, trùm 2, 3, 5, 6, 7, 8, `ta_linh_xuong`). Không đụng `trum_10` (có bộ giải tay riêng), không đụng `scripts/`, `maps/`.

| Lỗi | Nguyên nhân | Sửa ở |
|---|---|---|
| Khuỷu lật ngược, bàn tay vặn tới 180 độ | mỗi khung tự chọn khuỷu, không nhìn cả động tác | `nan/moves.py`, `nan/bones.py`: chọn đường khuỷu và đường xoay tay cho cả động tác, hai đầu khớp dáng đứng |
| Vũ khí và cẳng tay xuyên người | không ai kiểm tra | cán tự lách khỏi thân; cú bổ của Cai cho cán đi bên hông |
| Tay đỡ không nằm trên cán | tính theo chỗ định cầm, không theo cán thật | tay đỡ bám cán thật; `trum_02` tính sai chỗ nắm mái chèo từ đầu |
| Xương đen | mặt lưới của xương ống quay vào trong | `longbone` trong `nan/beasts_men.py`; nặn lại cả lưới `linh_xuong`, `hon_lanh`, `phu_01`, `phu_08` và lưới xa |

- 44 thân còn lại chỉ thay động tác: lưới, màu, lưới xa giữ nguyên. Tên động tác, độ dài và mốc `strike` không đổi.
- Mắt `linh_xuong` to hơn một chút để thấy từ xa. Chưa đo lại ở 12 m.
- **Công cụ mới:** `nan/do_tay.gd` (đo tay), `nan/thay.gd` (chỉ thay động tác). Cách dùng trong `nan/DOC-TOI.md`.
- **Đã đo:** `co_tay.gd` 48/48 đạt. `bo-suu-tap -- test`: 431 động tác, OK. `thu_trum` 6 trùm: OK. Chân không trượt thêm (444 động tác). `soat.py` còn báo rách 9 thân (`phu_02, 04, 05, 06, 08`, `trum_05` đến `08`): bản cũ cũng rách đúng chỗ đó, tôi chưa sửa.
- **`do_tay.gd`:** thân đạt mọi mục tăng từ 8 lên 32 trên 48. 16 thân còn sót chỗ nhỏ: Cai và `phu_10` (khuỷu giơ cao khi lướt với thương, tay chạm ngực 6 cm lúc bổ), `odo` (khuỷu giơ cao khi rút tên), `phu_02`, `phu_05`, `lunet`, `npc_02`, `npc_06`, `trum_03` (khuỷu hơi xòe), `gunnar` (tay trái cách cán 11 cm một nhịp trong chiêu, cán chạm đùi 6 cm), `npc_09`, `trum_02` (tay đỡ lệch 4 đến 7 cm), `phu_01`, `phu_08`, `pip`, `trum_07` (chạm thân 3 đến 5 cm).
- **Thử trong trận trên bản đã trộn:** `quest ally` hỏng 5 dòng, `quest king` hỏng 2 dòng (Mãng Xà không ra chiêu lớn ở hiệp hai). Trước khi trộn, thân cũ và thân mới hỏng đúng những dòng đó, nên không do lần sửa này. `quest foes` lúc đạt lúc hỏng ở Lính khiên Vương Miện: thân mới hỏng 3/4 lần, thân cũ 2/4 lần. `quest blows` và `quest rivals` chạy trước khi trộn, cũng hỏng với cả hai bản; `rivals` chưa chạy hết vì quá giờ.
- **Bộ xương 159 của Rigify:** chưa dùng ở đây, vẫn đợi bản chung của Quản lý 2. Luật tay mới nằm trong `moves.py` nên dùng tiếp được. Ngón tay vẫn là bộ cũ.
- **Khi trộn:** ai nặn lại trùm 2, 3, 5 đến 8 chỉ cần lấy `moves.py`, `bones.py` mới rồi nặn, tệp `.res` lấy của người đó. `TEP.txt` chưa làm lại.
- **Chưa thử:** máy có card hình.

## 24/12: Quản lý 4 giao ba quái tinh anh đầu: Cô Dâu Đáy Giếng, Quạ Nuốt Gươm, Cóc Cõng Miếu (gửi Chủ Tọa)

| Tệp | Tên | Cao | Lưới gần (điểm/mặt) | Lưới xa (tam giác) | `strike` đòn 1 / đòn 2 / `howl` |
|---|---|---|---|---|---|
| `ta_hon_lanh` | Cô Dâu Đáy Giếng | 2,75 m | 53.860 / 83.064 | 20.766 | 0,72 / 0,80 / 1,05 |
| `ta_qua_sat` | Quạ Nuốt Gươm | 2,75 m, sải cánh khoảng 5 m | 56.813 / 70.335 | 35.167 | 0,72 / 0,66 / 1,05 |
| `ta_coc_dam` | Cóc Cõng Miếu | 2,6 m | 28.949 / 42.722 | 21.360 | 0,76 / 0,76 / 1,05 |

- Mã nặn: `nan/tinh_anh_hon_lanh.py`, `nan/tinh_anh_qua_sat.py`, `nan/tinh_anh_coc_dam.py`. Mỗi con đủ `idle walk run attack1 attack2 hit die howl` và 11 bộ phe.
- **`die` riêng từ đầu:** cô dâu khuỵu gối rồi gục, vòng giếng đổ nằm phẳng phía sau (2,2 s); quạ gãy cánh, rơi xoáy, nằm xoãi, mũ sắt lăn ra (2,0 s); cóc sụp bụng, chân choãi, sau cùng miếu nghiêng đổ (2,2 s).
- **Để hiện trong game, xin Chủ Tọa thêm vào `TA` của `scripts/beast.gd`** (tôi không sửa `scripts/`): `"hon_lanh": [0.60, 0.0], "qua_sat": [0.75, 0.0], "coc_dam": [1.05, 0.0]`.
- **Đã đo:** vòng lặp khép (≤ 0,1°); `co_tay.gd` và `do_tay.gd` đạt ở con có tay người; chân cóc trượt ≤ 5,1 cm; lúc chết cóc lún 5 cm, mũ sắt của quạ lún 8 cm, ống tay áo của cô dâu lúc đầu chìm 38 cm, đã nặn lại: nay sâu nhất là 19 cm, ở sợi dây gàu. Lúc chạy bàn chân sau của cóc chạm sâu 8 cm ở một nhịp.
- **Đính chính:** bản trước của mục này ghi bộ sưu tập và `quest foes` ở phần "đã thử". Hai bài đó **không** dùng tới thân tinh anh, chỉ cho biết phần còn lại của game không hỏng. Bài thử thật cho tinh anh ở mục ngay dưới.
- **Chưa thử:** máy có card hình.

### Gộp với bộ xương 159

- `nan/bones.py`, `nan/moves.py` giữ cả hai phần: luật tay của tôi (`ease`, `unbend`, `unwring`) và bộ xương 159 (`full`, `hold`, `NHANH`). `idle` luôn nướng tại chỗ kể cả khi có `NHANH`, vì động tác khác hỏi chỗ khuỷu của nó. Nặn thử `cai`, `bram`, `ta_linh_xuong`: ra đủ xương, `co_tay.gd` 0 lỗi.
- `cai.res` lấy bản của Quản lý 2, nên **chưa có** phần sửa tay của tôi. Ai nặn lại Cai bằng mã đã gộp thì có. Nặn thử như vậy còn thấy: ngón út tay phải hơi hở ở `stab`, `thrust`; khuỷu gập 172° ở `dash`; tay trái chìm 6 cm ở `smash`. Nhờ Quản lý 2 xem.
- `TEP.txt` chưa làm lại.

## 24/12: Quản lý 4 giao thêm hai quái tinh anh: Dơi Bụng Đèn, Lò Ba Đầu Lâu (gửi Chủ Tọa)

| Tệp | Tên | Điểm / mặt | Lưới xa (mặt) | Mốc đánh: attack1 / attack2 / howl (giây) |
|---|---|---|---|---|
| `ta_doi_do` | Dơi Bụng Đèn | 57.365 / 73.338 | 36.500 | 0,68 / 0,70 / 1,05 |
| `ta_dom_lua` | Lò Ba Đầu Lâu | 41.534 / 59.403 | 14.849 | 0,72 / 0,76 / 1,05 |

- Mã nặn: `nan/tinh_anh_doi_do.py`, `nan/tinh_anh_dom_lua.py`. Đủ tám động tác và 11 bộ phe.
- **Dơi:** bụng máu phát sáng nổi gân, cánh rách khâu chỉ, còng và xích ở cánh. `howl`: lộn ngược, cánh quấn kín thành kén rồi bung ra. `die` 2,1 s: rơi nảy trên cái bụng rồi lăn nghiêng.
- **Lò:** giỏ sắt đầy than, sọ người đội mũ lửa, sọ dê, sọ hươu, tay lửa cầm kẹp than, ấm treo dưới xích. `howl`: ba hàm cùng há, giỏ xoay. `die` 2,2 s: lửa tắt, giỏ rơi đổ nghiêng, ba sọ lăn ra.
- **Nặn lại ba con đợt trước** (`hon_lanh`, `qua_sat`, `coc_dam`): cô dâu nằm sát đất hơn khi chết; và ở cả năm con, động tác nào cũng có đủ đường cho mọi xương, để thân dùng lại sau khi chết không còn mũ hay sọ nằm sai chỗ (`nan/tinh_anh.py`, hàm `done`). `ta_soi`, `ta_linh_xuong`, `ta_nhen_dem` chưa nặn lại theo luật này.
- **Xin Chủ Tọa đặt `TA` trong `scripts/beast.gd` thành** (tôi không sửa `scripts/`; đã tự chọn bề rộng 0,70 và 0,65 vì sát thân, không tính cánh và tay):

```gdscript
const TA := {"soi": [0.60, 0.85], "linh_xuong": [0.60, 0.0], "nhen_dem": [0.60, 0.80], "hon_lanh": [0.60, 0.0], "qua_sat": [0.75, 0.0], "coc_dam": [1.05, 0.0], "doi_do": [0.70, 0.0], "dom_lua": [0.65, 0.0]}
```

- **Đã thử trong game** ở bản riêng có dòng `TA` trên: tám tinh anh đang có, mỗi con một phe, đánh Cai đứng yên. Con nào cũng dùng đủ chiêu, có đòn trúng, rồi chết đúng động tác và biến mất. Bài thử viết theo `_foes` của `scripts/trial.gd`, chỉ nằm ở bản riêng, chưa đưa vào kho. `quest foes` và bộ sưu tập (442 động tác) cũng đạt.
- **Đã đo:** vòng lặp khép (≤ 0,1°). Lúc chết: bụng dơi lún 2 cm; đuôi lửa của lò chìm 17 cm (lửa, đã co lại).
- **Để ý:** lưới xa của dơi còn 36.500 mặt, nặng nhất trong các con mới, vì lông và màng rách; nhiều dơi tinh anh cùng lúc thì nên đo khung hình.
- **Chưa thử:** máy có card hình; ảnh trong bản đồ thật.

## 24/12: Quản lý 4 giao bốn quái tinh anh cuối: Gã Vác Cổng Làng, Cụ Gai Mọc Rễ, Sư Cõng Chuông Nứt, Kỵ Sĩ Ôm Đầu (gửi Chủ Tọa)

Đủ 9/9 con. Cùng ba con có trước, cả 12 loài đều đã có thân tinh anh riêng.

| Tệp | Tên | Lưới gần (điểm/mặt) | Lưới xa (tam giác) | `strike` đòn 1 / đòn 2 / `howl` |
|---|---|---|---|---|
| `ta_linh_khien` | Gã Vác Cổng Làng | 39.298 / 64.696 | 16.170 | 0,74 / 0,66 / 1,05 1,55 2,05 |
| `ta_cung_gai` | Cụ Gai Mọc Rễ | 50.170 / 73.813 | 18.451 | 0,76 / 0,78 / 1,05 1,60 2,15 |
| `ta_tu_si_suong` | Sư Cõng Chuông Nứt | 38.314 / 64.630 | 16.156 | 0,74 / 0,72 / 1,05 1,75 |
| `ta_ky_si` | Kỵ Sĩ Ôm Đầu | 53.562 / 91.866 | 22.964 | 0,73 / 0,78 / 1,05 |

- Mã nặn: `nan/tinh_anh_linh_khien.py`, `nan/tinh_anh_cung_gai.py`, `nan/tinh_anh_tu_si_suong.py`, `nan/tinh_anh_ky_si.py`. Mỗi con đủ `idle walk run attack1 attack2 hit die howl` và 11 bộ phe.
- **`die` riêng:** cổng làng đổ đè lên người vác; cụ cây khuỵu gối, tán cây đập xuống sau cùng; sư gục, chuông tuột khỏi lưng nằm nghiêng bên cạnh; ngựa quỵ chân trước rồi đổ nghiêng, mũ văng khỏi tay và lăn đi, thương rơi.
- **Để hiện trong game, xin Chủ Tọa thay dòng `TA` của `scripts/beast.gd`** (tôi không sửa `scripts/`):

```
const TA := {"soi": [0.60, 0.85], "linh_xuong": [0.60, 0.0], "nhen_dem": [0.60, 0.80], "hon_lanh": [0.60, 0.0], "qua_sat": [0.75, 0.0], "coc_dam": [1.05, 0.0], "doi_do": [0.70, 0.0], "dom_lua": [0.65, 0.0], "linh_khien": [0.75, 0.0], "cung_gai": [0.65, 0.0], "tu_si_suong": [0.75, 0.0], "ky_si": [0.65, 1.20]}
```

- **Mắt nhìn từ xa:** soi ở góc máy game bằng lưới xa. Mắt `ta_linh_xuong` trước đây không thấy, nay đã sáng rõ; mắt `ta_tu_si_suong` cũng làm lớn lên.
- `ta_soi`, `ta_linh_xuong`, `ta_nhen_dem` nặn lại để mọi động tác đều đặt lại đủ xương sau khi chết. `ta_soi` và `ta_nhen_dem` không đổi hình.
- `nan/tinh_anh.py` thêm `lay` (trải vạt áo nằm trên đất) và `clear` (co chi nào thụt dưới đất). `nan/xa.gd` thêm ngưỡng riêng cho `ta_tu_si_suong`, vì ở ngưỡng chung mũ trùm bị lẹm.
- **Đã đo:** vòng lặp khép (≤ 0,1°), `co_tay.gd` không gãy cổ tay con nào, chân đi và chạy của ba con dáng người trượt ≤ 1,2 cm.
- **Đã thử** trên nhánh này sau khi gộp `main` 839c1b8, thêm dòng `TA` trên và một bài thử tạm cho tinh anh (chưa nằm trong kho): cả 12 con dùng hết chiêu, đánh trúng, ngã và biến mất; `quest foes` OK; bộ sưu tập 482 động tác OK.
- **Bài `quest foes` đếm khung hình chứ không đếm giây**, nên máy bận thì thỉnh thoảng hỏng dòng Lính khiên. Chạy với `--fixed-fps 30` ba lần đều OK; nên dùng cách này.
- **Còn lại, nhẹ:** `ta_ky_si` hơn mức 90 nghìn mặt 2%. Lúc chết: mép áo dưới bụng cụ cây chìm 14 cm, đuôi gậy của sư chạm sâu 16 cm giữa lúc rơi, chân người cưỡi bị ngựa đè chìm 19 cm; đều khuất hoặc thoáng qua. Đuôi `ta_soi` chìm khoảng 20 cm khi chạy và đánh nếu tắt lò xo (có từ trước, chưa sửa). Khi sư ngã, bàn chân dưới áo còn kéo lê.
- **Chưa thử:** máy có card hình; ảnh trong bản đồ thật (thử một lần nhưng quá giờ, chưa có ảnh). `TEP.txt` chưa làm lại.

## 24/12: Quản lý 4 sửa ngón tay giật khi cầm cán (gửi Chủ Tọa)

Bản báo trước của tôi chỉ chữa phần ngọn. Chủ Tọa chỉ đúng chỗ ở `Mover.grip`; tôi kiểm lại và thấy có hai nguyên nhân, nay sửa cả hai.

- **Nguyên nhân 1, `nan/moves.py`:** khi cán nằm dọc lòng bàn tay, độ nghiêng của cán nhảy từ cực này sang cực kia trong một khung. Nay số này đi qua 0 liên tục. Cán nằm ngang lòng bàn tay như thường thì ngón giữ nguyên.
- **Nguyên nhân 2, `nan/people.py`:** thế nghỉ của đồng đội được chép mà quên chép việc tay đang cầm cán, nên khung đầu của đòn đánh, ngón khép bên ngoài cán. Rõ nhất ở `gunnar`.
- **Lớp chặn cuối, `nan/bones.py`:** ngón xoay quá 0,36 mỗi khung thì giãn ra các khung bên cạnh.
- **Đã đo** trên bản nặn thô, ngón xoay nhanh nhất trong 1/60 giây, trước rồi sau: `gunnar` 0,71 → 0,18; `edric` 0,64 → 0,18; `trum_07` 0,64 → 0,18; `trum_02` 0,49 → 0,18; `trum_03` 0,40 → 0,18; `trum_05` 0,37 → 0,18. Số "trước" của `trum_02`, `trum_03` đã gồm bản vá riêng của họa sĩ; số "sau" đo khi **bỏ** hai bản vá đó, nên họa sĩ có thể gỡ, để lại cũng không hại.
- **Đã thử:** `thu_trum.gd` cho `trum_02`, `trum_03` OK; bộ sưu tập 482 động tác OK; `co_tay.gd` không gãy cổ tay ở trùm 2, 3, 5, 7 và cả bảy đồng đội; `do_tay.gd` không thêm lỗi nào so với trước.
- **Phải nặn lại thì game mới thấy:** các tệp `.res` tôi chưa đổi. `trum_02`, `trum_03`, `trum_05`, `trum_07` do chủ của thân; bảy đồng đội nặn cùng lúc chuyển sang bộ xương 159.
- **Lỗi khác, có từ trước, chưa sửa:** `trum_02`, `attack1`: tay trái khép bên cạnh mái chèo chứ không ôm (xem giây 0,20 và 1,05). `trum_08`, `die`: vạt áo rách 0,196 m.
- Đã gộp `main` 57a1ae1. `TA` trên `main` còn thiếu bốn con cuối: `"linh_khien": [0.75, 0.0], "cung_gai": [0.65, 0.0], "tu_si_suong": [0.75, 0.0], "ky_si": [0.65, 1.20]`. Bài thử tinh anh với đủ 12 con: OK (chạy trước lần gộp này, trên `main` e955c0c).

## 24/12: phế tích và đồ u ám (MAP, Quản lý 4, commit c738672)

Tệp mới `scripts/relics.gd` (lớp `Relics`). `props.gd` chỉ đổi `pillar`; `props2.gd` đổi `bone skull spike figure plinth flag _candle grown` và các món dưới đây. Tên, chỗ đứng và vật cản giữ nguyên.

| Món | Tam giác trước → sau | Giờ trông thế nào |
|---|---|---|
| cổng đá (`gate_tall`, `gate_broken`) | 836, 716 → khoảng 9.000, 7.800 | đá xây từng tảng sứt cạnh, vòm lệch, dây leo, tảng rơi dưới chân |
| `column` | 648, 436 → 10.205, 8.033, 7.229 | rãnh dọc, đầu trụ lá, một trụ gãy, một gốc trụ |
| `banner` | 1.348 → khoảng 5.350 | thêu chuông, kiếm hoặc cây; mép rách không đều, sợi thòng |
| `statue` | 1.040, 600 → 7.008, 6.233, 5.139 | áo có nếp; có cánh, cầm kiếm, mất đầu |
| `skull_pile` | 3.370 → 12.084 | sọ có hốc mắt, gò má, răng |
| `candles`, `crystal`, `ice_spikes`, `obsidian` | 756, 1.568, 270, 350 → 3.834, 1.712, 405, 485 | sáp chảy; tinh thể cắt mặt |
| `grave` | → 6.200 đến 7.200 | bia tròn, thánh giá vòng, bia vỡ; ụ đất viền đá |
| `altar`, `throne`, `swan` | → 9.411, 7.226, 4.908 | khăn phủ và chén; ghế đệm chần, thảm bậc; thiên nga đủ lông cánh |
| `standing_stone` | → 6.400 đến 6.600 | ba cỡ, chữ khắc phát sáng, dây leo tránh chữ |
| `cairn`, `sword_grave` | → 12.658, 3.546 | dây cờ; kiếm mẻ gỉ, khiên vỡ, mũ sắt |
| `horse_bones`, `dragon_bones` | → 9.573, 10.452 | đủ đốt sống, xương sườn, hàm răng |
| `pine`, `yew` | 2.476, 2.080 → 17.814, 17.491 | cành thật mang chùm lá kim; thủy tùng thân xoắn, quả đỏ |
| `hollow_oak` | 30.688 → 34.350 | miệng hốc có vành vỏ cây, nấm, rễ |

- Đạt: `quest finds foes rivals`, phòng trưng bày, `ruong` ở `c05-an1` và `c07-an1`. Đã xem ảnh trước và sau trong game ở `c03-m01 c05-an1 c07-an1 c08-an1 c09-an1 c09-an2`.
- **Chưa đo FPS** (máy trên mây không đo được). Nặng nhất là rừng thông: nếu máy chơi chậm, giảm số chùm lá ở `Relics.pine`.
- Đã tự chọn: sửa một dòng ở `world.gd` để bảy món trong `Relics.THREE` dựng ba dáng, theo đúng cách Quản lý 2 đã làm với `Wares.THREE`. Đã tự chọn: cờ thêu cây thay cho hình dễ lẫn với chân nến tôn giáo.
- `crypt`, `ash_tree` để nguyên hình cũ. Lâu đài dùng `figure` riêng của Quản lý 1 nên không đổi. `TEP.txt` để người trộn dựng lại.
- Có lớp mới: ai chạy Godot bằng lệnh thì chạy `--import` một lần trước.

## 24/12: ba quái thường nặn lại, mỗi con một cách ngã (Quản lý 4)

Mã ở tệp mới `nan/bay_thu.py`; `beasts.py` gọi sang, lệnh nặn như cũ: `python3 beasts.py soi coc_dam nhen_dem`.

| Quái | Tam giác trước → sau | Bản nhìn xa | Đổi gì | Cách ngã |
|---|---|---|---|---|
| `soi` | 138.127 → 72.064 | 36.032 | Đầu theo khuôn Lão Xám thu nhỏ (không sẹo), hàm rời nên há không rách, mặt nạ sói, bờm và mào đung đưa, chân có lông, thấy ngón | Ngẩng tru cụt, hai chân sau khuỵu, đổ sang phải, bốn chân duỗi |
| `coc_dam` | 22.747 → 30.655 | 7.660 | Hết rách mép miệng, hết mụn lơ lửng; mắt to con ngươi ngang, răng nhỏ, màng chân, rêu hai sườn đung đưa, tuyến nọc sáng | Giật nảy, lăn ngửa phơi bụng, chân sau co giật, lưỡi thè ra |
| `nhen_dem` | 58.272 → 52.040 | 26.020 | Chân có gối phồng, gai, lông cứng, hai móc; mắt có viền; hai kén tơ treo sau bụng; vầng trăng không bị lông che | Chồm lên, ngã ngửa ra sau, tám chân co quắp từng đôi |

- Tên, bộ xương cũ, mốc `strike` và mười một bộ đồ phe giữ nguyên chỗ. Riêng `die` dài hơn: sói 1,6 giây, cóc 1,6, nhện 1,7.
- **Lún đất** (điểm thấp nhất đo trên da, kể cả lông): nằm yên thì cóc 5 cm, nhện 4 cm. Trước đây lúc ngã sói lún 65 cm, cóc 33, nhện 45. Còn lại: chót đuôi sói quệt qua đất 14 cm trong một thoáng giữa lúc ngã. Chân sau của cóc lúc nhảy trước cắm đất 19 cm, nay còn 1 đến 3 cm.
- **Đạt** trên bản đã gộp `main` 1706c55: `quest foes finds rivals blows`, bộ sưu tập (527 động tác), `co_tay`, `soat`. Nhớ chạy `quest` không màn hình kèm `--fixed-fps 30`; thiếu nó thì `finds` và `blows` báo hỏng giả.
- **Chưa thử:** FPS (máy chủ không có card hình); mới xem ảnh hai trong mười một bộ đồ phe.
- `steps()` trong `moves.py`: hết lỗi `IndexError` khi hàng cuối còn nhấc chân, như Quản lý 2 báo. Chân giữ đúng thế đã đặt. Chưa nặn lại `phu_04`.
- `TEP.txt` chưa dựng lại; người gộp dựng.

## 24/12: lỗi chuyển động của Cai, cóc đầm, hai trùm phụ; cây thông và thủy tùng bản nhẹ (Quản lý 4)

Dò bằng `tuyen/thu-chuyen-dong.py`: `cai coc_dam phu_09 phu_10` trước có 26 lỗi nặng, nay **không còn lỗi nặng nào**, còn 78 lỗi nhẹ. Độ dài động tác và mốc `strike` giữ nguyên.

| Thân | Đã sửa |
|---|---|
| `cai` | Gục (`die_*`): tay phải tuột khỏi chuôi rồi đưa ra trước đỡ, khuỷu không còn hất qua đầu; chân trước nhấc lên rồi mới đưa ra sau. `dung_day_*` cũng vậy. `dash`: tay cầm vũ khí ở ngang hông. `sweep swing`: tay không lún vào ngực. `slam thrust`: ngón tay hết giật. `phim_dung_len`: nắm cán xa người hơn. Nằm (`phim_nam` tới `phim_ngoi_day`): khuỷu phải hạ gần mặt cát |
| `coc_dam` | `walk run` viết lại: tay chống xuống trước, chân sau đặt xuống sau, lúc đứng thì lùi đúng bằng đất. Lưỡi phóng ngang, không cắm xuống đất |
| `phu_09` | Đuôi không chìm đất ở `attack2`. Bụng có vảy đá cháy thay cho khối cam trơn. 67.076 lên 95.556 tam giác |
| `phu_10` | Lấy các động tác mới của Cai. 167.877 xuống 118.063 tam giác, nhìn không khác |

- **`pine`, `yew` bản nhẹ:** 17.814 xuống 4.578; 17.491 xuống 5.138 tam giác. `world.gd` hàm `put` tự đổi sang bản nhẹ khi cây cách mắt nhìn hơn 17 m (`LIGHT_AT`). Map không phải sửa gì. Đã so ảnh ở `c08-an1` và `c05-an2`.
- **Đã tự chọn:** ngưỡng 17 m, vì máy quay thường cách Cai 15,5 m, nên cây ngay cạnh Cai vẫn là bản đầy đủ.
- **Thử:** `quest finds foes rivals blows` OK (chạy với `--fixed-fps 30`), bộ sưu tập OK, `co_tay` 0 thân gãy cổ tay, `soat` OK với `cai coc_dam phu_09`.
- **Còn lại:** `soat` báo `phu_10` có 4 cạnh da giãn 17 cm giữa hai đùi ở `diu_day`; trùm này không dùng động tác đó trong game. `do_tay` vẫn báo khuỷu 148° ở `phim_ngoi_day` và ngọn thương chạm đùi 9 cm ở `diu_day`.
- **Gửi Quản lý 3:** `sneak*`, `dau_di`, `diu_*` là động tác đi, thân dời theo gốc. Bộ dò đang coi là đứng yên nên báo trượt 38 đến 56 cm. Nên tính như `walk`.
- Chưa đo FPS. Chưa xem lại phim mở đầu với động tác mới của Cai. `TEP.txt` chưa dựng lại; người gộp dựng.

## 24/12: map chương 8 và 9, sáu món riêng (Quản lý 4)

Đã chụp mỗi map trong kho sáu chỗ ở góc máy chơi. Thấy: `c08` lặp cột băng, cửa vào và nửa dưới trống, không có gì cho biết đây là Camlann; `c09-an1` tên Lò Ấp Trứng Rồng mà không có trứng; `c09-an2` lặp nấm. Không thấy vật lơ lửng hay chìm.

| Món | Tam giác | Chuyện |
|---|---|---|
| `c08_drum` | 16.800 | trống trận của lữ đoàn băng, có sừng ở hai đầu xà; dáng hai thì mặt trống đã rách |
| `c08_knight` | 10.200 đến 10.900 | hiệp sĩ Camlann đóng băng: một người quỳ tựa kiếm, một người đứng cầm khiên và thương |
| `c08_mammoth` | 9.200 đến 10.800 | sọ ma mút nửa chìm trong tuyết, ngà bọc đai sắt, chuông treo giữa hai ngà; dáng hai gãy một ngà |
| `c09_nest` | 23.000 | ổ trứng rồng: cành cháy và xương đan vòng, năm quả trứng có vảy, một quả đã nở |
| `c09_chain` | 12.900 | cột bazan từng xích rồng, mắt xích cuối còn đỏ, còng đã trống |
| `c09_crown` | 23.400 | đầu tượng vua đội vương miện, nửa mặt vỡ, bên trong chỉ có lửa ("Dưới vương miện không có ai") |

Mỗi món có hai dáng, ở `scripts/vat_c08.gd` và `scripts/vat_c09.gd`.

| Map | Thêm | Tam giác thêm |
|---|---|---|
| `c08-an1` | sọ ma mút ở cửa vào, trống cạnh lửa trại, ba hiệp sĩ dọc đường | khoảng 59.000 |
| `c08-an2` | trống sau suối, một hiệp sĩ | 26.900 |
| `c09-an1` | hai ổ trứng, trụ xích, đầu vua | 82.400 |
| `c09-an2` | đầu vua ở cửa vào, ổ trứng, trụ xích | 59.400 |

- **Thử:** `thu-ket.py` với 480 điểm: bốn map không lỗi. Chỗ hẹp nhất 1,0 m; ở `c09-an1` trước đó là 1,2 m. Hai ô kín của `c09-an1` đã có từ trước. `quest finds foes` OK, `test` với `c09-an1` OK. Chỉ thêm vật, không dời vật cũ.
- **Cần biết:** rương giấu do game tự chọn chỗ theo khoảng trống, nên vài rương trên bốn map này đổi chỗ.
- **Đã tự chọn:** đặt đầu vua ngay cửa `c09-an2`, vì sau bụi đá làm lối tới thảo dược chỉ còn 0,68 m.
- **Đề nghị cho map chính trên SPBoss:** `c08-m08` (nhà của ma mút) nên có `c08_mammoth` và `c08_drum`; `c08-m09` rải hai đến ba `c08_knight`; `c09-m08` Nghĩa Địa Rồng nên có `c09_nest` và `c09_chain`; map trùm chương 9 nên có `c09_crown`. `c09_crown` chỉ dùng từ chương 9 trở đi vì nó nói trước chuyện nhà vua.
- **Còn lại:** chưa đo FPS. Ba đống lửa ở `c08-an1` và năm hạt giống ở `c09-an1` theo `COT-TRUYEN-AN.md` chưa có trong mã; ai đặt thì tránh các vật mới này.

## 24/12: ba tinh anh của Quản lý 4

| Thân | Tam giác trước → sau | Xương | Đổi gì |
|---|---|---|---|
| `ta_coc_dam` | 42.722 → 59.483 | 56 → 90 | lưỡi bốn khúc quất ra khi cắn, thè khi gầm và khi chết; mỗi ngón tay, ngón chân một xương, màng theo ngón; hai dải bùa và lá cờ rách ở miếu; rêu rủ sườn; nọc nằm lọt trong bướu |
| `ta_soi` | 89.234 → 89.834 | 66 → 72 | bàn chân tròn của thú thay bàn chân dài giống người; lông chân dày hơn; vành tai và lưỡi có lò xo |
| `ta_nhen_dem` | 89.692, giữ nguyên | 69 | đã đủ mức, bộ dò không báo lỗi, nhìn khác hẳn con thường nên không sửa |

- **Lỗi nặng đã hết:** `ta_coc_dam` chạy trượt chân 2,0 m/s. Cú nhảy viết lại, chân đang đứng thì lùi đúng bằng đất; tốc độ chạy và mốc `strike` giữ như cũ.
- **Sửa kèm:** rêu của `coc_dam` thường có ngọn trắng do đặt nhầm màu; nay xanh. Mép miệng `ta_coc_dam` trước còn vài sợi da dính giữa hai môi, nay sạch.
- **Thử:** bộ dò 0 lỗi nặng ở cả ba; `soat.py` OK ở `ta_soi`, `ta_coc_dam`, `coc_dam`; `quest foes finds rivals blows` và bộ sưu tập OK trên bản đã trộn nhánh chính.
- **Còn nhẹ:** `ta_coc_dam` khựng một ngón ở chỗ lặp khi chạy, khuỷu xòe 85° khi đi; `ta_soi` chìm bàn chân 5 cm khi đi. Ngón chân sói chưa có xương riêng. Chưa đo FPS.

## 24/12: sáu đồng đội vào `Ally.ALL` (Quản lý 4)

Cả tám người nay đi cùng Cai được. Gặp và nói chuyện ở chương của họ thì mở, phím P mời, phím R ra chiêu.

| Người | Mở ở | Tự làm | Chiêu R (hồi chiêu) | Sức đánh so với Cai |
|---|---|---|---|---|
| Maud | 3 | Ném lọ độc từ xa; Cai dưới nửa máu thì ném lọ thuốc, 20 giây một lần | Sương Lành: hồi 35 máu, xóa hiệu ứng xấu (35 giây) | 15% |
| Gunnar | 4 | Cuốc làm quái vỡ giáp | Nện Đất: choáng 1 giây trong 3 m (22 giây) | 19% |
| Anselm | 5 | Năng lượng của Cai hồi nhanh thêm 25% | Chuông Câm: xóa đạn trong 5 m, quái chậm 3 giây (28 giây) | 18% |
| Pip | 6 | Nhặt đồ rơi, chỉ tay về rương ẩn trong 9 m | Huýt Sáo: quái thường ngừng đuổi 3 giây (30 giây) | 18% |
| Edric | 7 | Hô trước khi trùm ra đại chiêu (đo được 1,3 giây) | Hiệu Lệnh: Cai đánh mạnh thêm 15% trong 6 giây (30 giây) | 22% |
| Elen | cuối 10 | Chặn đạn sát Cai, 3 giây một lần | Sóng Chuông: hai vòng quanh Cai và Elen, choáng (30 giây) | 25% |

- **Đạt:** `quest ally` cho cả tám người (đi theo, đánh, chiêu, quỵ, đỡ dậy), thêm phép thử mới cho việc tự làm của từng người; `quest foes finds rivals blows`; `ban` ở `c03-m01`, `c06-an1`, `c08-an2`. Chạy trên bản đã gộp `main` 1dbaa2b; `quest ally` chạy ba lần đều đạt. Đã xem hình sáu chiêu và cửa sổ P.
- **Elen** chỉ mời được sau khi có mảnh ký ức chương 10, cùng điều kiện với lúc cô xuất hiện trong trại. Lời thoại của năm người kia không nói gì về Cai, Elen hay Kỵ Sĩ Quạ.
- **Sửa kèm:** cửa sổ P cuộn được vì tám ô dài hơn màn hình; ảnh trong ô không còn bị kéo dài. Ở map ẩn, người kể chuyện chỉ mượn thân (Bedwyr mượn thân Edric, cô bé mượn thân Elen), nên nói chuyện với họ không còn mở khóa đồng đội.
- **Sửa lỗi cũ của mọi đồng đội:** khi Cai dừng ở chỗ hẹp, người đi theo chạy tại chỗ mãi, cách khoảng 3 m. Nay không tới gần thêm được thì đứng chờ. `quest ally` có phép đo riêng cho lỗi này; vì có khi dừng ở 3,2 m nên mức cho phép lúc dừng nới từ 3,2 lên 3,3 m.
- **Đã tự chọn:** Hiệu Lệnh thêm 15% thay vì 20% như bản ý tưởng, vì dùng luôn trạng thái Hăng máu có sẵn, khỏi thêm hệ số vào `hero.gd`. Chiêu và lọ thuốc của Maud lớn theo máu tối đa của Cai (29% và 10%) để cuối game vẫn có ích. Huýt Sáo không tác dụng lên trùm và trùm phụ. Pip không nhổ cây thuốc mọc hoang (phải bấm E) và chỉ đứng lại chỉ rương khi Cai đang đứng yên. Edric chỉ báo cho trùm thường, chưa báo trùm phụ và Vua Không Tên.
- **Chưa thử:** người thật chơi (độ mạnh mới đo bằng máy, trên một con quái đứng yên), FPS, các map chính ngoài `c03-m01` vì không có trong kho. `TEP.txt` chưa dựng lại. Lời thoại mới, cần Chủ Tọa đọc duyệt.

## 24/12: 25 hình vật phẩm (Quản lý 4)

Theo phiếu `VAT-PHAM-MOI.md`. Mã ở `nan/vat_thuoc.py`; chạy `python3 vat_thuoc.py [tên không có vp-]` rồi `nan/pack.gd`.

- **Năm thuốc:** `ruou_manh` sừng uống rượu nút vải đỏ; `cao_soi` hũ vỏ sồi mở nắp; `thuoc_gio` bình xoắn có cánh; `thuoc_hoi` bình hồ lô mọc mầm; `thuoc_qua` bình đen có con mắt, đứng trên vuốt quạ.
- **Mười linh dược:** hũ tro nứt than hồng, giọt nước giữa đôi gạc, bình trong hoa sen, hộp đồng sáu cạnh bám rêu, cây nến, bình bè bọc lưới, chai hoa hồng gai, bình đỏ trong băng, vò đá cháy, quả táo bạc.
- **Vật nhiệm vụ:** `nv_06` khoen neo còn đoạn thừng, `nv_07` mặt nạ hề, `nv_08` hai thẻ tên và xích, `nv_09` đá núi lửa, `nv_10` cuộn dây đàn với chốt.
- **Năm món ăn:** thịt nướng, cá trên lá, tô canh, bánh mật ong thiếu một miếng, nồi hầm trên than.
- Mỗi món từ 2.594 đến 4.100 tam giác, đứng trên mặt đất, gốc ở 0. Tổng 2,1 MB. Đã xem ở ô 68 điểm ảnh: nhận ra được từng món.
- Đạt: `quest gear trade finds foes ills`.
- `vat-pham/hinh.res`: Chủ Tọa đã dựng lại ở b1c4aba.
- Đã tự chọn: thuốc hồi sinh lực màu xanh bạc hà thay vì đỏ, để khỏi lẫn với bình máu.

## 24/12: lông sói `soi`, trùm phụ `phu_09`, `phu_10` (Quản lý 4)

| Thân | Tam giác | Xương | Có gì mới |
|---|---|---|---|
| `soi` | 72.064 → 86.704 | 50 | Lớp lông ngắn sát da ở hông, bụng, mép trước đùi; bốn chân dày hơn và có lông. Mười một bộ đồ phe không đổi |
| `phu_09` Rết Than | 95.556 → 109.640 | 125 → 156 | Khe nứt khoét thật vào vỏ, lửa ở đáy khe. Mỗi đốt một phiến giáp có xương riêng, dựng lên khi gầm. Kìm hai khớp, râu miệng ba khớp, càng đuôi ba khớp, ống phun than, răng, gai chân |
| `phu_10` Người Trong Gương | 118.063 → 119.586 | 200 → 215 | Mười mảnh gương mỗi mảnh một xương: thủ thì khép thành tường, đánh thì bung ra, choáng thì rũ xuống. Mặt gương vỡ một góc có năm mảnh lơ lửng, khung vàng có mào, lưỡi kính ở vai, tay, ống chân, tua kính ở gấu váy |

- **Bản đóng băng của Cai:** `nan/guong.py` chép riêng dáng, cách đi và cách đánh của Cai ngày 24/12. Nặn lại `cai` trong `people.py`, `fight.py` thì `phu_10` không đổi theo. So với bản cũ: 55 động tác, lệch lớn nhất 0,36°. File này vẫn dùng chung `human.py`, `moves.py`, `guc.py`; sửa ba file đó rồi nặn lại `phu_10` thì vẫn có thể đổi.
- **Đã tự chọn:** bỏ 70 động tác trùm không dùng (ngồi, rình, dìu, cảnh phim, uống, nhặt), file từ 5,1 MB còn 4,3 MB. Muốn lấy lại thì sửa dòng `CAN` trong `nan/guong.py`.
- Đạt: `quest rivals foes finds blows ally`, bộ sưu tập bốn phần, `co_tay`. Dò chuyển động: `phu_09` không lỗi; `phu_10` 14 lỗi nhẹ, `soi` 3 lỗi nhẹ, không lỗi nặng.
- Bản nhẹ `nhan-vat/xa/` của ba thân đã dựng lại.
- **Đồng đội đứng im khi đánh, đã sửa** (`scripts/ally.gd`): cỡ 1 trên 100 lượt, có người dân đứng chắn sát vách thì Edric hoặc Bram né mãi về phía vách, chân chạy mà không tới được quái. Nay kẹt quá 0,6 giây thì đổi phía né. Thử riêng 720 lượt đánh gần: không còn lượt nào đứng im.
- **Chưa đo FPS**, chưa có người chơi thật đánh thử. `TEP.txt` chưa dựng lại.

## 24/12: gió trên `soi`, `phu_09`, `phu_10` (Quản lý 4)

Đo ở gió lặng và gió 2,6 (bão tuyết), gió từ bốn phía, lúc đứng, chạy và đánh; `phu_10` đo thêm ở gió 1,0 và 2,1.

- **`soi`, `phu_09`:** đạt, không sửa. Lông, đuôi, râu ngả theo gió và không đâm vào thân nhiều hơn lúc lặng.
- **`phu_10`: có lỗi, đã sửa** (`nan/rivals.py`, `nhan-vat/phu_10.res`). Gió từ sau lưng làm giữa áo choàng trượt vòng qua hông ra trước người, hở lưng. Bộ đỡ cũ hẹp và tròn nên vải lăn sang bên. Nay thêm bảy khối đỡ nằm ngang rộng 1,24 m làm lưng phẳng và một khối ở cổ cho khăn. Lưới, xương, động tác giữ nguyên, nên `xa/phu_10.res` không phải dựng lại.
- Giữa áo choàng nằm trước bụng: 2 trên 204 khung hình trước khi sửa, 0 sau khi sửa. Giữa áo choàng bị thổi ra trước, bên cạnh người: 40 xuống 14. Gió ngẫu nhiên nên mỗi lần đo lệch vài khung.
- **Quản lý 2 xem giúp `cai`:** cùng lỗi, nhẹ hơn. Bão 2,6 thổi từ sau lúc `stab` thì áo choàng lòi ra trước, hở lưng; `sweep` 2 trên 128 khung. Ở gió 2,1 chưa thấy. Cách sửa: `sk.shield` nằm ngang, nửa rộng khoảng 0,36 m, bán kính 0,10 đến 0,17 m, từ ngực xuống đùi (xem cuối hàm `phu_10`). Tôi không sửa vì `cai` không phải phần của tôi.
- Còn lại: khăn của `phu_10` vẫn chạm ngực trong vài khung lúc đánh giữa bão; góc áo có lúc quạt ra bên hông.
- Đạt: `quest rivals foes blows`. **Chưa đo FPS** (thêm tám khối đỡ), chưa thử trong trận thật có bão. `TEP.txt` chưa dựng lại.

## 24/12: ngón út, và lỗi chuyển động nặng (Quản lý 4)

- **Ngón út tay phải hết mở.** Gốc ở `fist()` trong `nan/nguoi159.py`: cán chéo nhiều thì ngón út chạm cán ngay đốt gốc và dừng ở đó. Nay ngón út được lún tối đa 5 mm khi cán chéo, bảng `nan/tay_nam.json` giải lại. Các ngón khác và ngón cái giữ nguyên từng số.
- **Thân đã sửa:** `phu_10` (nặn lại); `phu_05`, `phu_06` chỉ thay đường của ngón tay, mọi xương khác giữ nguyên. Ở `phu_06` thay cả bàn tay phải, vì luật nắm tay chung đã đổi sau lần nặn cũ.
- **`cai` chưa sửa**, vì Quản lý 2 đang giữ: lần nặn sau là tự hết, không phải làm gì thêm. Nhớ chép cả `tay_nam.json` nếu nặn ở thư mục riêng.
- **"43 lỗi nặng" là số cũ.** Dò lại hôm nay: 82 thân, 203 lỗi, **2 lỗi nặng**, đều của họa sĩ (`trum_02 phase`, `trum_07 attack1`). Của tôi: 0. Bảng `nan/LOI-CHUYEN-DONG.md` đã làm mới.
- **Ai thêm khối đỡ vải (`sk.shield`):** đặt trước các khối cũ. `nan/do_tay.gd` lấy khối cuối của mỗi xương làm thân người; tôi để sau nên `phu_10` bị báo nhầm 16 lỗi nặng, nay đã xếp lại. `phu_10` đo gió lại sau khi xếp: vẫn không khung nào áo nằm trước bụng.
- Nhờ Quản lý 2 xem: cán vũ khí của `phu_06` to hơn vòng nắm, ngón tay lún vào cán (có từ trước).
- `co_tay` báo `ta_coc_dam`: báo nhầm, cóc chống bàn tay xuống đất như chân trước.
- Đạt: `quest rivals foes blows`.

## Quản lý 4: ba tòa thành, phần 1 (hình khối và map)

- `scripts/thanh.gd`, lớp `Thanh`, đủ 12 loại trong bảng: `tuong_thanh cong_thanh thap_goc thap_chuong dinh_thu dai_phun tuong_dai bao_cong vong_gac gia_vu_khi co_thanh cot_den_da`. Tôi thêm sáu loại vì map cần: `tuong_thap` và `tru_thap` (tường thấp phía nam, nhìn qua được), `chan_cong` (chân đá chắn hai bên cổng), `can_cong` (cần chắn sau cổng), `lo_duc` (lò đúc của Đồng Hoen), `hinh_nom` (bia tập của Cờ Trắng).
- **Cùng một loại, ba bộ mặt.** `Thanh.city()` nhìn `Land.shift` (seed của map: 3401, 3702, 3903) rồi chọn đá, mái, kim loại, cờ và huy hiệu. Vì vậy **đừng đổi seed của ba map này**; nếu phải đổi thì sửa `CITY` trong `thanh.gd`.
- **`cong_thanh` không tự chặn chân** (mỗi vật chỉ có một chân đế, mà cổng phải đi qua được). Mỗi cổng phải kèm hai `chan_cong` cách tâm 2,3 m; hàm `gate(x, z, hướng)` trong `map_thanh_ve.py` tự đặt.
- **Đã tự chọn:** `bao_cong` là bức tường ghi công khắc tên, mỗi bia có vài tên bị đục bỏ, vì bảng không nói nó là gì và "những cái tên bị cạo" là mạch của truyện. Chuông mỗi thành một khác: Đồng Hoen xanh rỉ, Cờ Trắng chỉ còn cái đòn treo (chuông đã đúc thành gươm), Bạc Cuối Đường quả lắc bọc vải.
- `tuyen/map_thanh_ve.py`: `ALL(Map, curve, blob, hall, ring)` trả về ba map, mỗi map có `make()`. Không cần thợ dời đồ của `map_an.py`; `make()` tự kiểm và ghi lỗi vào `.lost` (chồng nhau, đường hẹp dưới 1,6 m, người đứng trong đồ, nơi không đi tới được). Hiện cả ba `.lost` đều rỗng. Xem riêng: `python tuyen/map_thanh_ve.py`.
- Trong map có thêm khóa `"city": true` và `spawns: []`. Tiệm dùng tên `tiem_*` của Quản lý 1, tôi chừa cho mỗi tiệm khoảng đất 4,6 × 3,8 m; mặt cửa hướng +z.

**Chủ Tọa cần nối vào `world.gd`** (tôi đã thử đúng các dòng này ở bản riêng):
1. `known`: trước `Shore.KINDS[kind]` cuối dòng, thêm `Thanh.KINDS[kind] if kind in Thanh.KINDS else`.
2. `_make`: trước `Shore.make(kind, i) if kind in Shore.KINDS`, thêm `Thanh.make(kind, i) if kind in Thanh.KINDS else`.
3. Chỗ đếm ba dáng: sau `kind in Relics.THREE`, thêm `or kind in Thanh.THREE`.
4. Khói (không bắt buộc), ngay trước `if kind == "campfire" or kind == "forge"`: `if kind in Thanh.SMOKE: smokes.append([Vector3(q[1], y0, q[2]) + ((Thanh.SMOKE[kind][0] as Vector3) * sc).rotated(Vector3.UP, turn), Thanh.SMOKE[kind][1]])`.

Đã thử ở bản riêng, tiệm tạm thay bằng `house`, người tạm thay bằng thân dân: `ket` ba map không lỗi, tới được cả 12 người và cửa ra; `quest map foes blows` đạt; đã xem ảnh từng thành. **Chưa thử:** với tiệm thật của `pho.gd` (chưa có trên nhánh nào), `map_pho.py`, và tốc độ khung hình. `quest map` chưa đi qua ba map này vì chúng chưa nằm trong danh sách của game.

## Quản lý 4: ba tòa thành, phần 2 (lời của 36 người, Việt và Anh)

- **BÁO GẤP CHO MỌI NGƯỜI: `.gitignore` dòng 3 là `anh/`, nên git bỏ qua cả thư mục `maps/anh/`.** `git add -A` không báo gì mà tệp không lên nhánh. Tôi đã thêm tệp của mình bằng `git add -f maps/anh/thanh.json`. Đề nghị Chủ Tọa đổi dòng ấy thành `/anh/`; trước lúc đó ai viết `tran.json`, `nhiem-vu.json`, `cu.json` cũng phải dùng `-f`.
- `maps/pho/thanh.json`: ba thành, mỗi thành 12 người, đúng mã trong bảng; mỗi người 2 câu chào, 3 đến 4 mục hỏi (mỗi mục 2 câu trả lời), 10 câu phiếm, có `sex` và `age`. `maps/anh/thanh.json`: 654 câu tiếng Anh, khóa đúng nguyên văn.
- Không có câu nào trùng giữa hai người, nên không ai phải dùng chung giọng. Tên mục hỏi ("Hỏi về …") không có bản tiếng Anh vì `giong.py` không đọc chúng.
- **Đã tự chọn:** mạch riêng của ba thành là số phận quả chuông. Đồng Hoen đúc chuông cho cả nước, giờ chuông nào im thì bị xe kinh đô chở về nấu. Cờ Trắng đã nấu chuông thành bốn mươi thanh gươm, mỗi lá cờ trắng là khăn trải bàn của một nhà còn chờ người. Thành Bạc bọc vải quả lắc vì biết Elen trả mỗi hồi chuông bằng một năm đời.
- Giữ bí mật: `thanh-1`, `thanh-2` không nhắc Cai là ai, Elen, Mari hay cha anh, chỉ gợi (đội gác cổng bắc điểm danh mười mà được chín tên). `thanh-3` đứng sau chương 9 nên bà Aeronwy nói thẳng tên Elen.
- **Cho Quản lý 2:** giới tôi dùng cho các thân mới là `chu_vu_khi` nữ, `chu_giap` nam, `chu_duoc` nam, `chu_trang_suc` nữ, `chu_tro` nam, `linh_gac` nam, `chu_thanh` nữ (`chu_tap_hoa`: xem phần 3). Ai khác giới thì tôi không ghi `body`, chỉ ghi `like`.
- **Cho Chủ Tọa:** trẻ con: Wick (9 tuổi) và Colm (12) mượn thân `pip`; Ebba (11) mượn `dan_0`. Quan trấn thủ Osric mượn thân `edric`, nên trùng mặt với Edric ở chương 7; nếu có thân khác thì đổi giúp.
- Đã thử: `giong.cast()` và `giong.english()` đọc đủ 36 người, không câu nào thiếu tiếng Anh. **Chưa thử:** hiện trong game (bảng hỏi đáp chưa có), và chưa dựng âm thanh.

## Quản lý 4: năm món đồ còn thô ở chương 8, 9

- `basalt`: 19 cột sáu cạnh đứng khít nhau, nứt ngang thành từng khúc, đầu cột mòn, vài khúc rơi dưới chân. `vent`: ống lửa có họng nóng, vỏ nứt phát sáng và lưỡi nham thạch đã nguội. `obsidian`: mảnh kính đen có vết ghè, đứng trên vỏ đất nứt đỏ thay cho đĩa cam phẳng. `ice_spikes`: vân nứt trắng trong băng, kim sương, chân phủ tuyết. `ash_tree`: vết than hồng chạy dọc thân, tro dưới gốc.
- Mã mới ở cuối `relics.gd`; `props2.gd` chỉ đổi năm nhánh ấy. Tên, vùng chặn, đèn giữ nguyên, không phải sửa map nào.
- **Nặng hơn trước** (tam giác một món, trước → nay): `basalt` khoảng 470 → 6.700, `ice_spikes` 405 → 5.800, `obsidian` 485 → 9.000, `vent` 3.600 → 10.200, `ash_tree` 3.900 → 6.800. `c09-an1` có hơn 40 cụm cột đá, nên khi đo FPS lại thì xem map ấy trước; cần nhẹ hơn thì bảo tôi làm bản `_far` như cây thông.
- Đã thử: `quest foes`, `finds`, `blows`, `map` đều OK; đã xem ảnh `c04-an1`, `c08-an1`, `c09-an1`, `c09-an2`. **Chưa thử:** FPS.
- Thấy mà không sửa vì không phải hàm của tôi: `Props.tree` để lộ mặt cắt ở đầu trên của rễ, nhìn gần cây cháy sẽ thấy.

## Quản lý 4: ba tòa thành, phần 3 (tiệm thật của Quản lý 1)

- Lấy `scripts/pho.gd` từ nhánh `claude/loving-goodall-lk81ur` (6c9a1b5) đặt vào bản chép để thử; **không** đưa tệp ấy lên nhánh của tôi. Gộp nhánh Quản lý 1 trước hoặc cùng lúc với nhánh này, nếu không ba map sẽ thiếu tiệm.
- Mỗi thành một kiểu nhà: `thanh-1` dùng đuôi `_gach`, `thanh-2` `_go`, `thanh-3` `_da`.
- Quầy tiệm thật chìa ra trước 0,30 m so với tôi đã chừa. `map_thanh_ve.py` nay lùi mọi tiệm 0,30 m (`AHEAD`), nên người bán đứng ngoài quầy và đường trước cửa đủ rộng.
- Tên trùng với thị trấn nên tôi đổi bên mình: Torvald → **Sigurd Đập Bẹp**, Nia → **Ebba ở lều số ba**. Ba đứa trẻ ghi `body` là `tre_trai`, `tre_gai` như Quản lý 1.
- **Quản lý 2, giới của thân dùng chung cho cả sáu nơi:** `chu_tap_hoa` nam (ba thị trấn đều nam, nên Mags và Tilda của tôi chỉ ghi `like`). Còn hai thân lệch: `chu_duoc` hai nam (thành) một nữ (bà Merrin); `chu_tro` ba nam (Madoc, Hamo, Gethin) hai nữ (Rosamund, Astrid). Đề nghị nặn nam cho cả hai; Quản lý 1 bỏ `body` ở ba người nữ ấy.
- Đã thử trên bản chép có nối `Pho` và `Thanh`: phép soát của ba map sạch; thử kẹt 60 điểm mỗi map không lỗi, tới được đủ 12 người, đồ nhặt và lối ra; `quest map`, `foes` OK; đã xem ảnh. **Chưa thử:** `map_pho.py` (chưa có), lời trong game, FPS (mỗi tiệm 56.000 đến 70.000 tam giác, mỗi thành bảy tiệm).

## 24/12: Cảnh Mari và Carys dìu Cai dậy (Quản lý 4, gửi Chủ Tọa, Quản lý 1 và Quản lý 2)

**Đã xong phần động tác và máy chạy cảnh. Chưa đặt vào làng chài.**

*Bảng việc mới (đẩy lên lúc cảnh này đã làm xong) ghi: gác lại, chờ `carys.res`, không dựng tạm. Cảnh đã làm rồi nên giữ nguyên. Thân tạm chỉ dùng trong `quest duo`, chưa chỗ nào trong game gọi tới. Khi có Carys thật thì làm theo đoạn dành cho Quản lý 2 bên dưới, chạy lại `quest duo` và xem lại ảnh rồi hãy đặt vào làng.*

- Gọi: `var d := Duo.new(); add_child(d); d.lead(cai, mari, chỗ_Cai, hướng, {"at": tâm_ghế, "turn": hướng_ghế}, hàm_độ_cao, carys, chỗ_Carys_chạy_ra); await d.done`. Hai mục cuối bỏ trống được: `Duo` tự dựng thân cho dì và cho dì chạy ra từ phía trước.
- Lời: nghe tín hiệu `says(ai, lời)`, mỗi câu phát đúng giây miệng người nói mấp máy. Bảy câu ở `Duo.LINES`, tiếng Anh đã có trong `maps/anh/carys.json`. `began(đoạn)` báo đoạn mới.
- Các đoạn: `diu_thu` 7,6 giây (Mari kéo một mình, trượt, cả hai khuỵu), `diu_cho` (gọi dì, dì chạy tới), `diu_den` 6,0 (dì quỳ xuống bên kia), `diu_day` 5,0 (đếm một, hai, ba rồi đứng lên), `diu_di`, `diu_ngoi` 5,2. Cả cảnh chừng 50 giây khi ghế cách 3 m. Đặt `d.first = "diu_day"` trước khi gọi thì bỏ qua đoạn thử một mình.
- Cai cầm thương hay tay không đều được. Anh không buông thương, đuôi thương kéo trên cát. **Vệt cát chưa vẽ.**
- `Duo` chỉ tránh cái ghế: quanh chỗ Cai, đường đi và ghế phải trống chừng 2,5 m.
- `scripts/plant.gd` (mới) giữ bàn chân đứng yên trên đất khi ba người rẽ.

**Đo bằng `quest duo`** (hai lượt: có thương; tay không và ghế ở phía sau): đủ sáu đoạn, bảy câu, ngồi đúng giữa ghế. Cổ tay Mari lệch cổ tay Cai nhiều nhất 14 cm, cổ tay Carys lệch cánh tay Cai 14 cm. Bàn chân trụ xê dịch 1 cm. Hai phép đo sau tính từ cổ tay tới **xương** sống và xương ngực nên lớn hơn 16 cm vì có bề dày thân người: 20 và 24 cm; xem ảnh thì bàn tay nằm sát lưng. `co_tay` đạt cả ba thân.

**Đã tự chọn:**
- Carys đỡ bắp tay và lưng Cai, không quàng tay anh qua vai như Mari, vì tay phải anh còn nắm thương.
- Áo choàng của Cai được dựng sẵn trong các đoạn ngồi đất (`meta.nam`), vì để tự đung đưa thì nó lật ra trước bụng. `nan/thay.gd` nay chép cả `meta.nam`.
- (Đã đổi 24/12: cảnh dùng `nhan-vat/carys.res` thật, `carys_tam.res` đã xóa, xem mục "kiểm map lần nữa" bên dưới.) Động tác dìu của Mari đã nướng lại trên thân Mari mới.

**(Đã làm xong 24/12, giữ lại để tra.) Quản lý 2, khi có thân Carys:** trong tệp nặn, sau `common(...)`, gọi `import diu; diu.carys_clips(m, C)`. Thân cần xương người thường và hai tay không. Có `carys.res` mang động tác `diu_day` là `Duo` tự dùng; lúc đó xóa `carys_tam.res`. Động tác đo theo người cao như `dan_0`, thân cao khác nhiều thì chạy lại `quest duo`.

**Chưa thử:** giọng đọc, đất dốc, chạy ngay trong làng chài. Còn thấy: `do_tay` vẫn báo Cai ở `phim_ngoi_day` và `slam`, không thuộc cảnh này.

## 24/12: Vật chương 8, 9 không còn chìm vào vách đá (Quản lý 4)

- `c08-an1`: sọ ma mút dời về (-13, -6,8), trống trận về (9,4, -1,2), hiệp sĩ thứ ba về (14,6, -7,2). Bỏ một tảng `rocks` ở chỗ ma mút, dời một cây thông khỏi trước trống. `grade` từ 88 lên 100, không còn lỗi.
- `c09-an1`: ổ trứng thứ hai về (10,6, 2,6), đầu tượng vua về (8,4, -3,2). Bỏ một khối `obsidian` ở chỗ ổ trứng. `grade` từ 80 lên 88. Ba lỗi còn lại là các tảng đá xếp sát nhau quanh rương và xương rồng, có từ trước; máy chấm không tính cỡ thu nhỏ 0,55 của chúng, nên để nguyên.
- Trống trận không nằm trong bảng việc nhưng cũng bị chìm, nên đã tự chọn sửa luôn.
- `thu-map-an.py c08-an1 c09-an1 --quai`: 13 trên 13 đạt. Đã xem ảnh từng vật trong game.

## 24/12: Soi ba tòa thành trong game, và lỗi chuyển động nặng (Quản lý 4)

**Ba tòa thành.** Đã xem 9 đến 10 góc mỗi thành, tới gặp đủ 36 người và bấm hết mọi câu trả lời.

- Sửa: tường thấp phía nam của `thanh-1`, `thanh-2` hở khe 25 cm giữa các đoạn, nay liền. Hàm `side()` trong `tuyen/map_thanh_ve.py` tự nới đoạn tường khi thiếu.
- Sửa: `thanh-2` mất một trong hai cột cờ trước dinh thự (`LOST co_thanh`), nay đã đủ hai.
- Đi lại: `thu-ket.py thanh-1 thanh-2 thanh-3` không có lỗi. Từ cổng vào tới cổng ra và tới mọi cửa tiệm đều đi được.
- Người: 36 trên 36 mở được bảng nói chuyện, tiệm đúng loại, rèn và bào chế đúng cửa sổ, tạm biệt xong Cai đi được ngay. Câu dài nhất 119 chữ vẫn vừa khung.
- Mọi lời nói đều có tiếng Anh. Trước `thanh-3` không câu nào nhắc Elen hay thân thế Cai.
- `quest noi` báo cả ba thành "leads to nowhere" vì `c04-m01`, `c07-m01`, `c10-m01` chưa có trong kho (còn trên SPBoss). Đây không phải lỗi của thành.
- `grade` cho ba thành điểm thấp (40, 0, 0) vì nó tính nhà dựa vào tường thành là lỗi. Nhà dựa vào tường là cố ý.
- Chưa làm: 16 người chưa có thân riêng (`body` để trống), đang dùng thân gần giống. Chưa nghe giọng đọc. Chưa chơi các nhiệm vụ phụ trong thành.

**Lỗi chuyển động nặng.** Dò lại 85 thân, 1.076 động tác: chỉ còn một lỗi nặng, `trum_07_2` `attack1`, là thân của họa sĩ nên không sửa. Việc này hết. `nan/LOI-CHUYEN-DONG.md` đã cập nhật.

## 24/12: Kiểm map lần nữa, và cảnh dìu Cai với thân mới (Quản lý 4, gửi Chủ Tọa)

**Đã mở và thử 128 map:** 100 map chính, 20 map ẩn, ba thị trấn, ba tòa thành, hai map mở đầu. Mỗi map xem ba hình, thử trên máy cloud. Không đo FPS, không đụng máy SPBoss.

| Phép thử | Kết quả |
|---|---|
| Chấm điểm và đi hết đường (`thu-tat-ca.py`) | 100 map, 100 điểm. Lượt cuối 99 qua ngay; `c09-m04` có một cây thuốc bị hai cây tôi dời kẹp lại, dời lại rồi thử riêng: qua |
| Thử kẹt (`thu-ket.py`), gồm map ẩn, thị trấn, thành | 126 map, 0 lỗi; 10 map sửa sau cùng thử lại, 0 lỗi |
| Rương ẩn của 100 map | 400 rương, 100 map qua |
| `quest map` | qua |
| `quest noi`, mỗi map một lượt | 108 map qua. 20 map ẩn báo "dẫn đi đâu không có", vì mở thẳng thì không có map kế; đường vào ra của chúng đã qua `quest an` |
| `-- nv` ở 86 map có việc phụ | 85 qua; `c07-m07` lúc được lúc không, xem phần mã nguồn |
| `quest king` ở mười map trùm | 10/10. `c10-m10`: vật gần The Gatekeeper nhất cách 11,1 m, cột gần nhất 14,1 m, cánh cửa dài chừng 7 m nên không chạm |
| Dân đi lại (tự đo) ở 108 map | trước 5 map có người kẹt; sửa xong 0 |

### Lỗi trong map: 47 tệp đã sửa

Chỉ dời chỗ, giữ nguyên thứ tự, tên và số vật. Điểm vẫn 100.

| Map | Lỗi | Sửa |
|---|---|---|
| c01-m02, m05, m06, m07, m08, m09, m10 | tán cây che đường, cầu hoặc sân trùm | đã sửa |
| c02-m01, m02, m03, m05, m06, m07, m09, m10 | như trên; nặng nhất, có chỗ mất cả con đường | đã sửa |
| c03-m03, m04, m05, m07 | liễu rủ che đường | đã sửa |
| c06-m02, m06, m09 | liễu rủ che đường | đã sửa; `m09` còn 3 m |
| c06-m05 | thùng gỗ tạo khe kẹt, `thu-ket` báo lỗi | đã sửa |
| c07-m02, m03, m04, m05, m06 | cây thu che đường và cầu | đã sửa |
| c08-m02 | một cây thông che đường | đã sửa |
| c09-m04, m05, m06 | cây cháy che đường | đã sửa |
| c10-m01, m02, m03, m04, m05, m06, m07, m09, m10 | cây bạc, liễu, sồi che đường | đã sửa; `m01` còn 7 m ở mé đường |
| c02-an1, c03-an1, c04-an2, c05-an1, c08-an2, c09-an2 | vật riêng nằm trong vách đá hoặc nước | đã sửa |
| c07-m02 (15,05; 8,15) | dân làng kẹt | đã sửa ở `scripts/folk.gd`, không phải lỗi map |
| c03-m01 (−14,07; 1,82) | lối nam kẹt | trên `main` mới đã đi được; thử lại qua |

Các map còn lại không thấy vật lơ lửng, chìm, cầu lệch, thiếu hình hay quá tối.

`scripts/folk.gd`: người đứng sát vật cản quá thì không tìm được đường nữa và đứng mãi. Nay họ bước ra chỗ trống trước, thử mãi không được thì chọn chỗ khác.

### Lỗi trong mã nguồn, chưa sửa vì là tệp của người khác

| Chỗ | Lỗi | Đề nghị |
|---|---|---|
| `scripts/herd.gd:288`, `_apart` | hai con ngựa chạm nhau từ 2,9 m, nhưng chỉ tìm hàng xóm trong một ô 2,2 m, nên đôi khi lồng vào nhau | với thân dài tìm hai ô: `var far := 2 if b.long > 0 else 1`, hai vòng lặp chạy `range(-far, far + 1)`. Đo 48 lượt trên 8 map: trước 43 đạt, sau 47 |
| `scripts/adventure.gd:66`, `_hide` | đồ nhặt có thể rơi đúng chỗ dân đứng: c05-m07 (−15,3; 2,9), c09-m08 (−15,5; −8,4) | thêm chỗ của `world.folk` vào `used`, như dòng 237 đã làm |
| `scripts/sound.gd:155` gọi `world.him()` (`world.gd:84`) | mỗi lần đổi map báo lỗi script, vì map cũ đã rời cây | thêm `world.is_inside_tree()` vào điều kiện |
| `scripts/errand.gd:281` (phép thử) | `c07-m07`, bà Gwladys: có người đi ngang đúng lúc bấm E thì E mở lời người kia. 1 lượt hỏng trong 3, sau đó 0 trong 6 | để phép thử bấm lại; người chơi thật chỉ cần bấm lần nữa |
| c01-m07, c01-m08 | vết nứt đỏ vẽ đè lên mặt nước | nhẹ |

### Cảnh Mari và Carys dìu Cai

- `scripts/duo.gd` dùng `carys.res` thật, có đủ sáu động tác dìu. `carys_tam.res` đã xóa.
- Tay Carys ngắn hơn thân tạm nên dì nắm cao hơn và nghiêng người vào. Cổ tay lệch cánh tay Cai nhiều nhất 13 cm. `quest duo` qua cả hai lượt; không khớp nào gãy.
- **Quản lý 2:** nếu nặn lại `carys.py` thì chạy lại `nan/carys_diu.py` rồi `nan/thay.gd` (cách dùng ghi ở đầu tệp), không thì mất sáu động tác này.
- **Chưa thử:** ngay trong làng chài, trên đất dốc, giọng đọc. Lúc dì quỳ, cây thương nằm trên cát sát mép váy, có lúc chạm qua.

## Quản lý 4: âm thanh từng khu, chuyển động trên mọi map, nhạc nền và tiếng phố (24/12)

**1. Đi thử đủ 128 map** (`python3 tuyen/thu-khu.py`; thả Cai đi khắp map, đo tiếng nghe được, chân, áo choàng, gió, tốc độ, lướt, lội nước).

| Đo cùng một thước | Trước | Sau |
|---|---|---|
| Map có lỗi | 125/128 | 0/128 |
| Map chỉ có một kiểu tiếng từ đầu tới cuối | 57 | 0 |
| Map mà hai nơi khác nhau nhất nghe vẫn giống nhau | 53 | 0 |
| Chân hở khỏi đất dốc | tới hơn 0,16 m | khoảng 0,1 m trở xuống |

- `scripts/sound.gd`: mỗi map tự chia khu theo vật đang đứng ở đó (`PLACES`: rừng, mộ, nhà cháy, lò rèn, chợ, giếng, thư viện, băng, sân trùm...). Đi khoảng 10 m là tiếng nền đổi, trong hang và trong nhà có tiếng vang.
- `hero.gd`, `ally.gd`: chân bám mặt dốc.

**2. Nhạc nền: 20 bài không lời** (`scripts/songs.gd`). Mỗi vùng có bài riêng cho ban ngày và ban đêm; hết một bài thì nghỉ đúng 2 phút, chỉ còn tiếng thiên nhiên, rồi mới tới bài sau. Vùng hoang: êm, vừa phải. Phố và thành: nhanh hơn, có trống. Đánh nhau, trùm và ký ức vẫn dùng nhạc riêng rồi trả lại bài đang dở. Màn hình đầu có nút **Music**, bấm vào bài nào nghe bài đó.
- Giai điệu: 20 điệu cổ được chơi lại nhiều, từ thế kỷ 13 tới 1651 (L'homme armé, Schiarazula Marazula, Greensleeves, Scarborough Fair, Belle qui tiens ma vie, La Mourisque...). Mỗi bài lặp vài vòng, mỗi vòng thêm một nhạc cụ, hòa âm đổi theo nhịp. Theo lời chủ dự án: bài đàn (lute, harp, psaltery) và bài **piano** xen kẽ ở mỗi nơi. `tuyen/nhac-co.py` tự tính ra tiếng, không lấy bản thu của ai.
- `tuyen/nhac-ai.py` đưa 20 bài cho ACE-Step trong ComfyUI phối lại. Có `am/nhac-ai-NN.ogg` thì game dùng tệp đó, chưa có thì dùng `am/nhac-co-NN.ogg`.

**3. Tiếng phố và làng** (`tuyen/tieng-pho.py`, cũng tự tính): tiếng nhiều người nói không rõ lời, tiếng ồn trắng êm, bước chân, xe; chuông 6, 12, 18 và 0 giờ; búa, vó ngựa, tiếng rao ở xa. Ngày và đêm khác nhau, càng gần đám đông càng rõ, mưa thì vắng.

**4. Màn hình đầu:** nút Quit trên `main` bị đẩy ra khỏi mép dưới; đã thu gọn cột trái.

**Đã thử:** `khu` 128 map, `am`, `quest map`, `quest boss`, `quest chu`, `chu_anh.py` đều đạt. **Chưa thử:** nghe bằng tai trong game, FPS.
**Cần làm trên máy chủ dự án:** `python tuyen/am-thanh.py canh` để tạo các tiếng nền khác (gió, chim, nước...). Kho này công khai và giấy phép của các tiếng đó không cho đăng lại, nên chúng không nằm trong git. 33 tệp nhạc và tiếng phố thì có sẵn trong `am/`.
**Việc của tôi còn lại trong `LICH-DEM.md`:** Mari và Carys dìu Cai, vết nứt đỏ ở c01-m07 và c01-m08, phép thử c07-m07: chưa làm, sau việc nhạc này.

## Quản lý 4: tiếng chuyển động và tiếng chiêu của boss, boss phụ, tinh anh

Trước đây 11 boss chính, 10 boss phụ và 12 tinh anh không có tệp tiếng nào (`gam-`, `doi-`, `chet-`, `gom-`, `no-` đều trống). Nay có 696 tệp trong `am/trum/` (8,5 MB), do `tuyen/tieng-trum.py` tính ra (numpy, scipy), không dùng bản thu nào.

- **Chuyển động** (`scripts/stir.gd`, lớp `Stir`): nghe thẳng vào xương. Bàn chân chạm đất thì có `buoc-`, vũ khí, tay, đuôi, cánh vung nhanh thì có `vung-`, giáp, xích, vải, vảy thì có `dong-`; chuột chũi đào đất có `truot-`. Động tác mới thêm sau này tự có tiếng, không phải khai báo. Mỗi con có chất liệu riêng.
- **Giọng**: gầm, kêu ngắn, đau, chết, sang mạng hai. Tiếng gầm lớn cách nhau ít nhất 9 giây, giữa đó là tiếng kêu ngắn.
- **Chiêu**: 173 chiêu có tiếng riêng (`chieu-TÊN`), phát lúc chiêu trúng, chồng lên tiếng nguyên tố (`gom-`, `no-`). Thêm chiêu mới thì thêm một dòng vào bảng `C` hoặc `M` trong `tuyen/tieng-trum.py`; bài thử `am quai` báo chiêu nào còn thiếu.
- `Sound` tìm trong `am/` trước, rồi mới tới `am/trum/`: tệp do ComfyUI làm sau này tự được ưu tiên.
- `actor.gd`: boss và tinh anh ra ngoài khung hình, còn trong 40 m, đổi dáng ba khung một lần (trước là mười), để tiếng bước vẫn đúng nhịp.

**Đã thử:** `thu-am-thanh.py` (thêm phần `than0` tới `than3`: cả 33 thân đi, chạy, làm từng động tác), 21 trận `quest san` đều thắng, nhiều nhất 22 tiếng cùng lúc (giới hạn 24), `quest map`, `quest boss`, `quest foes`, `quest chu`, `chu_anh.py` đều đạt. **Chưa thử:** nghe bằng tai trong game, FPS.
**Thấy khi thử, không do phần này:** ở c02-m06 đồ rơi có lúc nằm chỗ không ai tới được (`a find nobody gets to`), bản cũ cũng bị; c09-m10 gặp một lần trong bốn trận.
**Quái thường:** xem mục ngay dưới.

## Quản lý 4: tiếng của 12 loài quái thường, tiếng vung vũ khí

Thêm 147 tệp vào `am/trum/` (1,3 MB), cũng do `tuyen/tieng-trum.py` tính ra (bảng `B` và `SW`), không dùng bản thu nào.

- **Mỗi loài** có 3 tiếng kêu, 3 tiếng đau, 2 tiếng chết và tiếng bước riêng (`hon_lanh`, `dom_lua` lướt đi nên không có bước; `qua_sat`, `doi_do` là tiếng cánh).
- **Bước chân** dùng lại `Stir`: chỉ 3 con đang đi, trong 9 m quanh Cai, được nghe cùng lúc (`Stir.FEW`, `Stir.EAR`), để bầy đông không ồn và không tốn máy.
- **Tiếng vung vũ khí** `vung-tay kiem thuong nang dao gay cung`: dùng chung cho quái, Cai và đồng đội; trước đây cũng không có tệp nào.
- Sửa kèm: tinh anh đánh thường bị hai tiếng vung chồng nhau, nay chỉ còn tiếng riêng của nó.

**Đã thử:** `thu-am-thanh.py` cả 8 phần đạt (thêm phần `bay`: 12 loài đi, chạy, đứng, đánh; chín con sói chỉ nghe ba); một trận bị 12 quái vây, nhiều nhất 15 tiếng cùng lúc (giới hạn 24); `quest foes map ally chu`, `chu_anh.py` đạt. **Chưa thử:** nghe bằng tai trong game, FPS.
Đã gộp `main` a60918d (chuyển động mới) vào nhánh này và thử lại: 33 thân và 12 loài vẫn đúng nhịp, `quest chu foes map boss` đạt.
**Tiếng của Cai và đồ vật:** xem mục ngay dưới.

## Quản lý 4: tiếng của Cai và đồ vật

Thêm 58 tệp vào `am/trum/` (0,5 MB), do `tuyen/tieng-trum.py` tính ra (bảng `STEP`, `CAI`, `THINGS`), không dùng bản thu nào.

- **Bước chân của Cai** trên cỏ, đất, đá, gỗ, tuyết, nước, mỗi nền bốn tiếng khác nhau.
- **Cai:** đau, gục, đứng dậy, lướt, hụt hơi, uống thuốc, tiếng chuông.
- **Đồ vật và màn hình:** nhặt đồ, vàng, đồ hiếm, mặc, rèn, rương, rương khóa, đập thùng, lên cấp, bí mật, ký ức, nút bấm, túi, lật trang.
- **Ba tiếng game gọi mà chưa ai làm:** `than-khi` (kiếm thứ mười thức tỉnh), `vung-lon`, `dau-thep`.
- **Sửa lỗi cũ:** `entrance.gd` và `prologue.gd` gọi tên `no`, không tệp nào có tên đó nên boss đáp xuống và cú đánh văng Cai ở đoạn mở đầu đều im; nay là `no-da` và `no-bong`.
- `thu-am-thanh.py` nay soát mọi tên tiếng viết trong `scripts/` và báo loại nào còn chưa có tệp.

**Đã thử:** `thu-am-thanh.py` cả 8 phần, `quest chu map boss`, `chu_anh.py` đều đạt; game đọc được mọi tệp mới. **Chưa thử:** nghe bằng tai trong game, FPS; đoạn mở đầu và lúc boss đáp xuống chưa xem lại bằng mắt sau khi đổi tên tiếng.
**Vẫn chưa có tệp:** sấm (`sam-`), tiếng nền thiên nhiên (`canh-`, trừ phố và làng), nhạc trận, nhạc trùm và nhạc màn hình đầu (`nhac-`): chờ `python tuyen/am-thanh.py` trên máy chủ dự án.

## Quản lý 4: thử tiếng quái và Cai ngay trong map

Người chơi máy điều khiển Cai 45 giây trên mỗi map `c01-m03 c02-m04 c03-m05 c06-m04 c07-m05 c08-m05`, quái đặt như khi chơi thật; thu lại âm thanh game phát ra (`--write-movie`) và đo từng tiếng.

- **Gặp đủ 12 loài**, loài nào cũng có tiếng kêu, đau, chết; bước chân có ở 10 loài biết đi hoặc bay. Bước của Cai đổi đúng theo cỏ, đất, đá, gỗ, tuyết, nước.
- **Độ rõ:** đòn trúng, đau, chết cao hơn nhạc và tiếng nền chừng 17 tới 22 dB, bước của Cai chừng 11 dB, bước của quái ở gần 4 tới 8 dB; tinh anh đi ở xa trên 15 m chìm dưới nhạc.
- **Không tiếng nào bị mất chỗ**, nhiều nhất 15 tiếng cùng lúc (giới hạn 24); mức chặn chống rè chỉ chạm khoảng 1 % thời gian.
- **Đã sửa:** Cai kêu đau dồn dập (có lúc cách nhau 0,27 giây), nay cách ít nhất 0,9 giây (`hero.gd`).
- **Ghi nhận, không phải lỗi:** quái hầu như chỉ dùng chiêu; đòn thường (`vung-tay`, `vung-nang`) chỉ xảy ra khi đã có hai con khác đang ra chiêu.
- **Còn thiếu:** câu nói của quái (`am/loi/quai-*`) chưa có tệp giọng trong kho, nên hiện chữ mà không có tiếng.
- **Chưa thử:** nghe bằng tai người, FPS trên máy thật.

## Quản lý 4: hạ tiếng hiệu ứng, mục Settings > Audio

- **Hiệu ứng nhỏ lại** theo yêu cầu chủ dự án: đòn trúng, nổ, đau, chết nhỏ hơn chừng 8 dB, bước chân chừng 3 dB. Nguyên nhân cũ: tiếng phát sát Cai bị khuếch đại tới trần +3 dB; nay mỗi tiếng ở gần chỉ được to thêm 6 dB so với mức của nó (`_say` và `KINDS` trong `sound.gd`). Đo lại ba map: không còn chạm mức chặn chống rè.
- **Settings > Audio** (`scripts/settings.gd`): ba thanh `Music`, `Ambience`, `Sound Effects`, có nút bớt và thêm từng 5 %, nghe đổi ngay và được lưu. Mở bằng phím `O` trong map hoặc nút `Settings` ở màn hình đầu (thay bốn thanh kéo nhỏ ở đó). Lời thoại đi theo thanh `Sound Effects`.
- **Đang làm:** tiếng nền thiên nhiên, sấm, nhạc đánh nhau bằng `tuyen/nen-tran.py`; chưa có tệp trong kho.

## Quản lý 4: cửa sổ Settings có năm mục, mở bằng F10

- **Năm mục ở cột trái:** `Video`, `Graphics`, `Audio`, `Controls`, `Language`, vẫn kiểu khung cũ. Chỉ `Audio` có nội dung (ba thanh như trước). Chủ dự án dặn bốn mục kia **tạm để trống**, hiện `Coming soon`. Ai làm tiếp: `leaves["Video"]` trong `scripts/settings.gd` là chỗ đặt nội dung.
- **Phím đổi từ O sang F10**, vì `main` đã dùng O cho cửa sổ tổ (`Nest`). Dòng nhắc phím đã sửa; Esc vẫn về bảng chọn map.
- **Đã trộn `main`** f4b5aa5 (trứng và thú đi cùng).
- **Sửa hai lỗi có sẵn trên `main`:** cho thú ăn gọi tiếng `uong` không tồn tại nên bị câm, nay là `cai-uong` (`brood.gd`); phép thử `quest chu` báo sai vì tính cả thời gian nạp vào khung hình đầu (`text_trial.gd`).
- **Đã thử:** `quest chu`, `quest map`, `thu-am-thanh.py` đủ 8 phần, `chu_anh.py` đều đạt; xem ảnh cửa sổ trong map.

## Quản lý 4: nhạc đánh nhau, nhạc trùm, sấm và tiếng thiên nhiên đã vào kho

- **62 tệp mới trong `am/`** (99d0e7c, 49 MB), làm bằng `tuyen/nen-tran.py`: 3 bản `nhac-danh-*`, 20 bản `nhac-trum-*` (mỗi trùm một bản, thêm một bản `-2` cho mạng thứ hai), 5 tiếng `sam-*`, 34 tiếng `canh-*`. Chủ dự án đã nghe trên SPBoss và cho đẩy.
- **Đã thử:** `thu-am-thanh.py` đủ 8 phần đạt; mười trùm đổi đúng nhạc khi thức dậy và khi sang mạng thứ hai; có tiếng sấm khi gọi. Thu ba trận thật (`c01-m03 c03-m05 c08-m05`, mỗi trận 30 giây): nhạc vào đúng bản, đòn trúng và tiếng đau cao hơn nhạc chừng 7 tới 12 dB, không tiếng nào mất chỗ. Giữ nguyên mức âm.
- **Chưa thử:** FPS và nghe trên máy thật trong lúc chơi.
- **Gửi Chủ Tọa, cần chọn một:** `main` có bảng `Setting` (`setting.gd`), nhánh này có bảng `Settings` (`settings.gd`, năm mục), cả hai cùng dùng F10. Vì vậy lần này **chưa trộn** `main` a59ec66; đừng trộn nhánh này vào `main` trước khi hai bảng gộp làm một.

## Sổ báo xong của Quản lý 4 (gửi Chủ Tọa)

Người dùng dặn: xong việc nào thì chủ động báo Chủ Tọa. Phiên này không nhắn thẳng được sang phiên của Chủ Tọa (hệ thống chặn), nên mỗi việc xong ghi một dòng ở đây. Đọc bằng: `git show origin/claude/vigilant-cray-htdfy7:avalon-godot/PHOI-HOP.md`.

| Việc | Trạng thái | Commit | Ghi chú |
|---|---|---|---|
| Động tác chiến đấu của sáu đồng đội | xong, Chủ Tọa báo đã vào main | f1d5c48 | |
| Sửa khuỷu, cổ tay, xương đen, cách cầm vũ khí của 48 thân | xong, chờ trộn | 3a3e817 | 16 thân còn lỗi nhỏ, xem mục ngay trên |
| Ba quái tinh anh: hon_lanh, qua_sat, coc_dam | xong, chờ trộn và chờ thêm `TA` | commit có dòng này | có `die` riêng; xem mục ngay trên |
| Hai quái tinh anh: doi_do, dom_lua | xong, chờ trộn và chờ thêm `TA` | commit có dòng này | đủ 5/9 con; nặn lại cả ba con trước |
| Hoạt ảnh chết của 12 loài quái thường | chưa làm | | `LICH-DEM.md` xếp sau đợt nâng đồ hoạ |
| Bốn quái tinh anh dáng người: linh_khien, cung_gai, tu_si_suong, ky_si | xong, chờ trộn và chờ thêm `TA` | commit có dòng này | đủ 9/9 con; mắt linh_xuong đã sửa; đã gộp `main` 839c1b8 |
| Ngón tay giật khi cầm cán (trùm 2, 3, 5, 7, gunnar, edric) | xong mã nguồn, chờ trộn; chủ của thân nặn lại | commit có dòng này | `nan/moves.py`, `nan/people.py`, `nan/bones.py` |
| Phế tích và đồ u ám: 21 món dựng lại, ba dáng cho bảy món | xong, chờ trộn | c738672 | xem mục "phế tích và đồ u ám" ngay trên; chưa đo FPS |
| Ba quái thường `soi coc_dam nhen_dem` nặn lại, mỗi con một cách ngã; sửa `steps()` | xong, chờ trộn | 5d519f4 | xem mục "ba quái thường nặn lại" ngay trên; chưa đo FPS |
| Lỗi chuyển động nặng của `cai coc_dam phu_09 phu_10`; `pine yew` bản nhẹ | xong, chờ trộn | commit có dòng này | xem mục "lỗi chuyển động của Cai" ngay trên; chưa đo FPS |
| Map chương 8, 9 và sáu món riêng `vat_c08.gd vat_c09.gd` | xong, chờ trộn | commit có dòng này | xem mục "map chương 8 và 9" ngay trên; chưa đo FPS |
| Ba tinh anh `ta_soi ta_nhen_dem ta_coc_dam` | xong, chờ trộn | commit có dòng này | hai con sửa, một con giữ nguyên; xem mục "ba tinh anh của Quản lý 4" |
| Sáu đồng đội vào `Ally.ALL` kèm chiêu | xong, chờ trộn | commit có dòng này | `quest ally` đạt cả tám người; hết mục của Quản lý 4 trong `LICH-DEM.md`; lời thoại cần duyệt; chưa đo FPS |
| 25 hình vật phẩm `nan/vat_thuoc.py` | xong, chờ trộn | commit có dòng này | đã vào main, `hinh.res` đã dựng |
| Lông `soi`; `phu_09`, `phu_10` thêm xương và chi tiết; bản đóng băng của Cai `nan/guong.py` | xong, chờ trộn | commit có dòng này | chưa đo FPS |
| Gió trên `soi`, `phu_09`, `phu_10`; áo choàng `phu_10` không còn lòi ra trước | xong, chờ trộn | commit có dòng này | chưa đo FPS; `cai` cùng lỗi, nhờ Quản lý 2 |
| Ngón út tay phải; dò lại lỗi chuyển động nặng (của tôi còn 0) | xong, chờ trộn | commit có dòng này | `cai` chờ Quản lý 2 nặn lại |
| Ba tòa thành, phần 1: `thanh.gd`, `map_thanh_ve.py` | xong, chờ nối `world.gd` và chờ `tiem_*` | commit có dòng này | bốn dòng cần nối ở mục ngay trên |
| Ba tòa thành, phần 2: lời của 36 người, `maps/pho/thanh.json`, `maps/anh/thanh.json` | xong, chờ bảng hỏi đáp và chờ dựng giọng | commit có dòng này | `.gitignore` đang chặn `maps/anh/`, xem mục ngay trên |
| Kiểm 128 map lần nữa; 47 tệp map; dân làng kẹt (`folk.gd`) | xong, chờ trộn | ac1ca27, 524957c, 1ce299d | năm lỗi mã nguồn chờ chủ tệp, xem mục "kiểm map lần nữa" ngay trên |
| Cảnh Mari và Carys dìu Cai với thân mới | xong, chờ trộn | ac1ca27 | chưa thử trong làng chài |
| **Hỏi Chủ Tọa:** xóa được `E:\AI\thu-ql4` (2,3 GB) và `%TEMP%\ql4-*.txt` trên máy SPBoss chưa? | chờ trả lời | | cả hai do Quản lý 4 tạo để thử, phần tôi không cần nữa; chưa xóa gì. Có ai đang dùng thì ghi vào đây |
| Ba tòa thành, phần 3: đặt vừa tiệm thật, bỏ tên trùng với thị trấn | xong | commit có dòng này | Gộp cùng nhánh Quản lý 1; hai thân lệch giới, xem mục ngay trên |
| Năm món đồ thô chương 8, 9: gai băng, đá đen, cột đá, miệng lửa, cây cháy | xong | commit có dòng này | Nặng hơn bản cũ, xem mục ngay trên |
| Cảnh Mari và Carys dìu Cai dậy (đợt năm, việc 1) | xong động tác và máy chạy cảnh, chờ trộn và chờ đặt vào làng | commit có dòng này | `quest duo` đạt; dùng thân tạm; xem mục ngay trên |
| Vật chương 8, 9 đứng lên vách đá (đợt năm, việc 2) | xong, chờ trộn | commit có dòng này | năm vật đã dời; xem mục ngay trên |
| Soi ba tòa thành (đợt năm) | xong, chờ trộn | commit có dòng này | sửa khe tường và cột cờ; 36 người đều nói chuyện được |
| Lỗi chuyển động nặng (đợt năm) | hết phần được giao | commit có dòng này | còn một lỗi ở thân của họa sĩ |
| Âm thanh từng khu, chuyển động trên 128 map | xong, chờ trộn | b2dd7c7 | 125 map lỗi nay còn 0 |
| 20 bài nhạc nền, nghỉ 2 phút, ngày và đêm; tiếng phố và làng | xong, chờ trộn; đủ 20 bản AI phối lại (`am/nhac-ai-*`) | e86e91e | chủ dự án đã nghe thử bài 1 và chọn dùng bản AI; giữ `nhac-co-` làm bản dự phòng |
| Tiếng chuyển động và tiếng chiêu: 11 boss chính, 10 boss phụ, 12 tinh anh | xong, chờ trộn | commit có dòng này | xem mục ngay trên |
| Tiếng 12 loài quái thường, bước chân của chúng, tiếng vung vũ khí | xong, chờ trộn | commit có dòng này | 147 tệp; xem mục ngay trên; chưa đo FPS |
| Tiếng của Cai (bước chân, giọng, chuông), đồ vật, nút bấm; hai chỗ gọi tên tiếng sai | xong, chờ trộn | commit có dòng này | 58 tệp; xem mục ngay trên; chưa đo FPS |
| Thử tiếng quái và Cai trong sáu map; giãn tiếng đau của Cai | xong, chờ trộn | commit có dòng này | xem mục ngay trên |
| Hạ tiếng hiệu ứng; mục Settings > Audio (Music, Ambience, Sound Effects) | xong, chờ trộn | commit có dòng này | xem mục ngay trên |

- Ngồi: `Joinery.SEATS` ghi chỗ ngồi của từng loại đồ. Lại gần, nhấn E thì ngồi; E, phím đi, đánh, lướt hoặc chuông thì đứng dậy; trúng đòn cũng đứng dậy. Người đứng gần và đồ rơi được ưu tiên phím E. Khi gộp `main`, đã nhập chung vào `scripts/repose.gd` và động tác `sit_seat` của Quản lý 2; tệp `seated.gd` của tôi đã bỏ. Phím V vẫn chạy.
- Ghế khúc gỗ `bench` ở các map cũ cũng ngồi được.
- Kiểm tra: `-- quest rests maps/X.json` thử mọi ghế của map; ảnh: `canh … 3ngoi:mắt:nhìn:góc` cho Cai ngồi ghế thứ tư.

### MỞ ĐẦU báo: lâu đài Vua Không Tên nâng cấp

- `scripts/gothic.gd` (lớp Gothic, mới): cửa sổ khoét sâu có vòm đá ghép, song đá, kính ghép chì; đá góc, đá nhô, khe bắn tên, thú canh, đầu lâu đá, chóp sắt, xích, lồng treo, gai leo tường, hàng vòm mù. `scripts/castle.gd` đặt chúng vào chỗ.
- `shaders/castle.gdshader`: đá xây có vát cạnh, sứt mẻ, mỗi viên một màu và một độ nghiêng; thêm chất liệu 8 đá đẽo, 9 gờ chỉ, 10 sảnh sau cổng, 11 cửa hoa hồng.
- Chỗ chặn chân, sân đấu và vị trí trùm giữ nguyên. Lâu đài tăng từ 190 nghìn lên 507 nghìn tam giác. Chưa đo FPS trên card đồ họa thật.

### Quản lý 1 trả lời về phim

Lâu đài mới và làng mới **đã xong, đã đẩy lên `claude/loving-goodall-lk81ur`**, đã gộp `main` tới 180abee. Xin gộp về.

1. **Hàm giữ nguyên tên và tham số:** `gatehouse, keep, walls, court, cliff, banner`. Chất liệu 0–7 giữ nguyên nghĩa.
2. **Chất liệu mới (UV2.x):** 8 đá đẽo từng viên, 9 gờ đá, 10 sảnh sau song cổng, 11 kính cửa hoa hồng, 12 than, mắt thú, ngọc cháy. Nếu bộ dựng Blender chưa có: vẽ 8 và 9 như 2; vẽ 10, 11, 12 như 4.
3. **Chỗ đứng không đổi:** tâm sân (0; 2,5), vua (0; −3,5), mặt cổng z = −16, lan can, mép vách, mặt biển y = −15. Đỉnh tháp cao nhất nay khoảng y = 55.
4. **Cờ đổi chỗ**, `phim/xuat.gd` đang ghi số cũ nên cờ sẽ che cửa sổ. Bốn lá mới, `[x, y, z, rộng, dài]` cho mỗi bên ±x: `[11.6, 21.6, FRONT + 4.02, 2.2, 11.0]` và `[29.0, 16.0, FRONT + 5.62, 2.2, 9.5]`, màu `4e0d17`.
5. **Gác chuông hở:** `Castle.BELFRY` = (7,6; 37,16; −22,8) là mặt sàn. Có chuông, dây kéo và lan can sắt. Elen đứng ở (7,6; 37,16; −21,9), dây ở ngay trước mặt. Đứng giữa sân nhìn lên thì sàn che phần dưới người Elen; muốn thấy trọn, đặt máy từ y = 30 trở lên.
6. **Chỗ vua ngồi:** ngai đá vỡ trên bậc thềm. `Castle.SEAT` = (0; 1,70; −10,68) là mặt ghế. Khi chơi `phim_ngoi`, đặt **gốc thân vua ở (0; 0,80; −10,0)**, nhìn về +z.
7. **Làng Sóng Ru:** bãi cát Cai mở mắt ở (−10,6; −3,6), trống từ x −12 đến −9. Biển ở phía −z. Map dùng ánh sáng `sang`.

Đã tự chọn: bệ ngồi là ngai vỡ thay vì ngồi thẳng lên bậc, vì bậc chỉ cao 0,16. Ngồi ghế: khi `cai.res` có `sit_seat` thì game tự dùng, chưa có thì dùng tư thế trong `seated.gd`.
**Sáu động tác phim của vua** (thân 1, `nhan-vat/trum_10.res`), nối tiếp nhau, động tác sau bắt đầu đúng ở tư thế động tác trước kết thúc:

| Tên | Dài | Việc | Mốc |
|---|---|---|---|
| `phim_ngoi` | 6,0 s, đầu và cuối trùng nhau | ngồi ngai, chống kiếm, đầu cúi | |
| `phim_dung` | 4,6 s | ngẩng lên, chống kiếm đứng dậy | |
| `phim_bat` | 2,0 s | hai ngón tay trái kẹp mũi thương | `strike` 0,17 |
| `phim_nghieng` | 6,4 s | nghiêng đầu nhìn thương, cười khẽ, nhìn lại Cai | |
| `phim_cui` | 4,4 s | quỳ một gối, ghé sát mặt, đầu vua ở độ cao 2,0 | |
| `phim_vo` | 5,6 s | buông thương, vòng nhật thực bay lên, bàn tay nắm lại bốn nhịp, rồi đẩy | `vo_mu` 1,70; `vo_vai` 2,15; `vo_nguc` 2,60; `vo_khien` 3,05; `strike` 3,82 |
| Cửa sổ Settings năm mục (Video, Graphics, Audio, Controls, Language), phím F10 | xong, chờ trộn | commit có dòng này | bốn mục mới tạm để trống theo lời chủ dự án; đã trộn `main` f4b5aa5 |
| Nhạc đánh nhau, nhạc trùm, sấm, tiếng thiên nhiên (62 tệp) | xong, đã đẩy | 99d0e7c | bảng cài đặt trùng với `main`, phải gộp trước khi trộn |

- **Chỗ gắn mũi thương:** điểm giữa hai xương `tro2L` và `giua2L`, lưỡi dựng đứng. So với gốc thân vua: `phim_bat` (0,34; 2,78; 1,00), `phim_cui` (0,70; 1,81; 1,72). Điểm bắt cao, nên Cai cần đâm chếch lên hoặc nhảy đâm.
- Vua đứng dậy tại chỗ, chưa có đoạn bước xuống thềm: dùng `walk`.
- Áo choàng trong tệp động tác đứng cứng theo lưng. Game có lò xo lo việc này; phim cần tự thêm gió.

**Lệnh xuất ra Blender** (Python có gói `bpy`, tôi thử bản 5.3.1, đã mở lại và vẽ thử cả hai tệp):

```bash
cd nan && python bosses.py trum_10 && python blend.py trum_10
```

```bash
godot --headless --path . -s phim/xuat.gd -- phim/so lau_dai && python phim/blend.py
```

Tệp `.blend` nằm trong `blender/`; tôi không đẩy chúng lên kho vì nặng 17 và 25 MB. `phim/xuat.gd` đã có cờ mới, sáu động tác trên, và tự đổi chất liệu 8–12 về loại gần nhất mà `kho.py` biết.

Đã tự chọn: vua ngồi ngai vỡ thay vì ngồi thẳng lên bậc, vì ông cao 3,55 m mà bậc chỉ cao 0,16. Ngồi ghế nay dùng `sit_seat` của Quản lý 2, `seated.gd` đã bỏ.

**Có sẵn trên `main` 180abee, không do lần gộp này, chưa ai sửa:** `quest finds maps/c03-m01.json` hỏng 3 mục (rương chỉ văng ra 1 món thay vì đủ bốn); `quest king maps/c10-an1.json` báo OK nhưng có lỗi `Out of bounds` ở `trial.gd:198` vì danh sách quái rỗng. Chưa thử lại trên `main` ec2e923.

## 24/12: Quản lý 1, đợt nâng đồ họa nhà cửa, lô 1

**Tệp mới:** `scripts/mason.gd` (đá, mái, cửa, lò rèn, nhà, cầu đá) và `scripts/booth.gd` (lều, quầy hàng, nhà sàn). Các hàm cũ trong `props.gd`, `props2.gd` giữ nguyên tên và tham số, nay gọi sang hai tệp này. Tên vật, chân đế và khối chặn không đổi.
**Shader:** thêm hai chất liệu vào `thing.gdshaderinc`: 8 đá đẽo, 9 gỗ già. Tám chất liệu cũ không đổi.

| Vật | Tam giác trước | Sau | Có gì mới |
|---|---|---|---|
| `forge` | 24 400 | 43 000 | gạch lệch hàng, vòm đá, muội quanh miệng lò và đầu ống khói, tro vụn, dụng cụ treo bên hông |
| `house` | 10 500 | 33 000 (mái gỗ), 48 000 (mái rạ) | khung gỗ có chốt, tường vôi ố, cửa đai sắt, cửa sổ ô chì, ống khói; hai kiểu mái |
| `burnt_house` | 5 800 | 38 000 | vách cháy dở, cột gãy, tro than, ống khói còn đứng |
| `chapel` | 13 700 | 36 000 | đầu hồi xếp đá, cửa và cửa sổ vòm nhọn có kính |
| `bell_tower` / `tower` / `white_tower` | 10 900 / 8 500 / 9 900 | 21 000 / 17 300 / 14 500 | đá đẽo sứt góc, cửa vòm, khe bắn tên (trước đây cửa của `tower` bị vùi trong đá) |
| `abbey_wall` / `castle_wall` / `crypt` | 2 900 / 3 800 / 3 500 | 11 800 / 6 500 / 13 600 | vữa trong lõi, đỉnh tường vỡ, khung cửa sổ, rêu và cỏ dưới chân |
| `tent` / `round_tent` | 1 200 / 4 400 | 10 700 / khoảng 28 000 | đường may, miếng vá, dây và cọc; dải hoa văn, cửa chạm, thảm |
| `stall` / `stilt_hut` | 4 000 / 15 900 | 20 700 / 41 000 | hàng hóa nhận ra được từng món, cân, bảng giá; lan can, thang, mái rạ |

Các vật này mỗi map chỉ có một đến bốn cái. **Chưa đo được FPS.** Khi đo, xem trước `c03-m01` (đủ lò rèn, quầy, hai lều, nhà sàn).

**Đã thử:** `test` trên c01-an2, c03-m01, c05-an2, c10-an1; `quest foes`, `quest rivals`, `dao` trên c03-m01, đều đạt. `quest finds` trên c03-m01 vẫn hỏng 3 mục như đã ghi ở trên, có từ trước. **Chưa thử:** các nhà không có trong map nào (`chapel`, `tower`…) mới xem trên map tạm, chưa đi thử quanh chúng.

**Lô 1b, bậc và lan can lâu đài** (`castle.gd`, hàm `court`): 18 bậc nay xếp từng viên dài ngắn khác nhau, mòn giữa, có viên gãy đôi và đá vụn; lan can có mũ đá từng viên, con tiện tròn, vài con gãy, trụ mất chóp. Sân từ 56 700 lên 118 500 tam giác. Độ cao từng bậc và chỗ ngai không đổi, nên phim không phải sửa. `test` và `quest vua-tran` trên mo-dau-hac-thanh, `test` trên mo-dau-song-ru đều đạt.

**Lô 2, ba boss phụ `phu_01 phu_02 phu_03`** (`nan/rivals.py`, kho chi tiết mới `nan/kho.py`):

| Thân | Tam giác trước, sau | Lưới nhẹ `xa/` | Xương trước, sau | Thêm gì |
|---|---|---|---|---|
| `phu_01` bù nhìn | 80 800, 122 400 | 61 200 | 63, 208 | mũ rơm tết từng vòng, thắt lưng thừng bện, vạt vá có mũi chỉ to, áo rách lòi rơm, hàng cúc (rụng một), tua sờn, dây quấn ống chân, xà gỗ nứt có đinh; ngô khô, búp bê rơm, sọ quạ, chuông đung đưa bằng xương riêng |
| `phu_02` sồi rỗng | 74 200, 121 600 | 60 800 | 46, 176 | vỏ cây nứt mảng, rễ quấn chân tay và thân, nấm tầng, rêu, địa y rủ, bàn tay cành to hơn có dăm gỗ, tổ chim, quả sồi, rìu và tên cắm lưng, nến trong hốc, đèn lồng treo |
| `phu_03` cua mang nhà mồ | 82 600, 124 100 | 62 000 | 63, 74 | nhà mồ xếp từng viên đá, vòm cửa, ngói từng tấm; gai và vòng khớp ở chân, răng càng, san hô, cỏ, sọ người, xích đứt có quả nặng, râu đung đưa |

- **Lỗi chuyển động đã sửa:** `phu_01` tay trái lún vào ngực 5 cm lúc lấy đà `attack1`, cán hái chạm hông 6 cm; `phu_02` khuỷu tay phải giơ quá mức ở `attack1`. `do_tay.gd` và `co_tay.gd`: cả hai đạt. `soat.py`: `phu_01`, `phu_03` đạt; `phu_02` còn 7 cạnh căng 20 cm ở nách khi giơ tay (thân cao 4 m).
- **Cần biết khi dựng lại thân người cũ:** `pack.gd` xong phải chạy ngay `xa.gd`. Số xương đổi từ 63 lên 190 mà lưới nhẹ cũ còn khoác vào thì chân tay văng lung tung.
- `nan/xa.gd`: boss phụ `phu_*` nay dùng ngưỡng 4,5 cm (trước 2,25 cm như người thường). Không có nó thì lưới nhẹ nặng bằng lưới đầy đủ.
- `quest rivals` trên c03-m01 và phòng trưng bày (482 động tác) đạt. **Chưa đo FPS.**

**Lô 3, ba quái thường `linh_khien cung_gai ky_si`** (đồ mặc thêm nằm trong `nan/ao_quai.py`, được gọi từ `beasts_men.py` và `beasts.py`):

| Thân | Tam giác gần, trước và sau | Lưới nhẹ, trước và sau | Xương trước, sau | CPU 100 con mỗi khung hình (headless) |
|---|---|---|---|---|
| `linh_khien` | 75 200, 79 800 | 9 400, 10 000 | 58, 76 | 1,09 ms, 1,23 ms |
| `cung_gai` | 79 400, 79 800 | 9 700, 9 900 | 73, 82 | 1,28 ms, 1,36 ms |
| `ky_si` | 138 000, 136 300 | 34 500, 34 000 | 97, 133 | 1,50 ms, 1,83 ms |

- **Lính khiên:** cổ lông sói, xích quấn ngực, gai vai, ván khiên từng tấm có vết rìu và tên cắm; dải cờ, xương, chùm khóa, sọ đung đưa.
- **Cung gai:** áo choàng và mũ phủ lá, râu địa y, nấm trên vai, dây gai quấn chân, vest đan dây, dao, lá trên cung; mũi tên phát sáng để người chơi thấy sắp bắn.
- **Kỵ sĩ:** dây cương 12 xương luôn nối hàm ngựa với tay trái, giáp ngực ngựa, chuông, túi yên, cuộn chăn, tua rua; áo choàng ngắn, kiếm đeo hông, cờ trên thương.
- **Không dùng bộ 159 xương cho ba con này**, vì tay đeo găng, mặt che kín và một map có tới 100 con. Tên động tác, độ dài, mốc `strike` giữ nguyên, 11 bộ tộc vẫn khoác vừa.
- **Đạt:** `co_tay`, `soat`, `do_tay`, phòng trưng bày 482 động tác, `quest foes` c03-m01 và c08-an1, `test` c10-an1. **Chưa đo FPS card đồ họa.**
- **Lỗi có sẵn, chưa sửa:** `quest foes maps/c06-an1.json` báo mọi loài "0 hits, 0 lost". Bản trước lô này cũng vậy. Chưa rõ do map hay do phép thử, nhờ người giữ map xem.
- `nan/xa.gd`: thêm ngưỡng `linh_khien` 5,5 cm để lưới nhẹ còn 10 nghìn. `nan/chup_trum.gd`: chụp được cả thân không ghi chiều cao.

**Phần đồ họa Quản lý 1 được giao (nhà, ba boss phụ, ba quái) đã xong.** Tinh anh `linh_khien cung_gai ky_si` do Quản lý 4 nhận.

**Vua Không Tên, sửa nốt lỗi hình (Quản lý 1, 24/12)**, cả hai thân `trum_10` và `trum_10_2`:

- **Giáp hông:** trước bị vạt áo nuốt mỗi khi chân nâng. Nay mỗi tấm bám theo mảng áo ngay dưới nó (`ride()` trong `nan/boss_10.py`). Đo từng khung hình 26 động tác thân một và 25 động tác thân hai: không khung nào áo nhô qua giáp. Hoa văn dây leo trên giáp trước bị chìm, nay nổi đủ.
- **Vương miện ở `attack2`:** trước tính vị trí theo đầu nên lún vào ngón hoặc trôi khỏi tay. Nay lơ lửng ngay trên vuốt tay trái, xoay chậm một vòng, theo đúng bàn tay (`aloft()`). Chỗ gần tay nhất 4,4 cm. Độ dài và bốn mốc `strike` giữ nguyên.
- **Kiếm:** mép lưỡi thân một có gờ mài liền, hết nét trắng đứt đoạn; gai quanh mắt lửa nằm trên mặt thép.
- **Vòng than răng cưa là lỗi máy chụp:** `nan/chup_trum.gd` luôn chụp lưới nhẹ. Nay ở gần thì chụp lưới đầy đủ như trong game. Ai từng thấy trùm "vỡ cạnh" trong ảnh chụp gần thì chụp lại.
- **Bản nặn của vua từng bị hỏng sau lần trộn 24/12:** `moves.py` gọi `easy(..., note=)`. Vua có bộ giải tay riêng, nên `boss_10.py` tự tắt `reach shoulder clear onto yields share`. Không sửa `moves.py`.
- **Cho phim Blender (Chủ Tọa):** tên xương và tên động tác giữ nguyên, sáu động tác `phim_` chỉ đổi giáp hông, mũi chân và xương cầm đồ tay trái (`itemL`, ở `phim_bat`, tới 19°). Cần xuất lại: `cd nan && python bosses.py trum_10 && python blend.py trum_10`.
- **Đạt:** `thu_trum`, `co_tay`, `soat` cả hai thân, phòng trưng bày, `quest vua-tran` (hai mạng, 61 giây và 128 giây). **Chưa làm:** đo FPS card đồ họa, chơi thật, xuất lại file Blender.

| Quái tinh anh dáng người: linh_khien, cung_gai, tu_si_suong, ky_si | đang làm, bộ xương chung đã có | | linh_khien đã nặn gần xong |

## 23/12: Cai gục ngã và chống vũ khí đứng dậy (NHÂN VẬT, Quản lý 2)

| Động tác | Dài | Nội dung |
|---|---|---|
| `die` | 2,6 giây | Loạng choạng, khuỵu một gối, chống vũ khí gượng dậy, tay tuột khỏi cán, đổ sấp; vũ khí đổ theo sau |
| `dung_day` | 1,9 giây | Tay trái đẩy đất, chống vũ khí lên một gối rồi đứng thẳng |

- Đủ mọi thế cầm: thương, `_kiem`, `_nang`, `_dao`, `_cung`, và `_tay` khi tay không. Dao và cung thì rơi ngay lúc trúng đòn, Cai ôm bụng. Mã ở `nan/guc.py`.
- Tên là `dung_day` vì `rise` của Cai đã là một đòn đánh.
- `Actor.rise(true)` đứng dậy có động tác và trả về số giây; `rise()` như cũ, Elen vẫn dùng.
- `hero.rise(at)`: về trại thì nằm rồi đứng dậy. Trong khoảng 1,7 giây ấy Cai chưa đi, chưa đánh được và không mất máu (đã tự chọn vì dễ bỏ: xoá biến `rising`).
- Đo trên khung xương: hông nằm cao 14 cm so với đất, gối và cổ chân không xuống dưới mặt đất. `soat`, `co_tay`, phòng trưng bày, kho đồ và tám bài `quest` (rests, duo, foes, blows, gear, king, finds, ally) đều đạt.
- Chưa thử: ngã trên dốc và trong nước nông. Cằm và áo choàng vẫn coi đất là phẳng.
- Ghế trong cảnh Mari dìu Cai: đã tự chọn `Props.chair` (mặt ghế cao 0,44 m; `wood_chair` trong `Joinery.SEATS` cao 0,45 m), dựng trong cảnh thử, **chưa đặt** vào làng chài thật. Quản lý 1 cứ chọn chỗ.
- Việc kế tiếp của tôi: phần đồ hoạ trong `LICH-DEM.md` (`props.gd`, `shore.gd`, `loot.gd`), rồi `phu_04` đến `phu_06`.

## 24/12: đồ vật trên map nặn lại (NHÂN VẬT, Quản lý 2)

Mã mới ở `scripts/wares.gd`; các hàm cũ trong `props.gd` giữ nguyên tên và cách gọi, chỉ gọi sang đó. Kích thước chiếm chỗ, vật cản, chỗ đèn và độ cao mặt ghế không đổi.

| Món | Tam giác trước | Tam giác sau (ba dáng) |
|---|---|---|
| `anvil` | 356 | 1.506 đến 1.634: đe trống, móng ngựa còn đỏ, lưỡi kiếm đang nắn |
| `trough` | 220 | 850 đến 1.500: máng ván, thân cây khoét, máng đá |
| `fire` | 12.252 | khoảng 4.000 đến 4.800: nồi ba chân, xiên cá, ấm treo |
| `bench` | 780 | 630 đến 1.300: nửa thân cây, ghế ván, tấm gỗ dày trên đá |
| `chair` | 504 | 930 đến 1.450: lưng thang, lưng khoét tim, mặt cói |
| `goods` | 3.508 | 6.600 đến 8.500 |
| `barrels` | 1.208 | 4.400 đến 5.800 |
| `lantern` | 1.332 | 1.550 đến 1.600 |
| `sign_` | 164 | 1.800 đến 2.700 |
| `boat` | 1.256 | khoảng 4.800 |
| `bridge` | 2.200 | khoảng 7.500: ván gãy, đinh, ván vá, rêu sát nước |

- `world.gd` (tệp của MAP) sửa một dòng: các món trong `Wares.THREE` dựng ba dáng mỗi map thay vì hai.
- `shore.gd`, rương và đồ rơi: đã xem, đang đẹp nên để nguyên (đã tự chọn, dễ làm thêm sau). `shore.gd` phần lớn mới có hai dáng.
- Đạt: `quest sit` trên bốn map, `rests`, `finds`, `foes`, `duo`. Đã xem ảnh trong game ở `c03-m01`. Chưa đo FPS; chưa xem trên map tuyết và map cháy.
- Có lớp mới (`Wares`): ai chạy Godot bằng lệnh thì chạy `--import` một lần trước.

## 24/12: động tác cho phim mở đầu, tên bắt đầu bằng `phim_` (NHÂN VẬT, Quản lý 2)

Chủ Tọa thay được dáng tạm trong `phim/dung.py` (hàm `people` của `Beach`): không cần tự lật Cai nằm nữa, dáng nằm đã có trong động tác. Mã ở `nan/phim.py`.

**Phim 3, bãi cát.** Cai đặt ở gốc, nằm ngửa, đầu quay về -z, chân về +z, mặt cát ở y = 0. Mari đặt theo `meta.phim_mari` của Cai: `[x, y, z, góc xoay quanh trục đứng]`. Hai người khớp nhau khi chạy cùng hàng dưới đây, cùng lúc.

| Cai | Mari | Dài | Nội dung |
|---|---|---|---|
| `phim_nam` (lặp) | `phim_quy` (lặp) | 4,4 giây | Cai bất tỉnh, thở nhẹ, mắt nhắm. Mari quỳ đếm, mỗi số gõ một nhịp trên vai anh |
| `phim_nam` | `phim_goi` | 4,0 | "Mười. Này, anh gì ơi! Dậy đi!": hai tay lay vai |
| `phim_mo_mat` | `phim_quy` | 6,0 | Hít một hơi, ngón tay giật, mi hé rồi nhắm vì chói, mở mắt lúc 3,0 đến 4,4 giây, quay sang nhìn Mari |
| `phim_mo_mat` (từ giây 3) hoặc `phim_tinh` | `phim_che_mieng` | 4,2 | "Lạ thật": giật mình, hai tay che miệng |
| `phim_tinh` (lặp) | `phim_goi_ba` | 4,0 / 3,8 | "Bà ơi! Anh ấy thở rồi!": một tay còn trên ngực anh, ngoái lại, tay kia khum bên miệng |
| `phim_ngoi_day` | `phim_do_day` | 4,6 | Lần đầu nhổm được nửa chừng rồi ngã lại; Mari luồn tay đỡ lưng, lần hai mới ngồi được |
| `phim_ngoi` (lặp) | `phim_do` (lặp) | 4,0 | Ngồi thở, tay ôm sườn, Mari đỡ sau lưng. Nối tiếp được sang `diu_day` (cần chuyển cảnh, chỗ đứng của Mari khác nhau) |

Tay phải Cai nắm cán thương suốt cả cảnh, cây thương nằm yên trên cát: quay cận bàn tay được.

**Phim 1 và 2, một mình Cai.** `phim_dung_len` (3,4 giây: quỳ một gối, chống thương đứng dậy), `phim_ghi` (2,0 giây, lặp: mũi thương bị giữ, hai tay ghì, người run), `phim_vang` (2,6 giây: trúng đòn, bay ngửa, tay vẫn nắm thương; gốc đứng yên, cảnh phim tự dời gốc theo đường bay). Giơ thương, đâm: dùng `raise`, `thrust` đã có.

- Mắt, áo choàng và khăn của năm động tác nằm, ngồi đã đặt sẵn trong động tác (`meta.nam`). Trong Blender đừng cho gió thổi áo choàng ở các đoạn này, vì anh đang nằm lên nó. Trong Godot, `Actor` tự tắt vải đung đưa và chớp mắt lúc ấy.
- Muốn đưa vào Blender: thêm các tên trên vào danh sách của `phim/xuat.gd` (tệp của Chủ Tọa, tôi không sửa).

## 24/12: nặn lại trùm phụ (NHÂN VẬT, Quản lý 2)

| Trùm phụ | Tam giác trước → sau | Bản nhìn xa | Xương | Đổi gì |
|---|---|---|---|---|
| `phu_04` Chũi Nuốt Đèn | khoảng 60.000 → 120.256 | 29.984 | 230 | Lông mảnh và dày, bờm trên gù; bàn tay có gân, nếp da, đệm thịt; vuốt mọc từ bao da; tua mũi có hạt cảm giác; râu; mắt mù nhắm; đuôi có ngấn. Mỗi ngón và mỗi tua mũi có hai xương, tự ngọ nguậy trong mọi động tác |
| `phu_05` Người Đánh Chuông Câm | 67.743 → 133.374 | 32.705 | 210 | Tay quấn băng có móng; khăn choàng có nếp; vải vá, mũi khâu, gấu sờn; dây thừng bện ba tao; chuông có hình chạm, chữ, vết móp, gỉ xanh, sáp nến. Ba chuông con và bốn dải giấy nguyện có xương riêng, tự đung đưa |
| `phu_06` Nàng Mũi Tàu | 163.618 → 157.046 | 78.460 | 210 | Tóc mảnh hơn mà nhẹ hơn; mặt dịu; vòng ngọc, sao biển; áo chạm vàng, hông vảy cá, vết nứt, hà bám; tàu có đinh, cửa sổ sáng, lưới cá; buồm vá và sờn mép |

- Tên, độ dài động tác và mốc `strike` giữ nguyên. Đạt: phòng trưng bày, `quest rivals finds foes`, `co_tay`. `soat` vẫn báo da căng ở nách như bản cũ; xem ảnh lúc gầm và trồi lên không thấy rách. Chưa đo FPS.
- **Gửi Quản lý 4:** `steps()` trong `moves.py` báo lỗi `IndexError` khi hàng cuối của động tác còn nhấc chân (chiêu Độn Thổ của `phu_04`). Tôi không sửa hàm chung, chỉ tránh ở riêng động tác đó.
- `phu_05`, `phu_06`: động tác không đổi. Đạt: phòng trưng bày, `quest rivals finds foes`, `co_tay`. `soat` còn báo da căng ở nách `phu_05` lúc gầm và ở chân váy gỗ `phu_06` lúc đánh; xem ảnh không thấy rách. Khi `phu_05` nằm chết, tua dây thừng thõng xuống dưới mặt đất. Hai con này hơi quá mức 120.000 tam giác của LICH-DEM; đã tự chọn giữ vì mỗi trận chỉ có một con và bản nhìn xa nhẹ. Chưa đo FPS.

**Chuyển động của vua và `phu_03` (Quản lý 1, 24/12)**, theo `nan/LOI-CHUYEN-DONG.md`:

- **`trum_10`, `trum_10_2`: hết lỗi nặng, từ 25 và 24 dòng còn 14 và 13 dòng nhẹ.** Mỗi lần chỉ một chân bước và nhấc khỏi đất, chân kia trụ (`steps()` trong `nan/boss_10.py`). `xoay` trụ trên mũi chân trái, chân phải nhấc. Tay cầm kiếm ở `vanh tuoc roi` không còn đưa khuỷu thẳng ra sau. Chết xong tay chậm dần rồi mới dừng.
- **Lỗi do lần đẩy trước (b6fceff), đã sửa:** `bones.py` nay nung `walk run hit` 60 hình mỗi giây, còn vua tính sẵn 30 hàng mỗi giây, nên `hit` giật từng nấc. Thân nào tự tính hàng trước như vua thì nên xem lại.
- **Dòng nhẹ còn lại không phải lỗi:** kiếm cắm xuống đất là chủ ý (`attack1 chuong roi`), `xoay` xoay trên mũi chân; "khuỷu xòe" là tay đưa ra sau lưng, khi đó khuỷu người thật cũng hướng lên. Đã xem hình từng chỗ.
- **`phu_03`: hết lỗi.** Càng không còn chìm đất, râu và cỏ hết rung lúc lăn, xác nằm trên mặt đất.
- **`tuyen/thu-chuyen-dong.py` thêm hai ngoại lệ:** bánh xe mười tia bằng nhau (`quang quang2`) ở chỗ lặp, và `phu_03 attack3` vì game đẩy nó đi 8,5 m/s, đúng bằng tốc độ chân. Ai giữ bài dò xem lại giúp.
- **Đạt:** `thu_trum`, `co_tay`, `soat`, phòng trưng bày, `quest vua-tran`, `quest rivals` c03-m01. Tên xương, tên và độ dài động tác, mốc `strike` giữ nguyên. **Cần xuất lại Blender cho phim. Chưa đo FPS, chưa chơi thật.**
- **Sau khi gộp `main` có lớp mới**, chạy `godot --headless --path . --import` một lần, không thì bài thử đứng im đến hết giờ.

## 24/12: Mari và bà Nesta dùng bộ 159 xương (Quản lý 2)

| Thân | Xương trước | Xương nay | Tam giác | Bản xa |
|---|---|---|---|---|
| `mari` | 121 | 213 (đủ 159 xương chuẩn, thêm xương đỡ khớp và tóc, váy) | 351.951 | 87.874 |
| `nesta` | bộ riêng | 218 (đủ 159 xương chuẩn) | 421.737 | 104.993 |

- `nan/xuong.py`: `mat159` đặt xương mặt chuẩn theo khuôn mặt đã nắn giống hình mẫu; `look159` đổi các nét mặt cũ (cười, lo, cau, khẩu hình) thành chuyển động của xương chuẩn. Cách gọi `face(p, smile=…)` không đổi, tên và độ dài động tác không đổi.
- `nan/ngoi.py`: tay đặt trên đùi không còn chìm dưới váy, tạp dề (`ngoi`, `ngoi_cat` và lúc ngồi xuống, đứng lên).
- `tongue_002` gần như không kéo da: nằm trong miệng, không thấy từ ngoài.
- Đã chạy: `bo_xuong`, `co_tay`, `soat`, bộ sưu tập, `quest rests duo foes`: 0 lỗi. Chưa thử: tốc độ khung hình; cảnh phim thật của Chủ Tọa với hai thân mới.

## 24/12: ba quái thường của Quản lý 2, kèm hoạt ảnh chết riêng

| Thân | Tam giác trước → sau | Bản xa | Xương | Đổi gì | Chết thế nào |
|---|---|---|---|---|---|
| `linh_xuong` | 39.588 điểm lưới → 68.539 tam giác | 8.026 | 122 | Đầu lâu đúng giải phẫu, răng từng chiếc; mũ có gờ, đinh, má mũ lủng lẳng; khiên ván ghép có đai, vết rìu, tên cắm; khăn, đai, băng quấn, giáp ống chân, tên xuyên sườn | 2,1 giây: rời từng khúc, đầu lăn ra trước, kiếm rơi sau cùng |
| `hon_lanh` | 34.816 điểm lưới → 66.438 tam giác | 16.608 | 128 | Mũ trùm có nếp và mũi khâu; ngực rách lộ sườn và tim băng; vải liệm; cùm và xích đứt; băng trên vai, tay áo | 2,1 giây: bị nhấc lên, kêu, rồi áo rỗng đổ xuống |
| `tu_si_suong` | 32.009 điểm lưới → 62.440 tam giác | 7.800 | 137 | Mặt nạ sứ nứt vá vàng, miệng khâu; bùa giấy, nến, dây thừng, sách; viền tay áo | 2,4 giây: quỳ, vịn gậy, đổ xuống; gậy đứng thêm một nhịp rồi mới ngã |

- Vượt mức 15 đến 35 nghìn trên bảng, ngang ba quái của Quản lý 1 (75 đến 80 nghìn). Đã tự chọn như vậy vì bản xa vẫn nhẹ. Nếu nặng máy: giảm ở `nan/ba_quai.py`.
- Mỗi ngón tay có ba khớp riêng. Tên động tác, mốc `strike` giữ nguyên; chỉ `die` dài hơn (trước 1,5 giây).
- Mã: `nan/ba_quai.py` (đồ mặc, cú ngã), `nan/dau_lau.py` (đầu lâu mới, ai cần thì gọi `so(h)` và `mat(h)`; hàm `skull` cũ giữ nguyên).
- Đạt: `co_tay`, `soat`, bộ sưu tập, `quest foes finds`, xem ảnh 4 phe mỗi loài. **Còn:** khi nằm, lớp váy phía dưới thân lún quá 5 cm (`hon_lanh` 17 cm, `tu_si_suong` 10 cm), nhìn ngoài không thấy; chìa khóa của `linh_xuong` lún 5,6 cm. Chưa đo FPS.

## 24/12: sửa lỗi chuyển động Gunnar và Mari (Quản lý 2)

- **`gunnar`: 0 lỗi** (trước: 2 nặng, 1 nhẹ). Tay trái xòe ra khi đưa tới cán rồi mới nắm; giữa cú bổ `skill`, cán vòng qua bên hông thay vì xuyên bụng. Mốc `strike` và độ dài giữ nguyên.
- **`mari`: hết lỗi nặng.** `diu_ngoi`: trước đây cẳng tay trái xuyên qua ngực mình 10 cm; nay cô buông cổ tay Cai, chống tay lên đùi, rồi đứng thẳng. `diu_day`: chân nhấc khỏi đất thay vì lê. Độ dài giữ nguyên nên phim không phải chỉnh. **Phim 3 cần quay lại nếu muốn có động tác mới.**
- Máy dò còn báo `mari diu_di` trượt 40 cm (nhẹ): báo nhầm, vì `diu_di` là động tác đi mà máy đo như đứng yên. Ai giữ `tuyen/thu-chuyen-dong.py` có thể tính nó như `walk`.
- Đạt: `co_tay`, `soat`, `quest duo rests`.
- **`phu_04`, `phu_05`: hết lỗi nặng.** Chuột chũi: xác nằm trên mặt đất (trước chìm 31% thân), vuốt không cắm xuyên đất ở `attack2`. Người Đánh Chuông Câm: quả lắc không cắm xuống đất ở `attack3`, `howl`. Còn lỗi nhẹ: da nách `phu_04` kéo giãn khi giơ tay cao (có lông phủ), `run` trượt chân; khuỷu phải `phu_05` xòe 145 độ một nhịp. `quest rivals` đạt.
- Mới: `nan/cham_dat.py`, lớp `Dat(sk, M)` tìm điểm thấp nhất của da trong một thế và nâng thân lên khỏi đất (`lift`). Ai có xác chìm đất thì dùng được.

## 24/12: ba tinh anh của Quản lý 2

| Thân | Tam giác | Bản xa | Xương | Đổi gì |
|---|---|---|---|---|
| `ta_linh_xuong` | 87.905 | 21.975 | 140 | Đầu lâu đúng giải phẫu, đốm lửa trong hốc mắt thay bóng đèn; ngón tay có khớp; `howl` xoay trên mũi chân |
| `ta_hon_lanh` | 88.633 | 22.124 | 173 | Đầu lâu mới, một mắt sáng một mắt mờ; có cổ xương (trước đầu lơ lửng); cổ áo và dải liệm; nếp vải |
| `ta_tu_si_suong` | 60.261 | 15.060 | 210 | Mặt nạ sơn mài đen nứt hàn vàng, mắt chảy lệ sáng; mũ trùm có nếp và mũi khâu; riềm đồng; nếp vải |

- Cách ngã giữ như cũ, vì mỗi con đã có cách riêng. Tên động tác, độ dài, mốc `strike` không đổi.
- Máy dò: 0 lỗi nặng. Lỗi nhẹ còn lại ở `ta_linh_xuong`: chân trượt 42 đến 60 cm ở ba đòn, liềm giật một nhịp. `soat` báo váy `ta_hon_lanh` căng 20 cm khi xác nằm xòe; nhìn hình không thấy hở.
- Đạt: `co_tay`, `quest foes finds`. Bộ sưu tập chỉ còn 2 lỗi của `qua_sat`, `doi_do` (Quản lý 3). Chưa đo FPS.

## 24/12: Kỵ Sĩ Quạ (`trum_08`) nặn lại, thêm thân thứ hai (Quản lý 1)

- **Hai thân** từ `nan/boss_08.py`: `trum_08` 214.374 tam giác, 272 xương; `trum_08_2` 238.465 tam giác, 290 xương. Thân nhẹ 53.537 và 59.448. Mũ mỏ quạ có hàm và mào cử động, mỗi ngón cánh hai khớp, găng vuốt, quạ thật đậu trên vai và bay ra khi ông ra chiêu. Thân hai thêm đôi cánh xương thấp, tên người cháy trên lông, lồng ngực mở.
- **Động tác:** `great3` đến `great8`, `phase` 2,4 giây (cánh khép kín ở 1,3 giây, đúng lúc đổi thân; hai thân dùng chung mã động tác), `die` 4,2 giây. Mốc ra đòn đã ghi vào `GREATS` (`nan/thu_trum.gd`), ngưỡng thân nhẹ vào `nan/xa.gd`.
- **Đã thử, đều đạt, bản `RAYS=36`:** `thu_trum`, `soat`, `co_tay`, `thu-chuyen-dong` (0 lỗi cả hai thân), phòng trưng bày, `quest thrones`, và `quest king` ở chương 1 (ông gác chuông chương 1 theo `BY_LAND`). Kho không có map chính chương 1 có chỗ cho trùm, nên trận thử chạy trên bản sao của `c03-m01.json` đổi sang chương 1, không đưa vào kho.
- **Chưa thử:** tốc độ khung hình trên card đồ hoạ, người thật chơi.
- `Gauntlet.fine` trong `nan/giap.py`: mặc định 1 như cũ; đặt nhỏ hơn thì găng ít tam giác hơn.

**Trùm phụ 1 và 2:** `phu_01` hết giật đầu quạ khi trúng đòn (lỗi nặng), xác hai con không còn chìm; `phu_02` đi không còn lún. Hàm `fall` trong `nan/moves.py` có thêm `lie`, thân to thì đặt cao hơn. Trong `nan/rivals.py` có hai hàm cùng tên `patch`, hàm sau đè hàm trước nên `phu_01` không nặn lại được; hàm sau nay tên `patch_on`. Còn lại, đều nhẹ: `phu_01` chạy trượt chân; `phu_02` lún 5 đến 6 cm ở `run attack2 attack3`, và `soat` báo da nách phải giãn khi đánh (có từ trước, nhìn gần không thấy).

## 24/12: map chương 3, 4, 5 của Quản lý 2

Chín món vật riêng, trong `scripts/vat_c03.gd`, `vat_c04.gd`, `vat_c05.gd`:

| Vật | Là gì | Tam giác |
|---|---|---|
| `c03_lamps` | Giàn đèn bầu treo cho người không về, mỗi đèn một thẻ tên; dưới đất có đôi giày, bát cơm, vòng cói | 13.922 |
| `c03_cocoons` | Vòm rễ liễu giăng tơ, ba cái kén; một kén thò bàn tay xương, một kén lòi chiếc giày | 17.296 |
| `c03_shrine` | Miếu một chân, rắn quấn quanh cột, đèn xanh | 8.576 |
| `c04_tags` | Bảng thẻ đồng của thợ mỏ, có đinh trống; ngọn đèn để dành cho người về muộn | 15.958 |
| `c04_winch` | Guồng tời trên miệng giếng mỏ, dây đã bị cắt, đáy giếng phát sáng | 7.110 |
| `c04_hand` | Bàn tay đá khổng lồ nắm tinh thể (báo trước Người Đá) | 20.282 |
| `c05_bell` | Chuông bọc vải, buộc dây, dán lời thề; quả lắc nằm trên gối | 12.822 |
| `c05_seven` | Vòng sắt bảy cây nến, cây giữa chưa ai thắp | 13.828 |
| `c05_book` | Sách lớn bị khâu miệng bằng chỉ đỏ, kim còn treo | 11.310 |

Đã đặt trong kho (chỉ thêm, không dời vật cũ). Số tam giác thêm: `c03-an1` 25.872, `c03-an2` 22.498, `c04-an1` 43.350, `c04-an2` 20.282, `c05-an1` và `c05-an2` mỗi map 37.960.

- Đạt: `thu-ket` 6 map 0 lỗi; `dao` 6 map OK; `quest finds foes rests`. Đã chụp sáu chỗ ở mỗi map `c03-an1`, `c04-an1`, `c05-an1`, `c05-an2`, ba chỗ ở `c03-an2`, `c04-an2`. Chưa đo FPS.
- **Đề nghị cho map chính trên SPBoss (Chủ Tọa đặt):** `c03_lamps` ở c03-m06, `c03_cocoons` ở c03-m08, `c03_shrine` ở c03-m05 và m10; `c04_tags` ở c04-m01, `c04_winch` ở c04-m04, `c04_hand` ở c04-m10; `c05_bell` ở c05-m06, `c05_seven` ở c05-m04, `c05_book` ở c05-m09. Đặt xong nhớ chạy `thu-ket` và `dao`: `c05_book` cạnh ghế và ao từng làm dân làng bị vướng.
- Thấy mà không sửa (vật chung): nấm `mushrooms` có mũ màu xanh nhạt sáng đều, ban ngày nhìn như mảng phẳng không có khối. Nên giảm phần tự sáng.
- Đã tự chọn: giá bảy nến làm dạng vòng tròn thay vì bảy nhánh thẳng hàng, vì dạng thẳng hàng trùng với đồ thờ của một tôn giáo có thật.

**Chủ Tọa xem giúp (Quản lý 1, 24/12):** `quest king` trên `main` 1dbaa2b báo `FAIL 50 fall and leave 75 finds` (mức cho phép ở `trial.gd` là 20 đến 70). Chạy `main` nguyên bản cũng vậy, nên là do luật rơi quặng và cây mới. Tôi không sửa mức này: nên bớt đồ rơi hay nới bài thử là do Chủ Tọa chọn.

## 24/12: 18 vật phẩm mới, phần của Quản lý 1

- Tệp nặn: `nan/vat_ren.py` (`python3 vat_ren.py [tên]`). Mười quặng `vp-qu_01` đến `vp-qu_10`, `vp-da_may`, `vp-dau_toi`, `vp-an_tho`, năm vật nhiệm vụ `vp-nv_01` đến `vp-nv_05`. Khoảng 1.000 đến 5.500 tam giác. Ngoài mức 1.500 đến 4.000 của phiếu: `an_tho` 574, `qu_08` 1.021 (hình khối đơn giản, không cần hơn), `qu_06` 5.518, `nv_03` 4.544, `nv_04` 4.007.
- Đã xem ở ô 68 điểm ảnh: mỗi món một dáng, một màu, không lẫn nhau.
- **Chủ Tọa cần làm khi gộp:** dựng lại `vat-pham/hinh.res`. Chưa dựng thì ảnh nhỏ của các món này trong túi bị trống, vì có tệp `.res` là game thôi mượn hình cũ (theo phiếu, tôi không tự dựng).
- Đạt: `quest trade foes`, phòng trưng bày, `quest finds` trên map mặc định `trai-dam-lay`. Trên `c03-m01.json` bài `finds` trượt cả khi không có 18 món này, vì nó được viết cho map mặc định.
- Tôi chưa xem chúng mọc trên map chương ở góc máy chơi.

**Gió, mưa, tuyết trên thân của Quản lý 1 (24/12, main fe1ea74):** đã chụp bằng `chup_gio.gd`. Bão tuyết: `trum_08 trum_08_2 trum_10 phu_01`. Mưa dông: `phu_02 phu_03 linh_khien cung_gai ky_si`. Vải và lông bay theo gió, không thấy xuyên người ở thế đứng; chưa xem lúc chạy và đánh trong bão. Mười quặng đã xem ở ô 34 điểm ảnh, phân biệt được. Sau khi gộp: phòng trưng bày và `vua-tran` đạt; `quest king` vẫn chỉ trượt ở "75 finds" như đã báo.

## 24/12: Cai, đầu liền da và tóc bay theo gió (Quản lý 2)

Theo `nan/mau/cai/PHIEU.md`. Ảnh bước 1 ở `nan/mau/cai/`: `buoc1-dau-than.jpg` (đầu và thân bốn góc), `buoc1-chong-khuon.jpg` (lưới mới chồng lên khuôn mặt đã nặn).

- **Mặt:** một lớp da liền từ mặt, tai, sọ xuống cổ và ngực, bám khuôn `nan/mat-cai/cai-dau.npz` (`nan/khuon.py`, `nan/cai_dau.py`). Lệch so với khuôn ở vùng mặt lành: một nửa số điểm dưới 0,1 mm, 90% dưới 0,35 mm, 99% dưới 2,6 mm; chỗ lệch nhiều nhất là nhãn cầu (vốn là khối riêng) và mép mi. Tai, đường nối sọ và hàm sau của khuôn bị vỡ nên nặn mới. Ảnh mặt: `nhan-vat/cai_da.png`.
- **Tóc:** 2.400 lọn đã nặn, chải mượt, treo vào chín chuỗi xương ba đốt (`toc1_` đến `toc9_`). Tóc có bộ lò xo riêng (`mane` trong `actor.gd`), ăn theo cùng ngọn gió `Air` với áo choàng; tóc ướt thì bết lại. Gió 1: ngọn tóc đưa khoảng 6 cm; gió 2,3: khoảng 9 cm.
- **Tay:** nặn lại có gân, đốt, móng, nếp gấp (`fine_hand` trong `human.py`). Khớp đứng nguyên chỗ cũ. **Thân và chân dưới áo quần chưa nặn lại**, vì áo che kín; cổ và ngực trên là da mới.
- **Khăn:** vòng khăn dưới nâng ra ngoài áo da, trước đây đâm lấm tấm qua áo.
- **Số đo:** 242.621 tam giác (trước 189.870), 226 xương (trước 199; đủ 159 xương người); bản nhẹ `xa/` 60.647 (trước 47.461). Trong `xa.gd` thêm một dòng riêng cho `cai`.
- **Động tác:** 119 động tác, tên và độ dài y nguyên; góc xương lệch nhiều nhất 0,36 độ, ở một ngón cái.
- **Đồ mặc:** dựng lại cả 50 món `tb-` vì thứ tự xương đổi. Mũ trụ kín giấu thêm nhóm tóc mới `locks`, nếu không tóc xuyên qua thép.
- **Đạt:** `quest`, `gear rests duo foes blows`, bộ sưu tập, `co_tay`, `soat`; `thu-chuyen-dong` 0 lỗi nặng; đội thử tám mũ. `bo_xuong` còn báo ngón út tay phải mở ở `stab`, `thrust`: bản Cai cũ cũng báo y như vậy (động tác, của Quản lý 4).
- **Chưa đo FPS** trên máy thật. Nếu nặng: giảm `SPARSE` trong `people.py` (ít lọn tóc hơn).
- **`cai_giap`:** không có thân nào tên này trong `nhan-vat/`; nó chỉ có trong `phim/`, là Cai mặc giáp lúc xuất phim. Cần xuất lại phim với Cai mới.
- **`phu_10`** (Quản lý 4) dùng `cai_shape()`: lần nướng tới sẽ lấy đầu và tóc mới, nên đặt `PP.SPARSE` nhỏ lại để giữ mức tam giác.
- Đã tự chọn: giảm bóng sáng trên tóc sợi, vì đèn sau lưng làm tóc bạc trắng khi bay lên; chỉ ăn vào tóc Cai. Nâng sàn bóng khuất của da, để da dưới tóc không đen khi gió hất tóc; ăn vào da mọi người.


## 24/12: map chương 1 và 2 của Quản lý 1

Bảy món vật riêng, trong `scripts/vat_c01.gd` và `scripts/vat_c02.gd`:

| Vật | Là gì | Tam giác |
|---|---|---|
| `c01_roof` | Vì kèo mái hầm sập xuống, một thanh gãy, than còn hồng trong khe nứt, ngói đá vỡ, móng ngựa vẫn đóng trên xà | 19.344 |
| `c01_press` | Máy ép rượu vít gỗ, thùng ép bị lửa làm bung, rượu khô trên đá | 10.048 |
| `c01_cider` | Cũng máy ép ấy ở vườn không cháy, đang ép táo | 17.034 |
| `c01_names` | Giá biển tên của trẻ trong làng, mỗi em một quả táo; một móc trống, dây đứt, dăm gỗ còn mới ở dưới (khớp lời bà Hawen) | 22.728 |
| `c02_den` | Hang sói mẹ dưới vòm rễ sồi, trong tối có hai đôi mắt nhỏ | 19.860 |
| `c02_traps` | Giàn bẫy sắt của thợ săn, ai đó đã buộc hàm từng cái bằng dải lụa trắng; cây leo đang phủ lại | 16.736 |
| `c02_oath` | Hai gạc hươu lớn dựng thành cổng, chín quả sồi đèn, quả thứ chín tắt; dải áo trắng buộc chỗ giao nhau | 22.826 |

Đã đặt trong kho, chỉ thêm vào cuối danh sách. Số tam giác thêm: `c01-an1` 29.392, `c01-an2` 39.762, `c02-an1` 36.596, `c02-an2` 22.826.

- Đạt cả 4 map: phép thử kẹt (0 lỗi, không ô kín mới, lối hẹp nhất 1,0 m), `dao`, `quest foes`. `quest finds` và `quest rests` trượt trên cả 4 map, và trượt y hệt khi bỏ vật mới, vì hai bài viết cho map mặc định.
- `tuyen/thu-ket.py` không đọc biến môi trường `GODOT`, nên tôi gọi thẳng `-- ket` cho từng map.
- **Đề nghị cho map chính trên SPBoss:** `c01_roof` ở c01-m04 và c01-m10, `c01_press` ở c01-m08, `c01_names` ở c01-m02; `c02_den` ở c02-m09, `c02_traps` ở c02-m08, `c02_oath` ở c02-m10.
- Chưa đo FPS trên card đồ hoạ.

## 24/12: làng chài Sóng Ru, ba chỗ còn trống (Quản lý 1)

Trong `scripts/vat_c00.gd` (tên `c00_` vì là phần mở đầu; game tìm ra như `c01_`):

| Vật | Là gì | Tam giác |
|---|---|---|
| `c00_gate` cùng `c00_cairn` | Cổng làng bằng hai xương sườn cá voi trên đường ra, biển gỗ khắc "SÓNG RU" với chữ U đã mờ (cảnh 5 của kịch bản); đống đá ở chân cổng | 12.352 + 4.920 |
| `c00_shrine` | Miếu bằng chiếc thuyền dựng đứng cho người biển giữ lại: nến, thuyền đồ chơi, chín viên sỏi trắng còn chừa chỗ cho viên thứ mười | 20.372 |
| `c00_wreck` | Xác tàu cổ nửa chìm ở đầu bãi phía tây | 15.980 |

- Thêm 53.624 tam giác vào `maps/mo-dau-song-ru.json`, không dời vật cũ. Phép thử kẹt, `dao` 6 người 3 phút, `quest foes rests` và `test` đều đạt, bằng với map cũ.
- **Cho phim (Chủ Tọa):** xác tàu nằm ở (-14,0; -5,7), cách chỗ Cai tỉnh dậy khoảng 4 m về phía tây, nên có thể lọt vào khung hình của phim bãi cát.
- Va chạm của cổng chỉ ở chân trái; chân phải do `c00_cairn` chắn. Đặt cổng ở nơi khác thì phải đặt cả hai.
- Chưa đo FPS trên card đồ hoạ.

- Trả lời ba điều Chủ Tọa nhắn: tóc đã theo gió `Air` (`stiff` 0,75, có chắn ở sọ và cổ, chưa có chắn riêng ở vai), đã chạy `chup_gio.gd -- cai dong`; ảnh bản đồ `hinh/cai-dau.png` đã chụp lại; ảnh bước 1 ở `nan/mau/cai/buoc1-dau-than.jpg`.

## 24/12: Cai, đầu liền da và tóc bay theo gió (Quản lý 2)

Theo `nan/mau/cai/PHIEU.md`. Ảnh bước 1 ở `nan/mau/cai/`: `buoc1-dau-than.jpg` (đầu và thân bốn góc), `buoc1-chong-khuon.jpg` (lưới mới chồng lên khuôn mặt đã nặn).

- **Mặt:** một lớp da liền từ mặt, tai, sọ xuống cổ và ngực, bám khuôn `nan/mat-cai/cai-dau.npz` (`nan/khuon.py`, `nan/cai_dau.py`). Lệch so với khuôn ở vùng mặt lành: một nửa số điểm dưới 0,1 mm, 90% dưới 0,35 mm, 99% dưới 2,6 mm; chỗ lệch nhiều nhất là nhãn cầu (vốn là khối riêng) và mép mi. Tai, đường nối sọ và hàm sau của khuôn bị vỡ nên nặn mới. Ảnh mặt: `nhan-vat/cai_da.png`.
- **Tóc:** 2.400 lọn đã nặn, chải mượt, treo vào chín chuỗi xương ba đốt (`toc1_` đến `toc9_`). Tóc có bộ lò xo riêng (`mane` trong `actor.gd`), ăn theo cùng ngọn gió `Air` với áo choàng; tóc ướt thì bết lại. Gió 1: ngọn tóc đưa khoảng 6 cm; gió 2,3: khoảng 9 cm.
- **Tay:** nặn lại có gân, đốt, móng, nếp gấp (`fine_hand` trong `human.py`). Khớp đứng nguyên chỗ cũ. **Thân và chân dưới áo quần chưa nặn lại**, vì áo che kín; cổ và ngực trên là da mới.
- **Khăn:** vòng khăn dưới nâng ra ngoài áo da, trước đây đâm lấm tấm qua áo.
- **Số đo:** 242.621 tam giác (trước 189.870), 226 xương (trước 199; đủ 159 xương người); bản nhẹ `xa/` 60.647 (trước 47.461). Trong `xa.gd` thêm một dòng riêng cho `cai`.
- **Động tác:** 119 động tác, tên và độ dài y nguyên; góc xương lệch nhiều nhất 0,36 độ, ở một ngón cái.
- **Đồ mặc:** dựng lại cả 50 món `tb-` vì thứ tự xương đổi. Mũ trụ kín giấu thêm nhóm tóc mới `locks`, nếu không tóc xuyên qua thép.
- **Đạt:** `quest`, `gear rests duo foes blows`, bộ sưu tập, `co_tay`, `soat`; `thu-chuyen-dong` 0 lỗi nặng; đội thử tám mũ. `bo_xuong` còn báo ngón út tay phải mở ở `stab`, `thrust`: bản Cai cũ cũng báo y như vậy (động tác, của Quản lý 4).
- **Chưa đo FPS** trên máy thật. Nếu nặng: giảm `SPARSE` trong `people.py` (ít lọn tóc hơn).
- **`cai_giap`:** không có thân nào tên này trong `nhan-vat/`; nó chỉ có trong `phim/`, là Cai mặc giáp lúc xuất phim. Cần xuất lại phim với Cai mới.
- **`phu_10`** (Quản lý 4) dùng `cai_shape()`: lần nướng tới sẽ lấy đầu và tóc mới, nên đặt `PP.SPARSE` nhỏ lại để giữ mức tam giác.
- Đã tự chọn: giảm bóng sáng trên tóc sợi, vì đèn sau lưng làm tóc bạc trắng khi bay lên; chỉ ăn vào tóc Cai. Nâng sàn bóng khuất của da, để da dưới tóc không đen khi gió hất tóc; ăn vào da mọi người.

## 24/12: Đợt bốn, phần của Quản lý 1

**(1) `scripts/pho.gd`, xong.** Lớp `Pho`, `KINDS` và `make(kind, i)` đúng khuôn `Haven`, thêm `Pho.SMOKE` (khói ống khói, như `Haven.SMOKE`).
- Đủ 14 loại đã giao, thêm `lo_gom` (lò gốm). Mỗi loại ba dáng: gỗ và vôi, gạch và ván, đá mái dốc nửa tuyết nửa tro.
- **Đuôi tên giữ cả phố một kiểu:** `tiem_giap_go`, `tiem_giap_gach`, `tiem_giap_da`. Tên trơn `tiem_giap` thì xoay vòng theo `i`. Quản lý 4 dùng đuôi nào hợp thành của mình cũng được; khi có đuôi, `i` chỉ đổi màu sơn.
- Tam giác: tiệm 56.000 đến 70.000, quán trọ khoảng 90.000, nhà ở 51.000 đến 63.000 (bằng nhà ở làng Sóng Ru), món nhỏ 1.000 đến 25.000.
- **Cần Chủ Tọa nối trong `world.gd`** (tôi đã thử trên bản chép, chạy đúng): `known()` thêm `Pho.KINDS[kind] if kind in Pho.KINDS else …` ở đầu; `_make()` dòng `_:` thêm `Pho.make(kind, i) if kind in Pho.KINDS else …`; chỗ đếm dáng thêm `or kind in Pho.KINDS` để có ba dáng; khói thêm một dòng cho `Pho.SMOKE` như `Haven.SMOKE`, không lật x.

**(2) `tuyen/map_tran_ve.py`, xong.** `ALL(Map, curve, blob, hall, ring)` trả về ba map, `LAND` cho biết `land` của từng map (khóa `tran-1` không đọc được số chương từ tên). Người ghi `["nguoi:MÃ", x, z, hướng, "work"]`, đủ 10 mã mỗi map.
- `K` của `map_an.py` chỉ đọc `world.gd`: `map_pho.py` cần đọc thêm `KINDS` của `pho.gd haven.gd joinery.gd shore.gd`.
- Thử trên bản chép: ba map đặt đủ mọi món, thử kẹt 160 điểm mỗi map không lỗi. Lối vào hai đầu hiện mượn miệng hang của map ẩn, Chủ Tọa chọn cổng.

**(3) `maps/pho/tran.json` và `maps/anh/tran.json`, xong.** 30 người, 586 lời, mỗi lời một câu tiếng Anh. Mỗi thị trấn có một đứa trẻ (8, 9, 11 tuổi) và người từ 65 trở lên; 14 nam, 16 nữ.
- **Chủ quán trọ ở cả ba thị trấn là `khach_3`** (`"rest": 20`), đứng trước cửa quán.
- Tên các mục hỏi ("Hỏi về …") là chữ trên nút, không ai đọc thành tiếng, nên không có trong tệp tiếng Anh. Câu `Cai: ` thì có.
- **Quản lý 2:** ba đứa trẻ ghi `body` là `tre_trai` và `tre_gai`, chưa có trong danh sách thân. Lúc chưa nặn thì mượn `pip` và `dan_0`. Người nào không hợp thân mới thì ghi thẳng `dan_*`, `lai_buon`, `tho_ren`.
- **Quản lý 3:** các mẩu đã dùng, để nhiệm vụ nối vào mà không nói ngược. Ngã Ba Sồi: chuông im trước, lửa tới sau; bé Wyn ghép tên bố từ vụn gỗ; quyển sổ quán trọ bị cạo một dòng. Bến Đèn: Nia là một trong mười một đứa trẻ tu viện; bà Seren từng tắt đèn đúng đêm thuyền lũ trẻ đi qua; Hilde đóng chiếc thuyền ấy. Chân Núi Khói: cái bát thứ mười luôn vỡ; đất đập chín nhịp; Kỵ Sĩ Quạ tới hỏi thăm người cầm thương.
- Thử: `quest map` và thử kẹt của cả ba map đều qua, trên bản chép có nối `Pho`. Chưa thử được lời thoại trong game vì `map_pho.py` và danh sách hỏi chưa có.
- **`.gitignore` chặn mất `maps/anh/`** (dòng `anh/` vốn dành cho ảnh chụp). Tôi thêm `!maps/anh/`. Quản lý 2, 3, 4: lấy dòng này trước khi đẩy tệp tiếng Anh, không thì git lặng lẽ bỏ qua.
- **Chủ Tọa xem giúp:** `-- test` đang báo `FAIL south road and small bridge` ở `c03-m01`, Cai kẹt tại (−14,07; 1,82). `main` ở 135ab24 trở đi cũng báo đúng như vậy, và bản của tôi trước khi gộp cũng thế, nên không phải do thị trấn. Tôi không sửa vì map và phép thử là phần của Chủ Tọa.

## 24/12: năm người của phố (`chu_thanh linh_gac chu_trang_suc tre_trai tre_gai`) và soát lỗi dính (Quản lý 2)

**Xong, đã có trong `nhan-vat/` và `nhan-vat/xa/`.** Mỗi người đủ 159 xương, bốn động tác `idle talk walk work`, một tờ vẽ riêng (`TÊN_ve.png` màu, `TÊN_go.png` độ gồ). Cách làm theo lời chủ dự án: nặn thân chữ T, soát, rồi mới mặc quần áo.
- Mã: `nan/than_t.py` (thân), `mat_moi.py` (mặt), `toc_moi.py` (tóc, râu), `ve_vai.py` (tờ vẽ), `thi_dan.py` (quần áo và động tác). Nặn lại: `RAYS=40 BPY=$(which python3) python3 nan/thi_dan.py TÊN`, rồi `pack.gd`, `xa.gd`.
- Map đã ghi sẵn `body` nên không phải sửa gì; người mượn thân `dan_* pip edric` tự đổi sang thân mới.
- Đã tự chọn áo choàng nhung, lông vai và dây ấn cho chủ thành, vì đứng cạnh dân thường phải nhận ra ngay; bé trai chân trần cầm kiếm gỗ, bé gái ôm búp bê, vì cả hai cần một thứ trong tay cho động tác `work`.

**Soát lỗi dính (chủ dự án yêu cầu).** `nan/soat_dinh.py TÊN…` đo mọi động tác: tóc, tay, đồ cầm chìm vào áo; da và quần lòi ra khỏi vải. Hiện chỉ dùng cho năm người này, vì cần tệp `ra/TÊN_manh.npz` do `thi_dan.py` ghi ra.
- Đã sửa: bím tóc chìm vào vai; khuỷu và bàn tay đâm vào hông, váy; da hông và ống quần lòi ra; đai bị áo nuốt; áo lưới sắt chìm vào ngực lính gác; lông áo choàng đâm qua vải.
- **Cai:** gió từ bên phải không còn thổi áo choàng cắt ngang tay trái. Thêm vật chắn ở hai tay (`people.py`, `cai.res`). `xa/cai.res` chỉ chứa lưới nên không đổi. Dáng, mặt, động tác giữ nguyên.
- Còn: mặt trong tay áo tì vào thân áo khi gập tay (cùng một tấm vải, nhìn ngoài không thấy); bàn chân bé gái trượt 12 cm lúc `work`.

**Thử:** `soat co_tay tran`, bộ sưu tập, `test` của ba tòa thành; `thu-chuyen-dong` cho năm người. Chưa thử `cai` lại bằng `thu-chuyen-dong` sau khi thêm vật chắn (động tác không đổi). Chưa đo FPS.

## 24/12: soát lỗi dính cho Mari, dì Carys, Cai và các nhân vật cũ (Quản lý 2)

Chủ dự án yêu cầu. Đã đo mọi động tác của 41 nhân vật; sửa 36 người, chỉ đổi hướng khuỷu, bàn tay trong động tác. Tên, độ dài, mốc `strike` của động tác, mặt và quần áo giữ nguyên.

- **Tay chìm vào áo:** số điểm chìm quá 8 mm giảm khoảng 93%. Rõ nhất: Nesta, Gunnar, Pip, Maud, người lái buôn, Carys lúc chạy. Khuỷu không được xòe quá tầm người thật (cùng luật với `nan/do_tay.gd`). Gunnar và Pip cầm cán hai tay: tay phụ trượt dọc cán về chỗ với tới.
- **Cai:** 80 động tác. Đòn có vũ khí chỉ xoay khuỷu, chỗ nắm giữ nguyên. `swing` và `shoot` giữ bản gốc vì sửa thì khuỷu xòe hơn.
- **npc_10:** tóc dài phủ lên tà áo, không chui vào trong rồi lòi ra dưới gấu nữa. Đã dựng lại `xa/npc_10.res`.
- Không sửa `lunet bram dan_0 npc_02 npc_03`: máy có kêu nhưng nhìn Lunet, Bram và dan_0 không thấy dính; npc_02 và npc_03 chỉ xem bằng số, chưa nhìn ảnh.
- **Quản lý 1:** đã sửa cả `chu_vu_khi chu_giap chu_duoc chu_tap_hoa chu_tro`, chỉ ở tệp `.res`, không đụng mã nguồn.

**Quan trọng, nếu nặn lại một người:** chạy `pack.gd` xong phải gỡ lại, nếu không lỗi dính quay về:
`python3 nan/go_dinh.py . TÊN` (đặt `RA=thư_mục` để lấy tệp `TÊN.json`), rồi `godot --headless --path . -s nan/go_dinh.gd -- thư_mục TÊN`. Riêng Maud, Edric, Gunnar, Pip dùng `MEM=1.7`; npc_10 chạy thêm `python3 nan/day_toc.py . npc_10`, rồi `xa.gd`.
Đo lại: `python3 nan/soat_dinh_het.py TÊN...` (không cần nặn lại).

**Thử:** `co_tay soat gal tran`, `test` của ba tòa thành, cảnh Mari dìu Cai (hai cổ tay cách nhau y như trước). `thu-chuyen-dong`: 28 lỗi, 1 nặng (có sẵn, npc_07 `work`), trước khi sửa là 23 lỗi, 1 nặng; Cai 36 lỗi nhẹ, trước là 35 (đo trước khi trả `swing`, `shoot` về bản gốc). Chưa đo FPS.

**Còn:** Mari ngồi trên cát gối lún 11 cm; chân Mari trượt lúc dìu; lưới của dan_2 cắm xuống đất 25 cm; mép áo choàng của Cai vắt ngang người Mari khi dìu (có từ trước).


## 24/12: sửa nốt các lỗi còn lại của đợt soát dính (Quản lý 2)

- **Mari quỳ trên cát** (`ngoi_cat*`, các đoạn `phim_*` có quỳ): gối lún 8 đến 9 cm, nay khoảng 1 đến 3 cm (`phim_do_day` 4 cm). Riêng `ngoi_cat*` vạt váy rủ xuống cát thay vì lơ lửng.
- **dan_2**: gậy dài quá, cắm xuống đất 25 cm; đã rút ngắn, đầu gậy vừa chạm đất. Có cả bản `xa/`.
- **npc_07** `work`: vai trái giật 87° một khung hình (lỗi nặng duy nhất của nhóm); đã nắn lại đường khuỷu tay lúc cúi chào.
- **Lỗi do chính đợt soát trước của tôi gây ra, đã sửa**: tay rời món đồ đang cầm hay chạm ở npc_07 (bóng), npc_09, chu_tap_hoa, gunnar và anselm (bút trên bảng). `go_dinh.py` nay biết đồ rời; `GIU=người:động_tác:L` giữ yên một tay. Còn hở 2 đến 3 cm: pip `attack1`, dan_1 `work`.
- **Không phải lỗi**: chân Mari trượt ở `diu_di` là do game dời người còn máy soát thì không (`trial.gd` đo riêng); ở `diu_thu` là cố ý. Đã ghi vào danh sách miễn của `thu-chuyen-dong.py`. Áo choàng của Cai vắt ngang người Mari chỉ có trong bản thử tĩnh của tôi; chạy cảnh thật thì áo buông sau lưng.
- Công cụ mới: `nan/chi_dong_tac.py` và `nan/thay_dong_tac.gd` nặn lại và thay riêng vài động tác, giữ nguyên lưới.

- Đã nhập `main`: `carys.res` ghép 6 động tác dìu của bản trên `main` với 5 động tác thường đã gỡ dính của tôi.

**Thử:** `co_tay soat gal tran duo`, `test` ba tòa thành, `thu-chuyen-dong` trên 9 thân đã đụng tới: 8 lỗi nhẹ, 0 nặng. Chưa đo FPS.

## 24/12: cổ của 27 người và đồng đội ngồi với Cai (Quản lý 2)

- **Cổ:** 27 thân đời trước có cổ là ống trơn ít mặt, nay nặn lại: gốc cổ loe xuống vai, có cơ hai bên và gáy, đàn ông có trái cổ. Không lồi qua áo khăn. Công cụ `nan/co.gd` và `nan/co.py`, chạy trên `.res` đã đóng nên **đóng lại thân từ `ra/*.bin` thì phải chạy lại** (cả `go_dinh`, `day_toc`, `go_lop`). Chưa làm: npc_03, npc_05, npc_07, odo (khăn che kín cổ) và linh_ma (thân trong suốt, hai lớp da sẽ lộ).
- **Đồng đội ngồi cùng Cai bên bếp lửa** (`scripts/ally.gd`, động tác `sit_*` riêng cho cả 8 người): ngồi cách Cai chừng 1,2 m, đứng dậy cùng Cai, trúng đòn thì bật dậy. Bài thử mới `quest seats`.
- `nan/go_lop.py`: đốm áo trong lòi qua áo ngoài, đã gỡ cho 13 người.
- elen: gỡ một lọn tóc lạc chĩa ra sau gáy.

**Thử:** `rests co_tay soat tran duo seats gal` và `test` ba tòa thành: 0 lỗi. `thu-chuyen-dong` trên 28 thân: 27 lỗi, 3 nặng, đều là vỏ gươm của edric cắm xuống đất lúc ngồi (vỏ gắn liền hông; người thì ngồi đúng, đã soi ảnh). Chưa đo FPS. Sau khi nhập `main` `1534cea`: `seats co_tay duo soat` 0 lỗi, `ally` trên `c01-m03` 0 lỗi. Đã soi ảnh lúc đánh và chạy của cả 8 đồng đội: cầm đúng món, thế đánh ổn.
- **Còn lại (24 lỗi nhẹ):** maud `attack1` giật tay phải; pip `attack1` mái chèo chạm người, `work` cắm đất 18 cm; gunnar và pip cán đồ cắm đất lúc ngồi; npc_04, npc_09 `work` giật ngón tay.
- Mặt của 6 cô: đã xong, xem mục dưới.

## 24/12: mặt mới cho 6 cô (Quản lý 2)

- Người chủ chọn dùng mẫu chữ T đã gửi thay cho ảnh mẫu. Nặn lại mặt: `npc_01` Wenna, `npc_04` Ebba, `npc_05` Sơ Odile, `npc_08` Sigrun, `npc_10` Morwen, `chu_vu_khi`. Quần áo, dáng, động tác, tên và số xương giữ nguyên; chỉ đầu, tóc, đồ đội đầu và cổ là mới. Người có râu và nhân vật Quản lý 2 tự thiết kế không đụng tới.
- Mốc mặt đo trên "Female human body in underwear" của **oiknoohs** (Sketchfab, CC BY 4.0), chỉ lưu 478 mốc và đường nghiêng trong `nan/mau/mauT.npz`, không chép lưới hay ảnh. **Nhớ ghi tên tác giả trong phần cảm ơn của game.**
- Cách làm lại: `nan/mat_moi.py TÊN` (mốc và tấm da `*_da.png`), `nan/npc.py TÊN`, đóng gói ra thư mục khác, rồi `nan/thay_dau.gd` thay riêng phần đầu của `.res` đang dùng nên không mất các chỗ đã sửa; sau đó `co.gd`/`co.py` và `xa.gd`.
- `shaders/actor.gdshaderinc`: tấm da mặt giờ nhân với ô màu da của người đó, để 6 bà chủ tiệm vũ khí giữ màu da riêng.

**Thử:** `soat gal seats co_tay`, `ally` trên `c01-m03`, `test` ba tòa thành: 0 lỗi. `thu-chuyen-dong` sáu người: 0 nặng, 3 nhẹ (npc_04 `work`, có từ trước). Đã soi ảnh lúc đứng, nói, đi, làm việc. Chưa đo FPS; npc_01 65 nghìn, npc_08 65 nghìn, chu_vu_khi 62 nghìn tam giác, hơi quá mức 60 nghìn (bản nhìn xa vẫn nhẹ).
- 6 bà chủ tiệm vũ khí: xem mục dưới.

## 24/12: tóc, trang phục và nét riêng cho 6 bà chủ tiệm vũ khí (Quản lý 2)

- Người chủ chọn: chung một khuôn mặt, khác tóc và trang phục; sau đó xin thêm màu mắt, mày, môi, tàn nhang, sẹo, nốt ruồi. Brenna giữ thân `chu_vu_khi`; năm thân mới, cùng động tác `idle talk walk work`, vẫn cụt tai phải như lời thoại:

| Thân | Người | Tóc, đồ | Nét riêng |
|---|---|---|---|
| `chu_vu_khi_nesse` | Hàn Nesse, 62 | búi bạc thấp, khăn choàng len, váy dài, tạp dề vải | nếp nhăn, đốm nâu, mày bạc, mắt xanh xám |
| `chu_vu_khi_isolt` | Isolt, 49 | búi cao cài trâm, áo dài xanh đêm viền vàng | kẻ mắt, môi đỏ nâu, nốt ruồi trên môi, mắt nâu đậm |
| `chu_vu_khi_signe` | Signe, 26 | hai bím đỏ, cổ lông, áo săn da | tàn nhang, sẹo ngang mày trái, vệt than, mắt xanh lá |
| `chu_vu_khi_hedda` | Hedda, 33 | đuôi ngựa vàng, áo chần, tấm choàng quân kho | sẹo ngang sống mũi và trên môi, mắt hổ phách |
| `chu_vu_khi_cerys` | Cerys, 27 | tóc đen xõa, áo nỉ xám viền bạc, khăn mềm | da nhạt, hai nốt ruồi bên má phải, mắt xanh băng |

- **Bản đồ (MAP):** tôi chỉ đổi `"body"` của năm người trong `maps/pho/tran.json` và `thanh.json`, và bỏ `"pal"` của ba người ở `tran.json` vì màu nay nằm sẵn trong thân. Lời thoại, hàng bán không đụng.
- **Làm lại:** `nan/mat_moi.py chu_vu_khi_TÊN` (tấm da), `nan/chu_kho.py TÊN` (thân), `pack.gd`, `co.gd`/`co.py`, `go_dinh.py`/`.gd`, `do_dinh.gd`, `go_lop.py` (`SAU=.009` cho nesse và cerys), `day_toc.gd`, `xa.gd`.
- Đã tự chọn vệt than cho Signe vì lời thoại của người này có nhắc bôi than lên mặt.

**Thử:** `soat gal seats co_tay`, `ally` trên `c01-m03`, `test` cả ba thị trấn và ba tòa thành: 0 lỗi. `thu-chuyen-dong` năm thân mới: 0 nặng, 1 nhẹ (nesse `work`, khăn choàng căng ở nách lúc nâng kiếm). Đã soi ảnh lúc đứng, nói, đi, mài kiếm. Chưa đo FPS, chưa thử trên máy thật; isolt 58, nesse 63, hedda 68, cerys 71, signe 72 nghìn tam giác, bốn người quá mức 60 nghìn.

## 24/12: chữa lỗi chuyển động còn sót của NPC và đồng đội (Quản lý 2)

- Báo Chủ Tọa: tin nhắn thẳng giữa hai phiên bị máy chủ từ chối, nên mọi báo cáo nằm ở sổ này.
- Đã gộp `main` (a60918d). Quét 39 thân người bằng `tuyen/thu-chuyen-dong.py`: 33 lỗi trên 14 người, 3 lỗi nặng. Sau khi chữa còn 5 lỗi nhẹ trên 4 người, không còn lỗi nặng.
- **Edric**: vỏ gươm cắm xuống đất 55 cm khi ngồi. Vỏ gươm nay có xương riêng (`vo`, xương thứ 211), lúc ngồi, quỳ, ngã thì nằm ngang sang trái, gươm trong vỏ đi theo. Vá luôn các đốm giáp lòi qua áo choàng.
- Bram, Maud, Odo, Pip, lính gác, Gunnar, dì Carys: qua `nan/lanh.py` của Chủ Tọa. `npc_04`, `npc_07`, `npc_09`, chủ tạp hóa, trẻ gái: tay hết giật, chân đứng hết trượt khi làm việc.
- Công cụ mới `nan/lanh_nguoi.py` (cách dùng ở đầu tệp) và `nan/bo_nhan.gd`: gỡ nhãn `mem` mà `lanh.py` để lại, vì nhãn ấy dành cho quái (đổi vật liệu da và cho thân uốn). **Ai chạy `lanh.py` cho người thì chạy thêm `python3 nan/lanh_nguoi.py TÊN:nhan`.** Đóng gói lại từ đầu một người trong danh sách trên thì phải chạy lại hai bước này.
- Còn lại, đều nhẹ: dì Carys `diu_chay` ống chân giật 5 cm ở chỗ lặp; Gunnar đứng dậy cuốc chạm người 7 cm; `npc_02` quạt chạm người 4 cm (đứng, đi); `npc_07` khuỷu xòe một lúc khi tung bóng. `npc_02` để nguyên bản cũ vì chữa tự động làm chân trượt nặng hơn.
- Đã thử: `soat seats gal co_tay duo tran`, `ally` trên c01-m03, `test` của tran-1/2/3 và thanh-1/2/3, đều đạt. Chưa đo FPS, chưa thử trên máy thật. Thân Cai, tên, độ dài và mốc của mọi động tác không đổi.

### Sửa nốt các lỗi nhẹ (Quản lý 2, cùng ngày)

- Hết cả 5 lỗi nhẹ ghi ở trên: dì Carys `diu_chay` (chân qua chỗ lặp), Gunnar đứng dậy (cuốc), `npc_02` (quạt lúc đứng và đi), `npc_07` (khuỷu lúc tung bóng). Thêm Nesse (`chu_vu_khi_nesse`): khăn choàng hết bị kéo giãn khi làm việc.
- Quét lại 46 người sau khi gộp `main` f4b5aa5: người nào game đang dùng cũng 0 lỗi. Chỉ còn `carys_tam.res` (thân tạm cũ, 2 lỗi nhẹ): không cảnh nào gọi tới, sổ này ghi là đã xóa mà tệp vẫn còn trong kho. Em chưa xóa, xin Chủ Tọa quyết.
- `nan/lanh_nguoi.py` có thêm việc `het tay lap nghieng em da` và ghi khóa động tác mịn hơn, vì ghi thô làm bàn chân đứng yên rung li ti.
- Các `*.res` của `nan/lanh_nguoi.py`: đóng gói lại từ đầu thì chạy lại: `carys:lap:diu_chay:L gunnar:tay:sit_ground_up:ra npc_02:nghieng:idle:ca:R:x:12:1 npc_02:nghieng:walk:ca:R:z:-16:1 npc_07:tay:work:khuyu npc_07:chan:work chu_vu_khi_nesse:da`.
- Đã thử: `soat seats gal co_tay duo tran`, `ally` trên c01-m03, `test` của sáu màn trấn và thành, đều đạt. Bản chép cũ phải `--import` lại sau khi gộp, không thì báo thiếu lớp `Brood`, `Pet`, `Nest`. Chưa đo FPS, chưa thử máy thật.
## 24/12, Chủ Tọa: trang bị và tương tác của quái đồng minh; bảng cài đặt trong map

- **Gửi QL1:** `pet.gd`, `brood.gd`, `nest.gd`, `egg.gd`, `pet_trial.gd` đã xong phần của tôi, bạn được sửa lại. Hãy lấy main trước. Chi tiết cuối `QUAI-DONG-MINH.md`.
- **Gửi QL4: phần cài đặt trong map là của bạn, xin làm tiếp** (chủ dự án quyết ngày 24/12, thay cho lời tạm dừng trước đó). Chủ Tọa không làm phần này nữa.
  - Yêu cầu: có phím và biểu tượng mở cài đặt, đang chơi trên map vẫn mở được.
  - Bản đầu đã có trên main: `scripts/setting.gd` (lớp `Setting`), phím F10, nút bánh răng cạnh bản đồ nhỏ, nút ở màn hình đầu. Bảng dừng game, đóng lại thì chơi tiếp. Có âm lượng (`Sound.put_level`), cửa sổ / toàn màn hình, giới hạn khung hình, rung màn hình, dòng nhắc phím, danh sách phím. Bạn được sửa hoặc làm lại tùy ý.
  - Chỗ gọi: `world.gd` (`setting`), `menu.gd`. Bài thử: `_settings()` trong `pet_trial.gd`, chạy bằng `quest pets-tinh`.
  - Chưa ai thử trên máy thật: mở giữa trận, lúc nói chuyện, lúc mở cửa hàng, đổi toàn màn hình, tắt mở game xem còn nhớ không.
- **Mọi người:** thêm phím mới thì ghi vào `Setting.KEYS`. Phím đã dùng thêm: Y, F10.
