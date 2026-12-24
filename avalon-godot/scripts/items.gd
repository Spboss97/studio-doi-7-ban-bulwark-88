class_name Items
extends RefCounted
## Everything one can find: name, rank, what it gives, its story. The bodies are in vat-pham/ (nan/arms.py, nan/gear.py).
## What a thing gives, in percent unless said: cong attack, thu less harm taken, mau life (points), nhanh swifter feet, chi chance of a double blow, chuong a wider bell, luot the dash comes back sooner, dan less harm from shots, hut of the harm done comes back as life.

const RANKS := ["Thường", "Hiếm", "Cực hiếm", "Huyền thoại", "Thần thoại"]      # green, blue, purple, gold, red; the red ones are the relics of the ten chapters
const COLS := [Color("6fd86a"), Color("4fa4ff"), Color("bd74ff"), Color("ffb52e"), Color("ff4d3d")]
const GIVES := {"cong": "Tấn công", "thu": "Giảm sát thương", "mau": "Máu tối đa", "nhanh": "Tốc độ chạy", "chi": "Chí mạng", "chuong": "Tầm chuông", "luot": "Hồi lướt", "dan": "Cản đạn", "hut": "Hút máu"}
const KINDS := {"thuong": "Thương", "kiem": "Kiếm", "nang": "Vũ khí nặng", "dao": "Song dao", "cung": "Cung", "gay": "Trượng"}
const NATURES := {"lua": "Lửa", "bang": "Băng", "set": "Sét", "doc": "Độc", "bong": "Bóng tối", "thanh": "Ánh sáng", "mau": "Máu", "gio": "Gió", "la": "Rừng", "da": "Đá", "hon": "Hồn", "nuoc": "Nước", "": "Thép"}
const PLACES := ["vk", "khien", "mu", "giap", "gang", "ung", "choang", "phu"]
const PLACE_NAMES := {"vk": "Vũ khí", "khien": "Khiên", "mu": "Mũ", "giap": "Giáp", "gang": "Găng", "ung": "Ủng", "choang": "Áo choàng", "phu": "Hộ phù"}

