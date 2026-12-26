# Amber Vale: map chính của Avalon trong Unreal 5.9

Người làm: Quản lý 3, 25/12/2026, theo lời chủ dự án. Mọi Claude đều được đọc và dùng map này.

## Mở map

- Trên máy SPBoss: `E:\AI\Avalon-Map\AmberVale\AmberVale.uproject` (Unreal 5.9). Đây là một dự án riêng, đầy đủ, mở ra là vào thẳng map.
- Level: `/Game/Map/AmberVale/AmberVale`.
- Cần thử hoặc thêm đồ: chép cả thư mục ra chỗ của mình rồi làm trên bản chép. Bản ở `E:\AI\Avalon-Map` là bản chung.
- Bản đang làm của Quản lý 3 là `E:\AI\Avalon-Rung`. Map rừng cũ `/Game/Rung/AmberFord` vẫn còn nguyên.

## Kích thước và toạ độ

- Vùng tròn bán kính 159 m, diện tích 79.423 m², gấp 5,00 lần map cũ (126 × 126 m). Map cũ nằm nguyên ở giữa.
- Mũi đất phía nam có làng Oakheart, dài thêm khoảng 130 m.
- Mọi toạ độ dưới đây tính bằng mét: x sang phải (đông), y lên trên (bắc), z là độ cao. Trong Unreal: `(x, -y, z) * 100`.
- Phá bắc có nghĩa trang và pháo đài Crowspire, từ y = 160 tới y = 380, ngăn với đất liền bằng một khe núi sâu.
- Rìa map là vách đá dựng đứng, xếp tầng như vách đá biển thật; chỉ vịnh cát và một vũng nhỏ là đi xuống biển được. Sườn dốc trong đất liền là đá có gân và bậc vỡ, không phủ cỏ hay sỏi.
- Mặt biển z = -5. Hồ gương 14,9. Hồ ngập -4,4.

## Các vùng

| Vùng | Chỗ (x, y) | Điểm nổi bật |
|---|---|---|
| Amber Ford (map cũ) | 0, 0 | suối, cầu đá, hồ, tàn tích |
| Mirror Tarn | -45, 125 | hồ trên cao, thác 6 m giữa các cột đá bazan |
| Elder Oak | 105, 90 | cây sồi cổ 23 m, bàn đá thắp nến |
| Coral Bay | 125, 10 | vịnh cát, vòm đá, san hô, xác thuyền, cọ |
| Drowned Mere | 100, -68 | hồ ngập, cầu gỗ, nhà sàn |
| Woodcutters' Camp | 38, -131 | ba nhà gỗ, giếng, bếp lửa |
| Dragonfall | -50, -123 | bộ xương rồng, cờ và khiên cũ |
| Standing Stones | -101, -89 | vòng đá khắc chữ sáng |
| Broken Watch | -122, 60 | tháp canh vỡ |
| Broken Nave | -128, 23 | hàng vòm của giáo đường đổ |
| Lantern-cap Hollow | -84, 98 | thung nấm phát sáng |
| Oakheart (làng của Chủ Tọa) | -8, -222 | làng 15 nhà, cối xay, chợ, 10 dân làng |
| Bến thuyền Oakheart | 69, -258 | cầu cảng, hai cầu gỗ, ba thuyền buồm, cần cẩu |
| Đường đá ra hải đăng | 74, -262 → 96, -282 | đê đá xây rộng 3,2 m, có đèn, sân tròn quanh hải đăng |
| Nghĩa trang Crowspire | 2, 187 | cổng sắt, bia mộ, huyệt mở, nhà mồ, quạ |
| Pháo đài Crowspire | 0, 292 | ba cầu đá, cầu gỗ vào cổng, sân tròn đấu trùm, nhà thờ gothic, hai dãy nhà, tháp thang và tường thành đi được |

**Trùm Kỵ Sĩ Quạ:** điểm đánh dấu là actor `Boss_CrowKnight` (TargetPoint, nhãn `Boss`, `CrowKnight`) ở (0, 300, 24,7), giữa sân tròn. Chưa có thân trùm.

**Bên trong nhà thờ** (nền z = 25,6, cửa ở y = 317, đi vào được): gian giữa với trần vòm có gân, hai hành lang bên, hai cánh có mộ các vua cũ, bàn thờ và ngai Kỵ Sĩ Quạ ở cuối. Hai dãy nhà bên cạnh cũng có nội thất: phòng ăn của hiệp sĩ và phòng chép sách, mỗi loại hai nhà.

