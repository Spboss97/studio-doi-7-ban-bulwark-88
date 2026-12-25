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
| Bến thuyền Oakheart | 69, -258 | cầu cảng, hai cầu gỗ, ba thuyền buồm, cần cẩu, hải đăng |

Đường vòng nối mọi vùng. Đường xuống làng đi từ (4, -110) qua đèo núi tới cổng bắc (-8, -161). Cổng đông nam nối đường lát đá ra bến thuyền.

## Tạo lại

Mã ở `tuyen/unreal/rung/`: `rong.py` nặn đất và vật, `chat.py` vật liệu, `dung_rong.py` dựng trong Unreal. Làng lấy đúng mã và dữ liệu của Chủ Tọa (`lang.py`, `do_vat.py`, `dung_lang.py`), chỉ dời chỗ, không sửa.

## Đồ tải về, đều miễn phí

Tất cả từ Poly Haven, giấy phép CC0, được dùng trong game thương mại. Đợt này thêm: `fir_tree_01`, `lambis_shell` (vỏ ốc), `coast_sand_01`, `aerial_beach_01`, `sandstone_cracks`. Trong đó `aerial_beach_01` và `sandstone_cracks` đã tải nhưng chưa dùng.

## Đã thử và chưa thử

- **Đã thử trong Unreal 5.9:** thả tia theo 24 con đường (2590 điểm, mỗi 60 cm): không chỗ nào hụt đất. Dốc nhất 21 độ. Hai cầu gỗ và các cổng làng đi lọt. Mọi vật đều có lưới và vật liệu. Không cây nào lơ lửng hay mọc dưới biển.
- **Còn vướng, đã biết:** đường nhánh vào Broken Nave đụng chân tường đổ; đường vào Elder Oak dừng ở bàn đá; vài đường trong làng đi sát sạp chợ và mái hiên nhà.
- **Chưa thử:** chưa có nhân vật đi thật, chưa đo khung hình khi chơi, chưa đóng gói bản chạy. Cửa sổ dựng bị chặn ở 30 khung hình mỗi giây.
