"""The plan of the hundred maps: ten kinds of map in every chapter, each in the chapter's own land. Writes THIET-KE-100-MAP.md, and (with a path) the list as json."""
import json, sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
KINDS = ["Làng", "Rừng", "Hồ", "Thung lũng", "Pháo đài", "Đồng bằng", "Đầm", "Phế tích", "Hang", "Kinh thành"]
# chapter: English, Vietnamese, the land, king, side boss | maps: English | Vietnamese | what one sees | what one does there
C = [
("Ash Village", "Làng Tro", "Làng quê sau trận cháy: tro, gỗ sém, khói, vài mảnh ruộng còn sống", "The Crow Knight · Kỵ Sĩ Quạ", "The Sleepless Scarecrow · Bù Nhìn Không Ngủ", """
Oakheart Village|Làng Tâm Sồi|Làng cổ nhà gỗ quanh cây sồi trăm tuổi, nửa làng đã cháy, cối xay gió còn quay|Điểm khởi đầu, giếng làng, cửa hàng, gặp trưởng làng Bram
Cinderleaf Orchard|Vườn Táo Lá Than|Vườn táo: bên trái còn quả đỏ, bên phải cây cháy còn đốm lửa trong thân|Săn sói, hái táo và thảo dược đầu tiên
Smokewater Pond|Hồ Nước Khói|Hồ làng phủ khói, thác nhỏ đổ qua bánh xe nước gãy, cầu ván cháy dở|Câu cá, ra đảo nhỏ có rương
Emberfall Hollow|Trũng Tàn Lửa|Khe đồi đá nứt còn âm ỉ, gió thổi tàn lửa bay ngược lên trời|Tránh các khe nóng, gặp quỷ đốm lửa
Raven Watch|Đồn Canh Quạ|Đồn gỗ của bọn cướp trên đồi trọc, quạ đậu kín cọc rào, cờ rách|Trùm phụ, phá trại cướp
Willowfield Plains|Đồng Liễu|Ruộng lúa vàng cạnh dải ruộng cháy đen, luống cày, bù nhìn, cối xay|Farmer làm ruộng thật, nhiệm vụ gặt và thu thập
Sootmire|Đầm Bồ Hóng|Ruộng thấp ngập nước tro, liễu rũ, cây chết, đèn ma đầu tiên|Đi theo mô đất khô, quái núp dưới nước nông
Hollow Chapel|Nhà Nguyện Rỗng|Nhà nguyện sập và nghĩa địa mới đắp, sân ngập nước mưa|Câu đố kéo chuông vỡ, mở hầm mộ
Coalvein Cellars|Hầm Than|Hầm rượu và hầm than của làng nối nhau, vỉa than còn đỏ|Khai than và sắt, hang phụ đầu tiên
Burnt Hall|Tòa Thị Chính Cháy|Phố chính và tòa thị chính cháy trơ khung, chuông nằm giữa sân|Trùm chương, nhặt mảnh ký ức thứ nhất"""),
("White Hart Wood", "Rừng Hươu Trắng", "Rừng thu cổ thụ: lá vàng, nấm, đá đứng, đom đóm", "The Gravewarden Hart · Hươu Gác Mộ", "The Hollow Oak That Counts Nine · Sồi Rỗng Đếm Chín", """
Huntsman's Rest|Xóm Thợ Săn|Nhà gỗ dưới tán sồi, da thú phơi trên giàn, cầu treo nối các chòi cây|Trại an toàn, thợ săn dạy bắn cung
Goldenwood Forest|Rừng Lá Vàng|Cổ thụ lá vàng, suối nhỏ, lá trút theo từng đợt gió|Săn quái và tìm thảo dược
Hart's Eye Lake|Hồ Mắt Hươu|Hồ tròn soi rừng thu, thác đổ từ rễ cây khổng lồ, cầu đá phủ rêu|Câu cá, bơi thuyền ra Đảo Sồi
Mushroom Vale|Thung Lũng Nấm|Sườn đồi nấm cao quá đầu người, bào tử phát sáng lúc chạng vạng|Hái nấm nấu ăn, cẩn thận nấm độc
Rootwall Keep|Thành Rễ Cây|Pháo đài cũ bị rễ sồi nuốt trọn, cổng là hai thân cây bện vào nhau|Trùm phụ đếm nhịp đến chín
Amber Meadows|Đồng Cỏ Hổ Phách|Đồng cỏ cao ánh vàng, tổ ong rơm, nông trại nuôi hươu|Lấy mật ong, nhiệm vụ tìm hươu lạc
Drowned Wood|Rừng Ngập|Rừng thưa chìm dần trong nước nâu, thân cây thành cầu|Nhện nước, đi trên thân cây đổ
Circle of the Old Oath|Vòng Đá Lời Thề|Đền đá đứng ngập nửa mình, chữ khắc sáng khi trời tối|Giải đố bằng bóng của các cột đá
Wolfmother's Den|Hang Sói Mẹ|Hang rễ và đá, tổ sói, nấm lân tinh soi đường|Hang chiến đấu, tìm trứng thú
White Hart Sanctum|Thánh Địa Hươu Trắng|Thành cổ của tộc rừng, cây trắng khổng lồ giữa sân, cánh hoa rơi|Trùm chương, mảnh ký ức thứ hai"""),
("Mistmarsh", "Đầm Sương", "Đầm lầy và nhà sàn: sương, liễu, đèn ma, nước đọng", "The Deep Lake Serpent · Mãng Xà Hồ Sâu", "The Tomb-Bearing Crab · Cua Cõng Mộ", """
Stilt Haven|Làng Nhà Sàn|Nhà sàn nối bằng cầu ván, thuyền mủng, chợ cá treo đèn|Trại an toàn, thuê thuyền, thầy thuốc đầm
Weeping Willows|Rừng Liễu Khóc|Rèm liễu dày như tường, sợi tơ nhện to bằng dây thừng|Tìm lối sau rèm lá, quái nhện
Stillwater Mere|Hồ Nước Lặng|Mặt hồ đen soi sao, cồn cát hiện ra lúc nước rút|Câu cá đêm, lối ra cồn chỉ mở theo giờ
Bogfall Gorge|Khe Thác Bùn|Khe đất sụt, thác bùn, cầu dây mục|Đi trên cầu lung lay, cóc phun độc
Reedwatch Fort|Đồn Lau Sậy|Đồn gỗ nổi trên bè, tháp canh nghiêng, xích giữ bè|Trùm phụ, quay tời để kéo bè nối đường
Rushlight Paddies|Ruộng Nước Đèn Bấc|Ruộng nước bậc thấp, trâu gỗ, đèn bấc trên bờ ruộng|Thu hoạch, bảo vệ ruộng khỏi cóc đêm
Mistveil Marsh|Đầm Màn Sương|Đầm sương mù dày, cây chết, đèn ma dẫn sai đường|Quái đầm lầy, đếm đèn để tìm đường đúng
Sinking Tombs|Mộ Chìm|Lăng mộ lún dần, bia nhô trên mặt nước, tượng rắn|Giải đố hạ mực nước, tìm cổ vật
Silkroot Grotto|Hang Tơ Rễ|Hang dưới rễ liễu, tơ nhện bắt sáng, kén treo|Cứu người trong kén, khai rêu quý
Serpent's Throne|Thành Rắn|Thành cổ chìm nửa trong hồ, sân tròn giữa nước|Trùm chương, mảnh ký ức thứ ba"""),
("Red Copper Mine", "Mỏ Đồng Đỏ", "Núi đá đỏ và mỏ: đường ray, bụi, tinh thể, lò nấu", "The Thunder Smith · Thợ Rèn Sấm", "The Lamp-Eating Mole · Chũi Nuốt Đèn", """
Pickaxe Town|Thị Trấn Cuốc Chim|Nhà xây bậc trên vách đỏ, cần cẩu, xe goòng chạy giữa phố|Trại an toàn, thợ rèn giỏi, mở nâng cấp vũ khí
Petrified Forest|Rừng Hóa Đá|Thân cây hóa đá đỏ, lá đồng leng keng trong gió|Săn quái giáp sắt, nhặt gỗ đá
Verdigris Lake|Hồ Gỉ Đồng|Hồ nước xanh đồng giữa vách đỏ, thác qua máng rửa quặng|Đãi quặng, bơi tới xác thuyền thợ mỏ
Redrock Pass|Đèo Đá Đỏ|Hẻm vực sâu, đường ray treo, gió cuốn bụi|Né xe goòng, dơi đỏ tấn công từ vách
Foundry Bastion|Lũy Lò Đúc|Pháo đài lò nung, cổng sắt, dòng đồng chảy trong máng|Trùm phụ thổi tắt đèn, giữ đèn sáng để thắng
Copperdust Plateau|Cao Nguyên Bụi Đồng|Đồng cỏ khô ánh đỏ, trại dê, cối gió nghiền quặng|Đuổi dê, nhiệm vụ vận chuyển
Tailings Bog|Bãi Lầy Quặng Thải|Bùn thải nhiều màu, ống nước vỡ, hơi độc|Khóa van đường ống, đi theo ván gỗ
Shaft Zero|Hầm Số Không|Khu mỏ cổ không ai nhắc tới, ngập nước, bàn thờ thợ mỏ|Giải đố đường ray, tìm cổ vật
Crystaldeep Caverns|Hang Pha Lê Sâu|Mỏ pha lê, đá phát sáng nhiều màu, thang máy gỗ|Khai khoáng và hang chiến đấu lớn
Heart of Copper|Lòng Núi Đồng|Thành phố rèn trong lòng núi, đe khổng lồ, nhật thực qua giếng trời|Trùm chương, mảnh ký ức thứ tư"""),
("Silent Abbey", "Tu Viện Câm", "Núi tu viện: đá trắng, nến, hành lang gãy, thông già", "The Red Abbot · Viện Trưởng Đỏ", "The Mute Bell-Ringer · Người Đánh Chuông Câm", """
Pilgrim's Hearth|Xóm Hành Hương|Quán trọ đá, dãy bếp chung, hàng tượng dẫn lên núi|Trại an toàn, người câm viết chữ thay lời
Whispering Yews|Rừng Thủy Tùng Thì Thầm|Thủy tùng cổ, dây kinh buộc trên cành, chuông gió không kêu|Săn quái áo choàng, hái thuốc quý
Candlemere|Hồ Nến|Hồ có nghìn ngọn nến nổi, cầu đá trắng, thác mảnh như lụa|Thắp nến đúng thứ tự để hiện lối ra đảo
Stair of Penance|Bậc Thang Sám Hối|Thung lũng bậc đá dựng, am nhỏ hai bên, mây dưới chân|Leo nhiều tầng, gió đẩy người
Tongueless Tower|Tháp Chuông Không Lưỡi|Tu viện pháo đài trên vách, tháp chuông câm, sét đánh quanh đỉnh|Trùm phụ: chuông đấu chuông
Herbwarden Fields|Đồng Thuốc|Ruộng thuốc chia ô, luống oải hương tím, nhà kính vỡ|Gieo và hái thuốc, học bào chế
Fen of Hours|Đầm Giờ Kinh|Vườn tu viện bị ngập, tượng thánh nghiêng trong nước|Dựng lại tượng để mở đường
Roofless Cloister|Hành Lang Mất Mái|Thư viện và hành lang đổ, kệ sách rêu, kinh khắc trên vách|Ghép câu kinh, tìm trang sách mất
Seven Candle Crypt|Hầm Mộ Bảy Nến|Hầm mộ nhiều tầng, bảy cây nến giữ bảy cửa|Hang chiến đấu, nến tắt thì quái dậy
Cathedral of Embers|Đại Thánh Đường Tàn Lửa|Chính điện mất mái, kính màu vỡ, nơi mười năm trước tu viện cháy|Trùm chương, mảnh ký ức thứ năm"""),
("Black Ferry", "Bến Đò Đen", "Bờ biển đêm: bến cảng, tàu đắm, hải đăng, bão", "The Ferryman · Lão Lái Đò", "The Figurehead Maiden · Nàng Mũi Tàu", """
Lanternwharf|Bến Đèn Lồng|Làng cảng nhà gỗ đen, đèn vàng trong mưa, quán trọ thủy thủ|Trại an toàn, tin đồn, buôn đồ lạ
Driftwood Grove|Rừng Gỗ Trôi|Cây chết trắng trên cát, lưới rách mắc trên cành|Săn quái, nhặt gỗ và dây
Black Lagoon|Phá Đen|Vũng biển kín, thác nước mặn, cầu đá dẫn ra hải đăng cũ|Câu cá lớn, thắp lại hải đăng
Stormcleft|Khe Bão|Khe vách biển, sóng đánh lên đường, tổ hải âu|Canh nhịp sóng để chạy qua
Smuggler's Hold|Pháo Đài Buôn Lậu|Pháo đài trên mỏm đá, đại bác gỉ, kho hàng giấu|Trùm phụ kéo người bằng tiếng hát
Saltgrass Flats|Đồng Cỏ Mặn|Đồng cỏ ven biển, ruộng muối trắng, nhà cọc|Thu muối, nhiệm vụ gom lưới
Ghostlight Fen|Đầm Đèn Ma|Bãi triều lầy, đèn ma nói dối, mỏ neo khổng lồ|Nước triều đổi lối đi
Sunken Ruins|Phế Tích Chìm|Đền cổ ngập biển, cột đổ, san hô, thuyền mắc trên mái|Giải đố và tìm cổ vật
Tidecavern|Hang Thủy Triều|Hang biển lân tinh, xác tàu trong hang, ngọc trai|Khai ngọc, nước dâng theo từng đợt
Last Harbour|Thành Cảng Cuối|Cảng ma của những người chưa sang bờ, bến đò dưới trăng máu|Trùm chương, mảnh ký ức thứ sáu"""),
("Fallen Castle", "Thành Đổ", "Thành trì sau chiến tranh: tường vỡ, cờ, hào nước, vũ khí gỉ", "The Stone Knight · Hiệp Sĩ Đá", "The Armour of a Hundred Masters · Giáp Trăm Chủ", """
Bannerfall|Xóm Cờ Rơi|Dân dựng nhà trong sân thành còn đứng, lều vá bằng cờ|Trại an toàn, lính già dạy đỡ đòn
Spearwood|Rừng Giáo|Rừng mọc xuyên bãi chiến trường, giáo gãy lẫn với cây non|Săn lính xương, nhặt sắt vụn
Moatwater Lake|Hồ Hào Nước|Hào vỡ tràn thành hồ, cầu đá nhiều nhịp, thác từ cống thành|Mở cửa cống, tìm rương dưới hào
Siege Vale|Thung Lũng Vây Thành|Máy bắn đá mục, hố đạn, chiến hào cỏ mọc|Dùng máy bắn đá phá tường
Broken Bulwark|Lũy Khiên Vỡ|Pháo đài ngoài, kho vũ khí đổ, cổng sập|Trùm phụ mất tay càng nhanh hơn
Plains of the Last Charge|Đồng Xung Trận|Đồng cỏ gió, cờ rách, trại ngựa, mộ kỵ binh|Bắt và cưỡi thử ngựa, nhiệm vụ trả gươm
Bloodfen|Đầm Máu Cũ|Chiến trường lún thành đầm nước đỏ gỉ, khiên làm cầu|Đường khiên nổi, hồn lính
Queen's Buried Garden|Vườn Hoàng Hậu Bị Vùi|Vườn thượng uyển chìm, tượng vỡ, hoa vẫn nở|Giải đố tượng xoay, tìm vương miện
Undercroft|Hầm Dưới Thành|Ngục, hầm rượu, đường hầm bí mật, đấu trường ngầm|Hang chiến đấu nhiều đợt quái
Shieldbreaker Court|Sân Khiên Gãy|Nội thành và sân đấu lớn, khán đài đổ, hoàng hôn|Trùm chương, mảnh ký ức thứ bảy"""),
("Camlann Icefield", "Đồng Băng Camlann", "Đồng băng cổ chiến trường: tuyết, băng xanh, cực quang", "The Frost Queen · Nữ Vương Sương", "Hiệp sĩ băng của Frostwatch (mới) · Ma Mút Cõng Trống chuyển sang map 04", """
Emberhold|Làng Giữ Lửa|Nhà gỗ mái tuyết quanh đống lửa không bao giờ tắt|Trại an toàn, áo ấm, nấu ăn chống lạnh
White Pine Forest|Rừng Thông Trắng|Thông trĩu tuyết, dấu chân lạ, im phăng phắc|Lần theo dấu chân, săn sói tuyết
Mirrorice Lake|Hồ Băng Gương|Hồ đông cứng soi cực quang, thác đóng băng|Câu qua lỗ băng, băng mỏng nứt dưới chân
Frostpeak Valley|Thung Lũng Đỉnh Sương|Thung lũng tuyết giữa núi cao, đèo băng hẹp|Quái vật tuyết, gặp Ma Mút Cõng Trống
Frostwatch Fortress|Pháo Đài Canh Sương|Pháo đài trên vách băng, cầu treo, cờ đóng băng|Trùm phụ: hiệp sĩ băng
Barley Under Snow|Đồng Lúa Dưới Tuyết|Ruộng lúa mạch chết đứng trong tuyết, nông trại bỏ, cối xay đóng băng|Tìm hạt giống sống, cứu nhà bị vùi
Slushmire|Đầm Tuyết Tan|Suối ấm làm băng tan thành đầm, hơi nước mù mịt|Đi qua chỗ ấm để giữ thân nhiệt
Camlann Barrows|Gò Mộ Camlann|Mồ tập thể trận Camlann, gươm cắm kín đồi|Đọc tên trên gươm, giải đố ngọn lửa
Bluefang Cavern|Hang Răng Băng Xanh|Hang băng trong, xác ma mút trong vách, pha lê lạnh|Khai băng quý, trượt băng
Throne of Camlann|Ngai Băng Camlann|Thành băng dưới cực quang, nơi thanh kiếm nhà vua gãy|Trùm chương, mảnh ký ức thứ tám"""),
("Sleeping Volcano", "Núi Lửa Ngủ", "Núi lửa: đá đen, dung nham, tro, xương rồng", "The Ash Dragon · Rồng Tro", "The Ember Centipede · Rết Than", """
Cinderhome|Làng Thợ Săn Rồng|Nhà đá đen, nóc lợp vảy rồng, bếp nấu bằng khe lửa|Trại an toàn, đồ chống nóng
Ashwood|Rừng Cây Tro|Cây cháy đứng, đốm lửa trong thân, một gốc nảy lá non|Săn quái lửa, tìm mầm xanh
Lake of Glass|Hồ Thủy Tinh|Hồ dung nham nguội mặt, thác lửa, cầu đá đen|Nhảy qua phiến đá nổi, đảo có rương
Obsidian Gorge|Hẻm Hắc Diện Thạch|Vách đá đen bóng như gương, gió nóng thổi theo nhịp|Quái núp trong bóng phản chiếu
Dragonwatch Citadel|Thành Canh Rồng|Pháo đài săn rồng, nỏ khổng lồ, xích neo rồng|Trùm phụ làm đất cháy, dùng nỏ lớn
Fertile Ash Terraces|Ruộng Bậc Tro Màu|Ruộng bậc trên tro núi lửa, ớt đỏ, bí lớn, suối nóng|Trồng cây quý, nhiệm vụ tưới ruộng
Sulphur Fen|Đầm Lưu Huỳnh|Vũng vàng xanh sôi, mạch phun, hơi cay|Canh giờ mạch phun để đi qua
Temple of First Fire|Đền Lửa Đầu Tiên|Đền cổ nửa chìm trong đá nguội, đường rãnh lửa|Dẫn dòng lửa mở cửa, tìm cổ vật
Dragonbone Deeps|Vực Xương Rồng|Hang xương rồng, lò ấp trứng, tinh thể đỏ|Khai khoáng, tìm trứng rồng
Caldera Crown|Thành Miệng Núi|Thành đổ quanh miệng núi lửa, tổ rồng ở giữa|Trùm chương. Cai nhớ lại mình là ai"""),
("Isle of Avalon", "Đảo Avalon", "Đảo phép thuật: đá trắng, táo bạc, trăng, sương sáng", "The Gatekeeper · Kẻ Gác Cổng (sau đó là The Nameless King ở Hắc Thành)", "Cai in the Mirror · Cai Trong Gương", """
Silverquay|Bến Bạc|Làng cảng đá trắng, thuyền buồm, đèn trăng|Trại an toàn cuối, chuẩn bị đồ
Silver Apple Grove|Rừng Táo Bạc|Táo bạc phát sáng, cánh hoa rơi, mọi cây nghiêng một phía|Hái táo phép, hiệp sĩ ma
Silvermoon Lake|Hồ Trăng Bạc|Hồ bạc, thác nước, cầu đá trắng|Câu cá và khám phá đảo
Vale of Standing Kings|Thung Lũng Vua Đứng|Thung lũng tượng vua khổng lồ, sương sáng dưới chân|Đi trên tay tượng, câu đố ánh trăng
Mirrorguard Keep|Pháo Đài Gương|Pháo đài tường gương trên vực, bóng đi ngược người|Trùm phụ: đánh chính mình
Starwheat Meadows|Đồng Lúa Sao|Lúa bạc sáng trong đêm, trang trại của những người đã khuất|Nhiệm vụ của các hồn, gặt lúa sao
Moonfen|Đầm Trăng|Đầm nước sáng, sen bạc, sương biết đổi lối|Đi theo tiếng chuông của Elen
Tombs of the Old Kings|Lăng Các Vua|Lăng mộ ngập nước trong, tượng quỳ, tên bị xóa|Tìm tên thật của nhà vua
Bellglass Caverns|Hang Chuông Pha Lê|Hang pha lê ngân như chuông, cầu ánh sáng|Đánh chuông đúng nốt, khai pha lê
Avalon Citadel|Kinh Thành Avalon|Kinh thành phép thuật, lâu đài lớn, học viện phép thuật|Trùm cuối chương, mở đường tới Hắc Thành"""),
]
MAIN = [(i, i + 1) for i in range(1, 10)]; SHORT = [(1, 6), (2, 7), (3, 8), (4, 9), (5, 10)]
out = []
for n, (en, vi, land, king, side, maps) in enumerate(C, 1):
    l = [m.split('|') for m in maps.strip().split('\n')]; assert len(l) == 10 and all(len(q) == 4 for q in l), en
    out.append(dict(n=n, en=en, vi=vi, land=land, king=king, side=side, maps=l))