**Lửa:** 36 đống lửa lớn (bếp trại, chậu lửa, lò sưởi, đèn biển, lò rèn) có ngọn lửa thể tích `M_LuaKhoi`, tàn lửa `M_TanLua`, than hồng `M_Than`, đèn bập bùng `M_BapBung_0..2`. Khói là bản chép của mẫu Niagara có sẵn trong Unreal 5.9 (`/Game/Rung/Khoi/NS_Khoi`); mẫu gốc nằm trong plugin chỉ dành cho trình dựng, đóng gói game là mất, nên đừng trỏ vào nó. Nến có bấc, vũng sáp chảy và ngọn lửa `M_NgonLua` lay động.

Đường vòng nối mọi vùng. Đường xuống làng đi từ (4, -110) qua đèo núi tới cổng bắc (-8, -161). Cổng đông nam nối đường lát đá ra bến thuyền.

## Pháo đài: đường lên cao (26/12)

Không còn tháp đứng một mình. Mọi tháp dính vào nhà thờ hoặc vào tường thành, và đều có cửa cùng bậc thang đi được. Toạ độ dưới đây là toạ độ map (x đông, y bắc).

- **Hai tháp thang** ở (±21,5; 321): vào từ thềm sau sân tròn, thang xoắn lên cầu vòm nối sang hành lang trong hai tháp chuông của nhà thờ, rồi lên tầng vòm trên đỉnh tháp thang.
- **Hai tháp nhỏ sau cung thánh** ở (±13,4; 361): dính vào thân nhà thờ, có cửa và thang riêng.
- **Vòng tường thành**: 27 tháp góc rỗng, đi xuyên qua được từ đoạn tường này sang đoạn kia; trong 10 tháp có thang lên đỉnh. Hai cầu thang đá dẫn từ sân lên mặt tường.
- Mã: `rung/qua.py`, các hàm `stair_tower`, `turret`, `drum`, `corner`, `wall_stair`.

## Tạo lại

Mã ở `tuyen/unreal/rung/`: `rong.py` nặn đất và vật, `chat.py` vật liệu, `qua.py` nặn pháo đài, `trong.py` nội thất, `vach.py` vách biển, `det.py` vẽ các ảnh chất liệu riêng (thảm quạ, nhung thêu, gỗ chạm, gáy sách), `hoa.py` nặn và chia chỗ hoa nhỏ (hoa chuông, hoa lanh xanh, cúc, anh túc, thạch nam, hồng dại, cỏ vàng, nấm cam), `la.py` ghép ảnh lá, `noi.py` tìm vật lơ lửng, `anh12.py` chụp mười hai chỗ hay lỗi, `dung_rong.py` dựng trong Unreal. Làng lấy đúng mã và dữ liệu của Chủ Tọa (`lang.py`, `do_vat.py`, `dung_lang.py`), chỉ dời chỗ, không sửa.

## Nếu thấy nhà hay cầu bị vỡ hình

Ván cầu xếp như ngói, nhà mất mái, lan can mất đoạn: lưới gốc vẫn đủ, chỉ là Unreal không đọc được dữ liệu Nanite. Kho Zen dùng chung trên SPBoss (cổng 8558) bị một dự án Unreal khác tắt rồi bật lại mỗi lần nó chạy; vật nào đang nạp dở lúc đó thì hỏng tới khi mở lại Unreal. Trong `ue.log` có dòng `Too many Nanite DDC retries`. Vì thế map này có kho riêng ở `E:\AI\Avalon-Zen\Kho`, cổng 8571, khai ở hai chỗ: `[Zen.AutoLaunch]` trong `Config/DefaultEngine.ini` và `AvalonZenCache` trong `Config/DefaultEditorSettings.ini`. Chép map sang chỗ khác thì mang theo cả hai tệp. Đừng xóa thư mục `Avalon-Zen`. Đừng dùng dòng `DataPath=`: nó làm Unreal xóa kho của dự án khác khi kho đó đang nghỉ (xem mục đầu `PHOI-HOP.md`).

## Đồ tải về, đều miễn phí

Tất cả từ Poly Haven và ambientCG, giấy phép CC0, được dùng trong game thương mại:

- Đất và cảnh: `fir_tree_01`, `lambis_shell`, `coast_sand_01`, `aerial_beach_01`, `sandstone_cracks`. Hai cái cuối đã tải nhưng chưa dùng.
- Nhà cửa: `thatch_roof_angled`, `reed_roof_04`, `worn_plaster_wall`, `clay_plaster`, `worn_mossy_plasterwall`, `weathered_planks`, `medieval_wood`, `oak_wood_planks`, `dark_wooden_planks`, `rough_linen`, `plastered_stone_wall`, `castle_wall_varriation` (cái cuối chưa dùng).
- Đồ trong nhà thờ: `oak_veneer_01`, `marble_01`, `velour_velvet`, `brown_leather`, `metal_plate`, `metal_plate_02`.