# id: [name, rank, what it gives, story, chapter of a relic]
const ALL := {
	"vk-kiem_muoi": ["Kiếm Hồi Thứ Mười", 4, {"cong": 30, "chi": 12, "nhanh": 8, "mau": 30}, "Thanh kiếm cha đẽo vỏ, đã chịu rời vỏ. Mười dấu trên lưỡi là mười hồi chuông; dấu cuối cùng sáng nhất.", AWAKE],
	"vk-giao_dan": ["Giáo dân binh", 0, {"cong": 3}, "Cả làng góp sắt mới đủ rèn hai mươi cây. Mười chín cây kia không ai mang về.", 0],
	"vk-giao_xuong": ["Giáo xương rồng", 3, {"cong": 12, "chi": 6}, "Một đốt sống rồng, chiếc xương sườn cuối cùng vẫn còn nóng.", 0],
	"vk-dinh_ba": ["Đinh ba đầm sương", 1, {"cong": 5, "mau": 6}, "Người đánh cá trả nó cho hồ, sáng sau hồ lại đặt nó trước cửa nhà ông.", 0],
	"vk-cau_liem": ["Câu liêm gặt đêm", 1, {"cong": 7}, "Lưỡi dài để gặt, chiếc móc phía sau để kéo người trên ngựa xuống.", 0],
	"vk-kich": ["Kích cận vệ", 2, {"cong": 8, "thu": 2}, "Hàng cận vệ cuối cùng đứng chắn cầu thang, kích chạm kích, không ai lùi.", 0],
	"vk-giao_gai": ["Giáo gai rừng", 2, {"cong": 9, "chi": 4}, "Không ai rèn cây giáo này. Khu rừng tự mọc ra nó.", 0],
	"vk-gac_ngoc": ["Mũi thương Gạc Ngọc", 4, {"cong": 15, "mau": 24}, "Người thợ săn hạ cung trước con hươu trắng. Sáng sau, bên bậc cửa nhà ông có một nhánh gạc buộc chỉ đỏ.", 1],
	"vk-lao_dua_do": ["Lao Đưa Đò", 4, {"cong": 15, "chuong": 14}, "Ông lão cắm cây lao xuống đáy hồ để giữ thuyền. Khi kéo lên, đầu lao mắc một tấm vé mang tên Elen.", 2],
	"vk-sao_bang": ["Thương Sao Băng", 4, {"cong": 16, "dan": 15}, "Một ngôi sao chết nhặt trên đỉnh đèo. Khi mũi thương chạm tuyết, Cai nghe khúc ru mà nữ vương đã quên.", 6],
	"vk-kiem_gi": ["Kiếm gỉ Camlann", 0, {"cong": 1}, "Bỏ lại giữa đồng Camlann: mẻ, gỉ, mất cả mũi. Vẫn hơn tay không.", 0],
	"vk-kiem_linh": ["Kiếm lính", 0, {"cong": 3}, "Thanh kiếm thẳng phát cho mọi người lính gác thành.", 0],
	"vk-kiem_cong": ["Kiếm cong lái buôn", 1, {"cong": 5, "nhanh": 2}, "Đốc đồng, tua đỏ. Người lái buôn thề nó từng thuộc về một hoàng tử, lần nào cũng một hoàng tử khác.", 0],
	"vk-lieu_manh": ["Kiếm liễu cung đình", 2, {"cong": 6, "chi": 8}, "Lưỡi mảnh như cành liễu, chuôi bọc giỏ bạc. Sinh ra để đấu tay đôi lúc bình minh.", 0],
	"vk-kiem_bang": ["Kiếm băng trăm đông", 3, {"cong": 13, "thu": 2}, "Băng mặt hồ mài thành lưỡi, một trăm mùa đông chưa tan.", 0],
	"vk-kiem_dot": ["Kiếm than hồng", 3, {"cong": 16}, "Sắt đen, bên trong vẫn còn nguyên lò rèn.", 0],
	"vk-kiem_mau": ["Huyết Nguyệt", 3, {"cong": 6, "hut": 4}, "Vầng trăng khuyết biết uống.", 0],
	"vk-giu_thanh": ["Kiếm Giữ Thành", 4, {"cong": 14, "thu": 5}, "Bác thợ nề giấu thanh kiếm trong bức tường mới trát. Mỗi khi quân địch đến gần, đá kêu lách cách như răng người sợ rét.", 3],
	"vk-nanh_song": ["Nanh Sóng Lục", 4, {"cong": 14, "nhanh": 4, "chi": 7}, "Con rắn hồ để lại một chiếc nanh. Lưỡi dao ấy cắt được mọi dây trói, trừ sợi chỉ cổ tay Elen.", 4],
	"vk-but_kiem": ["Bút Kiếm Đỏ", 4, {"cong": 15, "hut": 3}, "Trước lúc bị bắt, thầy chép sách dùng ngòi bút rạch một lối thoát lên da trống.", 5],
	"vk-long_qua": ["Kiếm Lông Quạ", 4, {"cong": 14, "chi": 9, "luot": 6}, "Khi thư báo tin đến nơi, tám mùa lúa đã trôi qua. Chỉ còn lưỡi kiếm đen nhánh giữ nguyên lời nhắn.", 8],
	"vk-vo_danh": ["Kiếm Của Vô Danh", 4, {"cong": 16, "thu": 2, "mau": 10}, "Trên chuôi kiếm là mười ô trống. Khi Cai cầm lên, ô cuối cùng hiện ra nét chữ của em gái.", 10],
	"vk-riu_tieu": ["Rìu tiều phu", 0, {"cong": 3}, "Cán rìu nhẵn bóng vì ba đời người cầm.", 0],
	"vk-bua_mo": ["Búa thợ mỏ", 0, {"cong": 3}, "Một đầu búa, một đầu cuốc. Mỏ Đồng Đỏ còn hàng trăm cây như thế nằm dưới đất.", 0],
	"vk-chuy_gai": ["Chùy hai mươi sáu gai", 1, {"cong": 7}, "Người thợ rèn đếm gai theo số người ông muốn trả thù. Rồi ông thôi, không đánh thêm.", 0],
	"vk-dai_kiem": ["Đại kiếm", 1, {"cong": 7}, "Dài gần bằng người cầm. Vung một nhát, cả hàng rào đổ.", 0],
	"vk-riu_doi": ["Rìu song nguyệt", 2, {"cong": 11}, "Hai vầng trăng thép tựa lưng vào nhau.", 0],
	"vk-dai_da": ["Đại kiếm đá dựng", 2, {"cong": 6, "thu": 3}, "Có người lắp chuôi vào một phiến đá đứng. Không ai hỏi vì sao.", 0],
	"vk-dai_lua": ["Đại kiếm lưỡi lửa", 3, {"cong": 16}, "Lưỡi uốn như ngọn lửa, và cũng cư xử như lửa.", 0],
	"vk-riu_trang": ["Rìu Trăng Khuyết", 3, {"cong": 13, "chi": 5}, "Đêm nào trăng tròn, lưỡi rìu mỏng đi một chút.", 0],
	"vk-chuy_chuong": ["Chùy Chuông Nứt", 3, {"cong": 11, "chuong": 10}, "Chuông nhà nguyện nứt lắp vào cán. Vẫn ngân, chỉ hơi lạc giọng.", 0],
	"vk-luoi_hai": ["Lưỡi hái gặt tên", 3, {"cong": 8, "hut": 3}, "Ngày trước gặt lúa. Bây giờ gặt tên người.", 0],
	"vk-bua_sam": ["Búa Gọi Sấm", 4, {"cong": 17, "chuong": 10}, "Làm từ mảnh chuông nứt. Nhát đầu gọi sét, nhát thứ hai lộ một cái tên giấu dưới đáy đe.", 7],
	"vk-riu_rong": ["Rìu Nanh Rồng", 4, {"cong": 18, "chi": 7}, "Con rồng gục bên lò suốt mùa đông, sưởi ấm những gia đình mà nhà vua bỏ lại. Đây là chiếc răng gãy của nó.", 9],
	"vk-dao_san": ["Song dao thợ săn", 0, {"cong": 1, "nhanh": 2}, "Một con để lột da, một con để cắt bánh.", 0],
	"vk-dao_suong": ["Song dao sương giá", 2, {"cong": 8, "nhanh": 3}, "Rút ra khỏi vỏ, hơi thở quanh đó hóa trắng.", 0],
	"vk-dao_doc": ["Song nanh nhện", 2, {"cong": 7, "chi": 6}, "Hai chiếc nanh của cùng một con nhện dệt đêm.", 0],
	"vk-dao_bong": ["Móng Quạ", 3, {"cong": 11, "chi": 8}, "Ba chiếc móc phủ trên đốt tay. Vết thương luôn đi thành ba.", 0],
	"vk-dao_vang": ["Song dao hộ vương", 3, {"cong": 10, "thu": 4}, "Cặp dao đỡ đòn của vua. Một con vẫn chưa từng rút ra.", 0],
	"vk-cung_san": ["Cung săn", 0, {"cong": 3}, "Gỗ thủy tùng, dây gai. Odo có ba cây giống hệt.", 0],
	"vk-cung_tro": ["Cung tro", 2, {"cong": 11}, "Gỗ đã cháy thành than mà đốm lửa bên trong chưa chịu tắt.", 0],
	"vk-cung_gac": ["Cung gạc hươu", 2, {"cong": 8, "mau": 10}, "Con hươu trắng cho cả hai nhánh gạc.", 0],
	"vk-cung_gio": ["Cung chim bão", 3, {"cong": 12, "nhanh": 4}, "Hai cánh chim bão buộc vào báng bạc. Đừng giương cung nơi có gió.", 0],
	"vk-cung_trang": ["Cung trăng bạc", 3, {"cong": 13, "chi": 5}, "Vầng trăng bạc bị kéo hai sừng ra xa nhau.", 0],
	"vk-gay_den": ["Gậy đèn bến cũ", 1, {"cong": 4, "chuong": 6}, "Chín đêm liền người đàn bà thắp ngọn đèn này đợi con bên bến.", 0],
	"vk-gay_gai": ["Gậy rễ sồi", 1, {"cong": 3, "mau": 12}, "Rễ cây sồi già. Mùa xuân vẫn ra lá mới.", 0],
	"vk-gay_chuong": ["Trượng ba chuông", 3, {"cong": 9, "chuong": 14}, "Ba quả chuông nhỏ của Tu Viện Lặng, chưa quả nào chịu câm.", 0],
	"vk-gay_bang": ["Trượng băng rễ bạc", 3, {"cong": 13, "thu": 2}, "Rễ bạc ôm một khối băng không bao giờ khô.", 0],
	"vk-gay_lua": ["Trượng trứng lửa", 3, {"cong": 16}, "Một ngọn lửa chưa nở nằm trong tổ sắt.", 0],
	"vk-gay_sao": ["Trượng mặt trời ngai cũ", 3, {"cong": 12, "chuong": 8}, "Mặt trời trên lưng ngai vua, có người gỡ xuống mang đi.", 0],

	"tb-khien_go": ["Khiên gỗ sồi", 0, {"thu": 3}, "Ván sồi viền sắt. Còn dấu răng sói ở mép dưới.", 0],
	"tb-khien_diem": ["Khiên hiệp sĩ", 1, {"thu": 5}, "Khiên dài màu lam, giữa mặt khiên là quả chuông của thành.", 0],
	"tb-khien_gach": ["Khiên lũy thành", 2, {"thu": 9, "nhanh": -2}, "Một mảnh tường thành vừa đủ cho một người vác.", 0],
	"tb-khien_oc": ["Khiên trai già", 2, {"thu": 5, "dan": 8}, "Vỏ con trai già nhất đáy hồ. Mưa rơi vào nghe như sóng.", 0],
	"tb-khien_rong": ["Khiên vảy rồng", 3, {"thu": 8, "mau": 10}, "Chỉ một chiếc vảy, của một con rồng rất lớn.", 0],
	"tb-khien_trang": ["Khiên trăng rằm", 3, {"thu": 6, "dan": 14}, "Tấm gương soi vầng trăng tròn. Mũi tên bay tới thường đổi ý.", 0],
	"tb-mu_da": ["Mũ da lữ khách", 0, {"mau": 10}, "Da thú, viền lông, hai tai che gió.", 0],
	"tb-mu_sat": ["Mũ sắt lính gác", 1, {"thu": 2, "mau": 7}, "Thanh sắt che mũi đã đỡ ít nhất một nhát rìu.", 0],
	"tb-mu_tru": ["Mũ trụ thánh giá", 2, {"thu": 4, "mau": 9}, "Mũ kín của hiệp sĩ, chữ thập vàng chạy dọc khe mắt.", 0],
	"tb-mu_gac": ["Mũ hươu trắng", 2, {"mau": 22, "nhanh": 2}, "Da, gạc và một chiếc lá sáng trên trán.", 0],
	"tb-mu_qua": ["Mũ đầu quạ", 3, {"chi": 11, "mau": 18}, "Thép đen hình đầu quạ. Trong tối, đôi mắt nó nhìn thay người đội.", 0],
	"tb-mu_rong": ["Mũ sọ rồng", 3, {"cong": 6, "mau": 20}, "Sọ một con rồng con, giữa hai mắt vẫn còn ấm.", 0],
	"tb-mu_bang": ["Miện băng", 3, {"thu": 4, "chuong": 11}, "Chiếc miện băng tự mọc trong một đêm.", 0],
	"tb-mu_vua": ["Mũ cận vệ Vua Mất", 3, {"thu": 4, "chi": 4, "mau": 11}, "Đôi cánh và vành miện thấp bằng vàng. Người đội nó đứng gần vua nhất.", 0],
	"tb-giap_da": ["Áo da thợ săn", 0, {"thu": 3}, "Da xanh đóng đinh, một vai lông sói.", 0],
	"tb-giap_xich": ["Giáp xích lính thành", 1, {"thu": 4, "mau": 5}, "Áo choàng lam thêu mười hồi chuông, bên dưới là chín nghìn mắt xích.", 0],
	"tb-giap_tam": ["Giáp tấm", 2, {"thu": 9, "nhanh": -3}, "Thép từ cổ tới gối.", 0],
	"tb-giap_la": ["Giáp vỏ sồi", 2, {"thu": 4, "mau": 16}, "Vỏ cây sồi đầu tiên ôm lấy một người bị thương, rồi không buông nữa.", 0],
	"tb-giap_vay": ["Giáp vảy rồng", 3, {"thu": 8, "cong": 3}, "Vảy bên sườn rồng khâu trên da đen, hơi nóng chưa rời đi.", 0],
	"tb-giap_bang": ["Giáp sao băng", 3, {"thu": 8, "dan": 5}, "Tấm bạc phủ sương của một ngôi sao rơi.", 0],
	"tb-giap_vua": ["Giáp mặt trời", 3, {"thu": 7, "mau": 13}, "Mặt trời của ngai cũ, vàng trên thép trắng.", 0],
	"tb-gang_da": ["Găng da", 0, {"cong": 3}, "Vá ba lần ở ngón cái.", 0],
	"tb-gang_sat": ["Găng sắt", 1, {"thu": 3, "cong": 1}, "Gõ vào mặt bàn, cả quán im lặng.", 0],
	"tb-gang_lo": ["Găng thợ lò sấm", 2, {"cong": 8}, "Sét sống trong lớp đồng.", 0],
	"tb-gang_vuot": ["Găng vuốt rồng", 3, {"cong": 7, "chi": 9}, "Mỗi đầu ngón là một chiếc vuốt.", 0],
	"tb-gang_bang": ["Găng băng", 3, {"cong": 5, "thu": 5}, "Nắm tay ai, người ấy nhớ mùa đông.", 0],
	"tb-ung_da": ["Ủng da", 0, {"nhanh": 3}, "Đã qua hai con sông và một đám cháy.", 0],
	"tb-ung_sat": ["Ủng sắt", 1, {"thu": 4}, "Nặng, nhưng đứng rất vững.", 0],
	"tb-ung_gio": ["Ủng cánh gió", 3, {"nhanh": 7, "luot": 12}, "Mỗi gót một chiếc cánh nhỏ.", 0],
	"tb-ung_vay": ["Ủng vảy rồng", 2, {"nhanh": 3, "thu": 4}, "Đi trên than không thấy nóng.", 0],
	"tb-ung_bong": ["Ủng lặng", 2, {"nhanh": 6, "chi": 4}, "Đôi ủng quên mất cách phát ra tiếng động.", 0],
	"tb-choang_san": ["Áo choàng thợ rừng", 1, {"mau": 12, "nhanh": 2}, "Xanh màu rừng, viền lá.", 0],
	"tb-choang_qua": ["Áo choàng ngàn lông quạ", 3, {"luot": 20, "chi": 7}, "Mỗi chiếc lông của một con quạ khác nhau, không con nào thấy thiếu.", 0],
	"tb-choang_vua": ["Áo choàng hoàng gia", 3, {"mau": 25, "chuong": 9}, "Nhung đỏ, viền lông chồn trắng.", 0],
	"tb-choang_sao": ["Áo choàng trời sao", 3, {"chuong": 19, "dan": 6}, "Một mảnh trời đêm. Hai ngôi sao trong đó đã tắt.", 0],
	"tb-choang_lua": ["Áo choàng qua lửa", 2, {"cong": 5, "mau": 13}, "Nó đi xuyên đám cháy và mang theo một ít lửa.", 0],
	"tb-phu_go": ["Búp bê gỗ", 0, {"mau": 10}, "Một đứa trẻ trong làng đẽo tặng.", 0],
	"tb-phu_nanh": ["Vòng nanh sói", 1, {"cong": 6}, "Răng của con sói không chịu về nhà.", 0],
	"tb-phu_nhat": ["Mặt trời nhỏ", 2, {"mau": 18, "cong": 3}, "Đúc từ đồng tiền cuối cùng của một ngôi chợ.", 0],
	"tb-phu_trang": ["Trăng bạc", 2, {"chuong": 12, "dan": 6}, "Đêm rằm nó sáng hơn một chút.", 0],
	"tb-phu_la": ["Lá Rừng Thánh", 4, {"thu": 4, "mau": 34}, "Elen ép chiếc lá này giữa hai trang kinh trước khi trốn đi. Gân lá vẽ lại đường mòn ra khỏi nghĩa địa.", 1],
	"tb-phu_den": ["Đèn Gọi Bóng", 4, {"thu": 4, "chuong": 20}, "Đêm thứ mười, ngọn lửa tự tắt, trên kính đọng lại hai chữ từ biệt của đứa con.", 2],
	"tb-phu_gach": ["Khiên Thợ Nề", 4, {"thu": 8, "mau": 13}, "Người lính già che cho toán trẻ qua cổng. Mặt khiên còn in từng viên gạch đã đổ lên lưng ông.", 3],
	"tb-phu_oc": ["Vỏ Ốc Thì Thầm", 4, {"thu": 4, "mau": 20, "luot": 10}, "Chiếc vỏ giữ lại một hơi thở để trả cho người sắp chìm.", 4],
	"tb-phu_an": ["Ấn Son Tu Viện", 4, {"thu": 4, "cong": 6, "chi": 7}, "Ấn này từng đóng lên lệnh xử tội cả làng. Khi bức lệnh cháy, sáp đỏ chảy thành tên người ra lệnh.", 5],
	"tb-phu_hong": ["Hoa Hồng Trong Băng", 4, {"thu": 6, "dan": 18}, "Nữ vương đóng băng khu vườn để giữ bông hồng trên mộ mẹ. Cánh thứ sáu vừa hé mở.", 6],
	"tb-phu_gang": ["Găng Tay Lò Sấm", 4, {"thu": 4, "cong": 10}, "Chiếc găng vẫn gõ ba lần lên đe mỗi khi có người gọi tên học trò cũ.", 7],
	"tb-phu_tram": ["Trâm Đầu Quạ", 4, {"thu": 4, "chi": 9, "luot": 12}, "Chỉ khi bẻ chiếc trâm, người ta mới biết ai đã đổi lệnh rút quân.", 8],
	"tb-phu_trung": ["Trứng Phượng Hoàng", 4, {"thu": 4, "cong": 5, "mau": 17}, "Khi tro nguội, một quả trứng đỏ rực lăn tới chân Cai. Bên trong có tiếng lật trang.", 9],
	"tb-phu_vuong": ["Vương Miện Vỡ", 4, {"thu": 5, "cong": 5, "mau": 12}, "Hai nửa ghép lại vừa khít. Riêng chỗ khắc tên đứa trẻ vẫn còn hở.", 10],
}
# what is counted, not worn: [name, rank, what it is for]
const AWAKE := 99      # the chapter of his own sword: it is nowhere to be found, it wakes at his hip (Hero.awaken)
const GOODS := {
	"vp-kiem_ngu": ["Kiếm Hồi Thứ Mười, còn ngủ", 4, "Kẹt cứng trong vỏ gỗ tần bì, không ai rút ra được. Cai vẫn đeo nó bên hông."],
	"vp-manh_chuong": ["Mảnh chuông", 2, "Dùng để rèn vũ khí và trang bị."], "vp-quang_sao": ["Quặng sao", 2, "Đá Camlann nóng như than, dùng để rèn."], "vp-tui_vang": ["Túi vàng", 1, "Vàng của những người không trở lại."], "vp-dong_vang": ["Đồng vàng", 0, "Thợ rèn và lái buôn nhận nó."],
	"vp-thuoc_mau": ["Bình máu", 0, "Hồi 42 máu."], "vp-thuoc_lon": ["Bình máu lớn", 1, "Hồi 80 máu."], "vp-thuoc_xanh": ["Bình sương", 1, "Đầy năng lượng, hồi chuông và lướt ngay lập tức."], "vp-thuoc_giai": ["Thuốc giải", 1, "Hết chậm, hồi 20 máu."], "vp-thao_duoc": ["Thảo dược", 0, "Lái buôn bào chế thành thuốc máu."], "vp-nam_dem": ["Nấm đêm", 0, "Bào chế thuốc năng lượng và thuốc mắt quạ."], "vp-da_kinh": ["Đá kinh nghiệm", 1, "Ký ức của người đi trước."], "vp-chia_khoa": ["Chìa khóa", 1, "Mở được rương sắt và rương vàng."], "vp-cuon_giay": ["Thư cũ", 1, "Một mẩu chuyện của người đã qua đây."],
	# for the smith
	"vp-qu_01": ["Sắt cháy", 1, "Đinh và bản lề nhặt trong tro. Dùng rèn mọi cấp."], "vp-qu_02": ["Gạc hoá đá", 1, "Gạc hươu nằm lâu đến mức thành đá. Dùng rèn mọi cấp, thêm 0,5% thành công."], "vp-qu_03": ["Quặng bùn đầm", 1, "Sắt mọc dưới đáy đầm, nặng và đen. Dùng rèn mọi cấp, thêm 1% thành công."], "vp-qu_04": ["Đồng đỏ", 2, "Quặng non của mỏ Đồng Đỏ. Dùng rèn mọi cấp, thêm 1,5% thành công."], "vp-qu_05": ["Bạc tu viện", 2, "Chảy ra từ những chân nến bị bỏ quên. Dùng rèn mọi cấp, thêm 2% thành công."], "vp-qu_06": ["Đá đáy sông", 2, "Nước mài một trăm năm, dao mài không mòn. Dùng rèn mọi cấp, thêm 3% thành công."], "vp-qu_07": ["Thép thành cũ", 2, "Then cửa thành, bẻ mãi mới gãy. Dùng rèn mọi cấp, thêm 4% thành công."], "vp-qu_08": ["Thép băng Camlann", 3, "Lạnh đến mức lửa rèn phải đợi. Dùng rèn mọi cấp, thêm 5% thành công."], "vp-qu_09": ["Vảy rồng non", 3, "Còn ấm. Rồng thay vảy bên khe lửa. Dùng rèn mọi cấp, thêm 6% thành công."], "vp-qu_10": ["Lõi sao", 4, "Thứ còn lại khi một ngôi sao rơi xuống đảo. Dùng rèn mọi cấp, thêm 8% thành công."],
	"vp-dau_toi": ["Dầu tôi thép", 1, "Đặt lên đe: thêm 2% thành công cho một lần đập."], "vp-da_may": ["Đá may mắn", 2, "Đặt lên đe: thêm 5% thành công cho một lần đập."], "vp-an_tho": ["Ấn thợ cả", 3, "Đặt lên đe: thêm 10% thành công cho một lần đập."],
	# for the healer
	"vp-hoa_suong": ["Hoa sương", 0, "Nở lúc trời chưa sáng. Dùng bào chế."], "vp-mat_ong": ["Mật ong rừng", 0, "Đắng hơn mật nhà. Dùng bào chế."], "vp-re_son": ["Rễ son", 0, "Bẻ ra thấy nhựa đỏ. Dùng bào chế."], "vp-tro_lua": ["Tro còn lửa", 1, "Một nhúm tro chưa chịu nguội. Dùng bào chế."], "vp-vo_soi": ["Vỏ sồi già", 0, "Dày và chát. Dùng bào chế."], "vp-long_gio": ["Lông vũ gió", 1, "Thả tay ra là nó tự bay. Dùng bào chế."], "vp-noc_nhen": ["Nọc nhện", 1, "Một giọt giết người, nửa giọt cứu người. Dùng bào chế."], "vp-mat_qua": ["Mắt quạ khô", 1, "Vẫn còn nhìn. Dùng bào chế."],
	"vp-thit": ["Thịt rừng", 0, "Nướng trên lửa trại."], "vp-ca": ["Cá sông", 0, "Nướng trên lửa trại."], "vp-cu_rung": ["Củ rừng", 0, "Nấu canh, nấu hầm trên lửa trại."],
	"vp-ruou_manh": ["Rượu hăng máu", 1, "Đánh mạnh hơn 15% trong 90 giây."], "vp-cao_soi": ["Cao da sồi", 1, "Giảm 20% sát thương nhận vào trong 90 giây."], "vp-thuoc_gio": ["Thuốc chân gió", 1, "Chạy nhanh hơn 20%, năng lượng hồi nhanh trong 90 giây."], "vp-thuoc_hoi": ["Thuốc hồi sinh lực", 1, "Hồi 2 máu mỗi giây trong 40 giây."], "vp-thuoc_qua": ["Thuốc mắt quạ", 2, "Thêm 15% chí mạng trong 90 giây."],
	# the rare plant of each land, and what is brewed from it there
	"vp-co_01": ["Cỏ hồi tro", 1, "Mọc trên nền nhà cháy. Cây quý của hồi 1."], "vp-co_02": ["Lan sừng hươu", 1, "Chỉ nở nơi hươu trắng đã nằm. Cây quý của hồi 2."], "vp-co_03": ["Sen sương đêm", 1, "Khép lại khi có người gọi tên. Cây quý của hồi 3."], "vp-co_04": ["Rêu đồng", 2, "Xanh như đồng cũ, bám nơi mạch quặng. Cây quý của hồi 4."], "vp-co_05": ["Cúc nến", 2, "Cánh sáng như ngọn nến, không ai thấy nó tàn. Cây quý của hồi 5."], "vp-co_06": ["Rong đáy sông", 2, "Nước rút mới lộ ra. Cây quý của hồi 6."], "vp-co_07": ["Hồng gai thành đổ", 2, "Bám trên tường vỡ, gai dài hơn hoa. Cây quý của hồi 7."], "vp-co_08": ["Huyết băng thảo", 3, "Đỏ dưới lớp băng trong. Cây quý của hồi 8."], "vp-co_09": ["Hoa lõi lửa", 3, "Nở bên khe dung nham. Cây quý của hồi 9."], "vp-co_10": ["Táo bạc Avalon", 3, "Cây chỉ ra quả cho người đi lạc. Cây quý của hồi 10."],
	"vp-tl_01": ["Cao hồi tro", 1, "Hồi 60 máu, rồi 2 máu mỗi giây trong 40 giây."], "vp-tl_02": ["Nước lan hươu", 1, "Chạy nhanh 2 phút và hồi máu dần 25 giây."], "vp-tl_03": ["Rượu sen sương", 2, "Đầy năng lượng, thêm 15% chí mạng trong 2 phút."], "vp-tl_04": ["Cao rêu đồng", 2, "Hết hiệu ứng xấu, giảm 20% sát thương nhận vào trong 150 giây."], "vp-tl_05": ["Nước cúc nến", 2, "Hết hiệu ứng xấu, hồi máu dần 1 phút, giảm sát thương nhận vào 1 phút."], "vp-tl_06": ["Thuốc rong đen", 2, "Chạy nhanh và giảm sát thương nhận vào trong 150 giây."], "vp-tl_07": ["Rượu hồng gai", 3, "Đánh mạnh hơn 150 giây, hồi máu dần 40 giây."], "vp-tl_08": ["Huyết băng tửu", 3, "Đánh mạnh hơn và thêm 15% chí mạng trong 150 giây."], "vp-tl_09": ["Rượu lõi lửa", 3, "Đánh mạnh hơn và chạy nhanh trong 3 phút."], "vp-tl_10": ["Nước táo bạc", 4, "Hồi đầy máu và năng lượng. Đánh mạnh, chạy nhanh, chí mạng, giảm sát thương trong 3 phút."],
	# what the creatures that go with him wear (scripts/tack.gd)
	"yp-co_da": ["Vòng cổ da đinh đồng", 0, "Đồ của quái đồng minh. Da bò, mười bốn chiếc đinh. Đeo nó vào là có nhà để về."], "yp-co_gai": ["Vòng cổ gai sắt", 1, "Đồ của quái đồng minh. Chó chăn cừu ngày trước đeo nó để sói không cắn được cổ."], "yp-co_chuong": ["Vòng cổ chuông nhỏ", 2, "Đồ của quái đồng minh. Chín quả chuông nhỏ. Nghe tiếng là biết nó còn ở bên."], "yp-co_rong": ["Vòng cổ nanh rồng", 3, "Đồ của quái đồng minh. Mười chiếc răng sữa của một con rồng con, nạm vàng."], "yp-lung_vai": ["Áo lưng vải chần", 0, "Đồ của quái đồng minh. Người mẹ ở Làng Tro khâu cho con ngựa đã mất."], "yp-lung_da": ["Giáp lưng da", 1, "Đồ của quái đồng minh. Ba tấm da chồng lên nhau, đinh đồng giữ mép."], "yp-lung_vay": ["Giáp lưng vảy sắt", 2, "Đồ của quái đồng minh. Từng vảy sắt khâu tay lên da. Chạy nghe như mưa."], "yp-lung_vua": ["Giáp lưng ngựa vua", 3, "Đồ của quái đồng minh. Bộ giáp của con ngựa đi sau cùng trong đoàn Vua Mất."], "yp-bua_go": ["Thẻ gỗ khắc tên", 0, "Đồ của quái đồng minh. Một cái tên khắc bằng mũi dao. Nó chưa biết đọc, nhưng nó biết đó là tên mình."], "yp-bua_lua": ["Đèn hạt lửa", 1, "Đồ của quái đồng minh. Một đốm lửa nhỏ trong lồng sắt, ấm như lúc còn trong trứng."], "yp-bua_trang": ["Bùa trăng non", 2, "Đồ của quái đồng minh. Vầng trăng bạc ôm một giọt sáng."], "yp-bua_sao": ["Bùa sao rơi", 3, "Đồ của quái đồng minh. Nhặt được ở Camlann, vẫn còn sáng."],
	# what the ones of the chapters miss
	"vp-nv_01": ["Chìa khoá ám khói", 1, "Của một căn nhà ở làng Tro. Wenna đang tìm."], "vp-nv_02": ["Bánh tổ ong vỡ", 1, "Perrin đang tìm."], "vp-nv_03": ["Phao lờ khắc tên", 1, "Ông lão Hobb đang tìm."], "vp-nv_04": ["Thẻ đồng thợ mỏ", 1, "Ebba đang tìm."], "vp-nv_05": ["Mẩu nến nguyện", 1, "Sơ Odile đang tìm."], "vp-nv_06": ["Khoen neo", 1, "Thuyền trưởng Corm đang tìm."], "vp-nv_07": ["Mặt nạ gánh hát", 1, "Anh hề Fitch đang tìm."], "vp-nv_08": ["Thẻ tên lính", 1, "Sigrun đang tìm."], "vp-nv_09": ["Thuỷ tinh núi lửa", 1, "Renard đang tìm."], "vp-nv_10": ["Dây đàn bạc", 1, "Morwen đang tìm."]}
