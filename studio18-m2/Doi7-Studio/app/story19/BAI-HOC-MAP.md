# Bài học: map game RPG được dựng như thế nào

Ý của SP Boss (22/12/2026): một map phải có nhiều lớp, từng lớp một, như vẽ một bức tranh. Lớp 1 là nền; lớp 2 là thực vật và mặt phủ (cỏ, lá, tuyết).
Trạng thái: đây là bài học và đề xuất. Chưa map nào được dựng theo cách này.

## Học được gì, từ đâu

"Đọc mã" là đã mở tệp nguồn. "Tóm tắt" là chỉ đọc qua kết quả tìm kiếm, cần kiểm lại trước khi dựa hẳn vào.

| Nguồn | Điều học được | Mức chắc |
|---|---|---|
| Pokémon Emerald (pret/pokeemerald: global.fieldmap.h, metatile_behaviors.h, field_camera.c, tileset_anims.c) | Mỗi ô của map ghi 3 thứ: hình nào, chặn hay không, độ cao. Mỗi hình có sẵn một "tính chất" (cỏ cao, nước sâu, nước nông, băng, cầu qua ao...). Ba lớp nền; lớp trên cùng che nhân vật. Hoa, nước, mép cát-nước, thác, mép đất-nước là các nhóm động riêng, đổi hình lệch nhịp nhau. | Đọc mã |
| Zelda: A Link to the Past (snesrev/zelda3: tile_detect.c) | Bước tới đâu hỏi tính chất ô ở đó: tường, nước sâu, nước nông, cỏ rậm, hố, băng, dốc. | Đọc mã |
| Solarus (Ground.h) | Danh sách mặt đất đủ dùng: đi được, tường, tường thấp (tên bay qua được), tường chéo nửa ô, nước sâu, nước nông (đi chậm), cỏ (đi chậm), hố, băng (trượt), thang, gai, dung nham. | Đọc mã |
| Flare (MapRenderer.cpp, MapCollision.h, perdition_harbor.txt) | RPG hành động. Map lưu lớp nền, lớp vật thể, lớp va chạm riêng. Nhân vật được xếp và vẽ xen kẽ với lớp vật thể theo hàng. Có tùy chọn làm mờ tường khi nó che người chơi. Tách "chặn tất cả" với "chỉ chặn đi bộ" (nước: con bay qua được). | Đọc mã |
| CrossCode (công cụ map cộng đồng: cross-code-map.ts, wiki 3D Map Viewer) | Nhiều tầng cao thấp; danh sách lớp hình và danh sách vật thể để riêng; độ cao lấy từ lớp va chạm. | Đọc mã công cụ, không phải mã game |
| Godot, LDtk (tài liệu) | Vật có điểm mốc dọc để xếp trước sau. LDtk: vẽ một lưới ý nghĩa (đất, nước...), công cụ tự chọn hình mép theo luật. | Đọc tài liệu |
| Stardew Valley (wiki) | Lớp Back, Buildings, Paths, Front, AlwaysFront. Ô ở Buildings là tường trừ khi ghi đi được. Nước có đánh dấu riêng. | Tóm tắt |
| Bài về cỏ lay (godotshaders, diễn đàn Defold) | Giữ chân cố định, chỉ ngọn nghiêng theo gió; nghiêng thêm khi người đi qua. | Tóm tắt |
| Bài về nước (gamedev.net, Unity) | Bọt nằm sát bờ, tính theo khoảng cách tới bờ. Dòng chảy giữa nhanh, mép chậm. | Tóm tắt |
| Bài về dễ nhìn (Medium: My.Games) | Sàn sáng, tường tối: nhìn là biết chỗ nào đi được. | Tóm tắt |
| LayerDiffuse cho ComfyUI | Vẽ vật có nền trong suốt sẵn, cho SD 1.5 và SDXL. Chưa thử với bộ vẽ đang dùng. | Tóm tắt |

Chưa tìm được tài liệu nói rõ Hades và Sea of Stars dựng map ra sao.

## Luật rút ra

1. **Ý nghĩa trước, hình sau.** Vẽ lưới ý nghĩa trước (đất, nước, cầu, tường). Hình được chọn theo lưới đó. Không bao giờ đoán ý nghĩa ngược từ màu của tranh.
2. **Mỗi mảnh mang theo thông tin của nó:** đi được hay không, chân ở đâu và rộng bao nhiêu, có động hay không, có che nhân vật không.
3. **Chặn ở chân, không chặn cả hình.** Cây chặn ở gốc, nhà chặn ở móng.
4. **Xếp trước sau theo chân.** Chân thấp hơn trên màn hình thì vẽ sau.
5. **Vật cao tách hai phần:** thân đứng cùng nhân vật; tán, mái nằm trên và mờ đi khi che Cai.
6. **Nước là một lớp có mép:** mặt nước, mép bờ, bọt là ba hoạt ảnh lệch nhịp. Cầu nằm trên nước và ghi "đi được".
7. **Tách hai kiểu chặn:** tường chặn tất cả; nước và hàng rào thấp chỉ chặn đi bộ, đạn và con bay qua được.
8. **Mặt đất ảnh hưởng cách đi:** cỏ cao và nước nông đi chậm, băng trượt, dung nham gây bỏng.
9. **Nhìn là hiểu:** nền đi được dịu và ít tương phản; vật chặn đậm, có viền rõ.
10. **Một nét vẽ cho cả map.** Mọi mảnh cùng cỡ điểm ảnh, cùng hướng sáng, cùng bảng màu. Không trộn nguồn hình.

## Lỗi cũ của mình và luật chặn nó

| Lỗi | Vì sao | Luật |
|---|---|---|
| Vật cản đè lên tranh | Hai nguồn hình không biết nhau | 1, 10 |
| Đi xuyên gốc cây, cột đèn | Vật dính trong tranh, vùng chặn vạch tay | 2, 3 |
| Dân làng đứng lên giếng | Giếng không phải một vật | 2, 4 |
| Đi vào nước, cầu không đi được | Đoán nước theo màu | 1, 6 |
| Bài kiểm tra bắt buộc phải có 32 vật cản | Kiểm số lượng, không kiểm hình | Chụp đúng màn hình game rồi xem từng map |