- Cây, lá và đất, thay toàn bộ ngày 26/12 (Poly Haven): `forest_ground_04`, `stony_dirt_path`, `leaves_forest_ground`, `dry_decay_leaves`, `forrest_ground_01`, `leafy_grass`, `ganges_river_pebbles`, `marble_cliff_03`, `rock_face_03`, `japanese_sycamore`, `pine_bark`, `jolcham_oak_bark_01`. Đã tải nhưng chưa dùng: `mud_forest`, `rocky_trail`, `marble_cliff_05`, `tree_bark_03`, `trident_maple_bark`.
- Hoa nhỏ chụp thật, thêm ngày 26/12 (Poly Haven): `periwinkle_plant`, `dandelion_01`, `flower_heliophila`, `flower_gazania`, `flower_ursinia`, `flower_empodium`; `flower_stinkkruid` đã nhập nhưng chưa trồng.
- Ảnh lá thật (ambientCG): `LeafSet007`, `008`, `011`, `012`, `015`, `021`, `024`, `027`, ghép thành hai tấm `T_LaRoi_C` (lá rụng) và `T_LaCay_C` (lá trên cây) bằng `la.py`.

Năm ảnh `avalon_carpet`, `avalon_velvet`, `avalon_carved`, `avalon_spines`, `avalon_window` (kính màu) do dự án tự vẽ bằng `det.py`, không lấy của ai.

## Đã thử và chưa thử

- **Lối đi trong pháo đài (26/12, tối):** đi thử bằng máy trên lưới vật (kiểm nền, khoảng trống trên đầu, vật cản): sân lên thềm, thang, cầu vòm, hành lang, tầng cao, hai tháp nhỏ, hai cầu thang lên tường, mặt tường thành phía trước, đông, bắc và tây, thang trong tháp góc. Cả 27 chặng trên bản cuối đều thông cho người cao 1,75 m; chỉ một điểm ở thang tháp góc số 1 sát trần đúng 1,75 m. Trong Unreal thả tia lại 8 chỗ ở hai tháp thang và 324 điểm mặt tường phía đông, bắc, tây: chỗ nào cũng có nền. Chưa có nhân vật đi thật.
- **Vách biển (26/12, tối):** bỏ hai khối vách đứng trơ giữa biển và ba mép vách bị kéo méo (`vach.py`, `rong.py`); công cụ dò là `rung/treo.py`. Nó còn báo vài rãnh nhỏ khuất sau lưng vách, đã xem hình thấy kín.
- **Cầu gỗ vào pháo đài:** đất ở bốn đầu cầu được hạ dưới mặt ván; trước đó có chỗ nhô lên 0,92 m.
- **Cây cháy ở làng:** 61 thân, gốc và khúc gỗ được nặn lại, vật liệu riêng `M_GoChay`; không cái nào hở đất.
- **Đã thử trong Unreal 5.9 (26/12, sau đợt sửa):** thả tia theo 24 con đường (2590 điểm, mỗi 60 cm): không chỗ nào hụt đất. Hai cầu gỗ và các cổng làng đi lọt. Mọi vật đều có lưới và vật liệu. Soi 6219 vật lớn và 243 nghìn cỏ lá: trừ cầu và cần cẩu, còn vài chỗ hở nhỏ, đa số dưới 30 cm; phép đo báo năm cây dừa và thông hở 50–75 cm, hai cây dừa đã chụp gần thì gốc chạm đất. Chụp 18 sườn đá quanh map (vài góc bị cây che một phần): không thấy chỗ rách.
- **Hoa nhỏ:** 52.985 cây, không va chạm, tắt vẽ từ 90 đến 160 m. Cửa sổ dựng vẫn giữ gần 30 khung hình mỗi giây (đang bị chặn ở 30).
- **Mái thủng của nhà trong làng** là thiết kế gốc của Chủ Tọa, không phải lỗi.
- **Còn vướng, đã biết:** đường nhánh vào Broken Nave đụng chân tường đổ; đường vào Elder Oak dừng ở bàn đá. Trong bản vẽ làng gốc, nhà `house_o`, `house_h` và quầy `stall_1` lấn tim đường; đi vòng được nên giữ nguyên.
- **Chưa thử:** chưa có nhân vật đi thật, chưa đo khung hình khi chơi, chưa đóng gói bản chạy. Cửa sổ dựng bị chặn ở 30 khung hình mỗi giây.