## Until a thing has a body of its own (vat-pham/ID.res) it borrows one.
const LIKE := {"vp-dau_toi": "vp-thuoc_giai", "vp-an_tho": "vp-manh_chuong", "vp-qu_01": "vp-quang_sao", "vp-qu_02": "vp-quang_sao", "vp-qu_03": "vp-quang_sao", "vp-qu_04": "vp-quang_sao", "vp-qu_05": "vp-quang_sao", "vp-qu_06": "vp-quang_sao", "vp-qu_07": "vp-quang_sao", "vp-qu_08": "vp-quang_sao", "vp-qu_09": "vp-quang_sao", "vp-qu_10": "vp-da_kinh", "vp-co_01": "vp-nam_dem", "vp-tl_01": "vp-thuoc_xanh", "vp-co_02": "vp-thao_duoc", "vp-tl_02": "vp-thuoc_giai", "vp-co_03": "vp-nam_dem", "vp-tl_03": "vp-thuoc_lon", "vp-co_04": "vp-thao_duoc", "vp-tl_04": "vp-thuoc_xanh", "vp-co_05": "vp-nam_dem", "vp-tl_05": "vp-thuoc_giai", "vp-co_06": "vp-thao_duoc", "vp-tl_06": "vp-thuoc_lon", "vp-co_07": "vp-nam_dem", "vp-tl_07": "vp-thuoc_xanh", "vp-co_08": "vp-thao_duoc", "vp-tl_08": "vp-thuoc_giai", "vp-co_09": "vp-nam_dem", "vp-tl_09": "vp-thuoc_lon", "vp-co_10": "vp-thao_duoc", "vp-tl_10": "vp-thuoc_xanh", "vp-thit": "vp-tui_vang", "vp-ca": "vp-manh_chuong", "vp-cu_rung": "vp-quang_sao", "vp-mon_thit": "vp-tui_vang", "vp-mon_ca": "vp-manh_chuong", "vp-mon_canh": "vp-nam_dem", "vp-mon_banh": "vp-dong_vang", "vp-mon_ham": "vp-thuoc_lon", "vp-da_may": "vp-da_kinh", "vp-hoa_suong": "vp-thao_duoc", "vp-mat_ong": "vp-thuoc_giai", "vp-re_son": "vp-thao_duoc", "vp-tro_lua": "vp-quang_sao", "vp-vo_soi": "vp-thao_duoc", "vp-long_gio": "vp-thao_duoc", "vp-noc_nhen": "vp-thuoc_giai", "vp-mat_qua": "vp-nam_dem", "vp-ruou_manh": "vp-thuoc_lon", "vp-cao_soi": "vp-thuoc_giai", "vp-thuoc_gio": "vp-thuoc_xanh", "vp-thuoc_hoi": "vp-thuoc_mau", "vp-thuoc_qua": "vp-thuoc_xanh",
	"vp-nv_01": "vp-chia_khoa", "vp-nv_02": "vp-tui_vang", "vp-nv_03": "vp-cuon_giay", "vp-nv_04": "vp-dong_vang", "vp-nv_05": "vp-cuon_giay", "vp-nv_06": "vp-chia_khoa", "vp-nv_07": "vp-manh_chuong", "vp-nv_08": "vp-dong_vang", "vp-nv_09": "vp-quang_sao", "vp-nv_10": "vp-chia_khoa"}