names = [q[0] for c in out for q in c['maps']]; assert len(set(names)) == 100, [x for x in names if names.count(x) > 1]
md = ["# Bản thiết kế 100 map (CHỜ DUYỆT)", "", "Khuôn 10 kiểu map và sơ đồ đường đi là của chủ dự án. Tên và ý tưởng do Chủ Tọa đề xuất. **Chưa duyệt thì chưa dựng.**", "", "Đường chính trong mỗi chương: 01 → 02 → 03 → 04 → 05 ↓ 06 → 07 → 08 → 09 → 10 (hàng dưới đi ngược về trái).", "Đường tắt hai chiều: " + ", ".join("%02d ↔ %02d" % q for q in SHORT) + ".", ""]
for c in out:
    md += ["## Chương %d · %s (%s)" % (c['n'], c['en'], c['vi']), "", c['land'] + ".", "", "- Trùm chương (map 10): " + c['king'], "- Trùm phụ (map 05): " + c['side'], "", "| Map | Kiểu | Tên | Nghĩa | Bối cảnh | Điểm nổi bật |", "|---|---|---|---|---|---|"]
    md += ["| %02d | %s | %s | %s | %s | %s |" % (i, KINDS[i - 1], *q) for i, q in enumerate(c['maps'], 1)] + [""]
open('THIET-KE-100-MAP.md', 'w').write('\n'.join(md)); print("100 maps, names all different")
if len(sys.argv) > 1: json.dump(dict(kinds=KINDS, chapters=out), open(sys.argv[1], 'w'), ensure_ascii=False)