static func shape(id: String) -> String: return LIKE[id] if LIKE.has(id) and not ResourceLoader.exists("res://vat-pham/%s.res" % id) else id
static func glow(forge: int) -> int: return 0 if forge < 1 else 1 if forge < 4 else 2 if forge < 7 else 3      # how bright it burns, 0 to 3
const LETTERS := ["\"Con ơi, nếu đèn bến tắt thì đừng qua cầu. Mẹ đứng bên này.\"", "\"Chuông thứ ba im rồi. Bác thợ nề vẫn trát tường, như thể tường nghe được.\"", "\"Tôi để cây kiếm lại dưới gốc liễu. Ai nhặt được, xin đừng trả nó cho tôi.\"", "\"Mười hồi chuông, mười cái tên. Tôi chỉ nhớ được chín.\"", "\"Đừng ăn nấm phát sáng. Tái bút: ngon lắm.\""]
const RES := [["phu_la", "gac_ngoc"], ["phu_den", "lao_dua_do"], ["phu_gach", "giu_thanh"], ["phu_oc", "nanh_song"], ["phu_an", "but_kiem"], ["phu_hong", "sao_bang"], ["phu_gang", "bua_sam"], ["phu_tram", "long_qua"], ["phu_trung", "riu_rong"], ["phu_vuong", "vo_danh"]]

# how much one percent (one point of life) of each is worth beside one percent of attack, and how much a thing of each rank may be worth in all: nothing is better than its rank (trial.gd: gear)
const WEIGHT := {"cong": 1.0, "thu": 1.5, "mau": 0.3, "nhanh": 1.0, "chi": 0.6, "chuong": 0.5, "luot": 0.4, "dan": 0.4, "hut": 2.5}
const BUDGET := {"vk": [3.0, 7.0, 11.0, 16.0, 22.0], "khien": [4.5, 7.5, 11.0, 14.5, 18.0], "giap": [4.5, 7.5, 11.0, 14.5, 18.0], "": [3.0, 5.5, 8.5, 12.0, 16.0]}
const PACE := {"thuong": 1.7, "kiem": 2.3, "nang": 1.4, "dao": 3.6, "cung": 1.4, "gay": 1.5, "tay": 2.4}      # blows a second, from the lengths of the moves
static func worth(id: String, forge := 0, extra := []) -> float:
	var n := 0.0; var g := gives(id, forge, extra)
	for k in g: n += WEIGHT[k] * g[k]
	return n

static func name_of(id: String) -> String: return Names.of(Tack.ALL[id][0] if Tack.ALL.has(id) else ALL[id][0] if ALL.has(id) else Craft.MEALS[id][0] if Craft.MEALS.has(id) else GOODS[id][0])
static func rank(id: String) -> int: return Tack.ALL[id][1] if Tack.ALL.has(id) else ALL[id][1] if ALL.has(id) else Craft.MEALS[id][1] if Craft.MEALS.has(id) else GOODS[id][1] if GOODS.has(id) else 0
static func col(id: String) -> Color: return COLS[rank(id)]
static func place(id: String) -> String: return "vk" if id.begins_with("vk-") else id.trim_prefix("tb-").get_slice("_", 0)
static func chapter(id: String) -> int: return ALL[id][4] if ALL.has(id) and ALL[id][4] != AWAKE else 0
static func element(id: String) -> String: return Thing.read(id).meta.get("element", "") if id != "" else ""

static func gives(id: String, forge := 0, extra := []) -> Dictionary:      # every heat adds to what it is (Craft.adds), and a little to the rest; extra: what woke in it from +7 on
	var d: Dictionary = ALL[id][2].duplicate(); var main := "cong" if place(id) == "vk" else "thu"
	for k in d: if k != main and d[k] > 0: d[k] = roundi(d[k] * (1.0 + 0.2 * mini(forge, 3) + 0.1 * maxi(forge - 3, 0)))
	if forge > 0: var a := Craft.adds(id, forge); for k in a: d[k] = d.get(k, 0) + a[k]
	for q in extra: d[q[0]] = d.get(q[0], 0) + q[1]
	return d

static func of_rank(r: int, places := PLACES) -> Array: return ALL.keys().filter(func(k): return ALL[k][1] == r and place(k) in places and ALL[k][4] != AWAKE)      # his own sword is never found, given or sold

## A find by chance. luck 0 to 3: a barrel, a monster, an iron chest, a golden one; 4 to 6: a chest hidden well, better, best. land: a relic only of a chapter he has been to. have: what he owns already, he rather finds something else.
## What is common is found often, what is rare seldom; each chapter further on shifts it a little towards the better (LATER).
const ODDS := [[82, 16, 2, 0, 0], [64, 28, 7, 1, 0], [42, 38, 16, 4, 0], [12, 42, 34, 11, 1], [34, 40, 20, 6, 0], [8, 38, 38, 15, 1], [0, 20, 45, 31, 4]]; const LATER := 0.06
static func roll(rng: RandomNumberGenerator, luck: int, where := "", land := 1, have := []) -> String:
	var W: Array = ODDS[clampi(luck, 0, 6)]; var x := pow(rng.randf(), 1.0 / (1.0 + LATER * (land - 1))) * 100.0; var r := 0
	while r < 4 and x >= W[r]: x -= W[r]; r += 1
	var all := of_rank(r).filter(func(k): return (where == "" or place(k) == where) and chapter(k) <= land); var new := all.filter(func(k): return not k in have)
	if new: all = new
	return all[rng.randi() % all.size()]

# ---------------------------------------------------------------- pictures: one sheet, made by chup_vat.tscn -- atlas
const CELL := 112; const WIDE := 12
static var sheet: Texture2D; static var order := {}
static func picture(id_: String) -> Texture2D:
	if id_.begins_with("yp-"): return Tack.picture(id_)
	var id := shape(id_)
	if sheet == null and ResourceLoader.exists("res://vat-pham/hinh.res"): sheet = load("res://vat-pham/hinh.res")
	if order.is_empty(): var l := pictured(); for i in l.size(): order[l[i]] = i
	if sheet == null or not order.has(id): return null
	var a := AtlasTexture.new(); a.atlas = sheet; a.region = Rect2(order[id] % WIDE * CELL, order[id] / WIDE * CELL, CELL, CELL); return a
static func pictured() -> Array: return ALL.keys() + GOODS.keys().filter(func(k): return not LIKE.has(k) and k != "vp-kiem_ngu" and not k.begins_with("yp-")) + ["vp-chuong_tay", "vp-ruong_go", "vp-ruong_sat", "vp-ruong_vang"] + LIKE.keys().filter(func(k): return shape(k) == k) + ["vp-kiem_ngu"]      # new ones only at the end: the sheet is made in this order
