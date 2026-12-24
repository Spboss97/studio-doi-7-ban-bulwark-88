class_name Cast
## Who is who: the people of the ten chapters, the twelve kinds of monster and their eleven clans (132 in all).
## Names of the monsters and clans are those of the game (app/src/engine.js); the lines are translated from app/story19/script_en.json.

# id -> name, who that is, a line they say
const PEOPLE := {
	"cai": ["Cai", "Chuông sư mang thương", "Ta không nhớ mình là ai. Chỉ nhớ có tiếng một cô bé đếm chuông, đến chín thì ngừng."],
	"bram": ["Trưởng làng Bram", "Hồi 1 · Làng Tro", "Cai... cháu về rồi. Cháu không nhớ ta sao? Ta cũng chỉ còn nhớ được cái tên ấy thôi. Đây từng là Làng Tro. Bè lũ Quạ đốt làng đúng đêm quả chuông làng im bặt. Lửa cháy đỏ tới tận bờ biển."],
	"odo": ["Thợ săn Odo", "Hồi 2 · Rừng Hươu Trắng", "Khẽ thôi, người lạ. Rừng Hươu Trắng nghe thấy từng bước chân của cậu."],
	"maud": ["Bà góa Maud", "Hồi 3 · Đầm Sương", "Qua cầu cẩn thận, con ạ. Đầm Sương đã nuốt những đôi ủng tốt hơn đôi của con nhiều."],
	"gunnar": ["Thợ mỏ Gunnar", "Hồi 4 · Mỏ Đồng Đỏ", "Mỏ Đồng Đỏ đây. Cúi thấp đầu xuống, đường hầm vẫn còn sập."],
	"anselm": ["Thầy dòng câm Anselm", "Hồi 5 · Tu Viện Lặng", "(Ông viết lên bảng đá) Chín năm rồi Tu Viện Lặng chưa cất tiếng cầu kinh."],
	"pip": ["Cậu bé lái đò Pip", "Hồi 6 · Bến Đò Đen", "Anh cần đò à? Chẳng ai qua Bến Đò Đen nữa đâu, từ khi Lão Lái Đò mất bóng."],
	"edric": ["Lão binh Edric", "Hồi 7 · Lâu Đài Đổ", "Đứng lại. Ta là Edric, người lính cuối cùng của Lâu Đài Đổ. Lời thề của ta vẫn giữ những bức tường này."],
	"linh_ma": ["Người lính ma", "Hồi 8 · Băng Nguyên Camlann", "Ngươi thấy được ta sao? Vậy ngươi chính là người mà những hồi chuông đã đánh thức."],
	"hien_gia": ["Hiền giả mù", "Hồi 9 · Núi Lửa Ngủ", "Ta không thấy cậu, nhưng ta nghe chín hồi chuông trong bước chân cậu."],
	"elen": ["Elen", "Hồi 10 · Đảo Avalon", "Anh Cai! Anh đến rồi. Em nghe từng hồi chuông ngân lên, và em biết đó là anh."],
	"npc_01": ["Người sàng tro Wenna", "Hồi 1 · Làng Tro", "Bước nhẹ thôi. Dưới lớp tro này còn chìa khoá của mười hai căn nhà."],
	"npc_02": ["Người nuôi ong Perrin", "Hồi 2 · Rừng Hươu Trắng", "Đứng yên một chút, ong đang làm quen với mùi của anh đấy."],
	"npc_03": ["Ông lão thả lờ Hobb", "Hồi 3 · Đầm Sương", "Cậu đi giày mà dám xuống đầm này à? Ta phải đi cà kheo đấy."],
	"npc_04": ["Thợ mỏ gánh quặng Ebba", "Hồi 4 · Mỏ Đồng Đỏ", "Khẽ thôi, con hoàng yến đang nghe. Nó còn hót thì ta còn thở được."],
	"npc_05": ["Sơ Odile", "Hồi 5 · Tu Viện Lặng", "(Bà viết lên phiến đá) Tôi đã thề không nói. Nhưng anh cứ hỏi, nến sẽ trả lời thay tôi."],
	"npc_06": ["Thuyền trưởng Corm", "Hồi 6 · Bến Đò Đen", "Một chân ta gửi dưới sông rồi. Cậu đi cẩn thận, sông chưa trả lại thứ gì bao giờ."],
	"npc_07": ["Anh hề Fitch", "Hồi 7 · Thành Đổ", "Suỵt, nhà vua chưa cho ta lui. Ngồi đi, hàng ghế nào cũng còn trống."],
	"npc_08": ["Sigrun nhặt tên", "Hồi 8 · Đồng Băng Camlann", "Đừng giẫm lên tuyết chỗ đó. Dưới ấy còn một cái tên ta chưa đọc."],
	"npc_09": ["Thợ thuỷ tinh Renard", "Hồi 9 · Núi Lửa Ngủ", "Đứng xa quả cầu ra. Chỉ lửa ở đây mới nấu được thứ kính nhìn xuyên sương Avalon."],
	"npc_10": ["Morwen đàn hạc", "Hồi 10 · Đảo Avalon", "Nói khẽ thôi. Ta đàn để ngài khỏi phải thức một mình."],
	"lunet": ["Người giữ bướm đêm Lunet", "Hồi 3 · Đầm Sương", "Đừng xua chúng. Mỗi con bướm này từng là một người lạc trong sương, và chiếc đèn là đường về của họ."],
	"mari": ["Mari", "Mở đầu · Làng chài Sóng Ru", "Mười. Này, anh gì ơi! Dậy đi!"],
	"carys": ["Carys", "Mở đầu · Làng chài Sóng Ru", "Anh là người con Mari nhặt được đấy à? Nó kể suốt từ sáng, tôi khâu lệch cả một đường buồm."],
	"nesta": ["Bà Nesta", "Mở đầu · Làng chài Sóng Ru", "Nằm yên. Vết thương này không chảy máu, nó rỉ nước biển."],
	"lai_buon": ["Lái buôn", "Chợ của mọi trại", "Thuốc, bùa, dây thừng, cái gì cũng có. Xem đi, chưa mua cũng được."],
	"tho_ren": ["Thợ rèn", "Lò rèn của mọi trại", "Đưa mũi thương đây. Lửa còn đỏ thì còn mài được."],
	"dan_0": ["Người đàn bà trong làng", "Dân làng · áo đổi theo 10 hồi", "Đêm nào mấy ngọn đèn cũng gọi tên tôi, nhưng tôi không đi theo."],
	"dan_1": ["Người nông dân", "Dân làng · áo đổi theo 10 hồi", "Thuyền của tôi chìm rồi, cả lưới cũng mất."],
	"dan_2": ["Bà cụ trong làng", "Dân làng · áo đổi theo 10 hồi", "Khi nào nước trong lại, ta sẽ ra đây đánh cá."]}
const MAUD := ["Qua cầu cẩn thận, con ạ. Đầm Sương đã nuốt những đôi ủng tốt hơn đôi của con nhiều.", "Mãng Xà Độc làm tổ dưới nhà nguyện chìm. Nọc của nó nhuộm đen cả vùng nước này.", "Giết được nó thì con đường của thợ mỏ tới Mỏ Đồng Đỏ sẽ lại khô ráo."]

# id -> name, how it fights
const KINDS := {
	"soi": ["Lang xám", "Lao thẳng khi thấy con mồi."], "linh_khien": ["Lính khiên", "Chịu ít sát thương từ phía trước."], "cung_gai": ["Cung thủ gai", "Giữ khoảng cách, ngắm trước khi bắn."], "hon_lanh": ["Hồn lạnh", "Hút máu hoặc dịch chuyển sau lưng."],
	"tu_si_suong": ["Tu sĩ sương", "Chữa đồng đội hoặc rải vùng nguyền."], "qua_sat": ["Quạ mỏ sắt", "Vờn quanh rồi bổ xuống."], "linh_xuong": ["Lính xương", "Tấn công hai nhịp liên tiếp."], "coc_dam": ["Cóc đầm lầy", "Phun đầm độc, chậm nhưng nguy hiểm."],
	"doi_do": ["Dơi đỏ", "Bám sườn và rút máu."], "ky_si": ["Kỵ sĩ lưu đày", "Phi nước đại dọc đường cảnh báo."], "dom_lua": ["Đốm lửa ma", "Bắn cầu lửa ra nhiều hướng."], "nhen_dem": ["Nhện dệt đêm", "Giăng tơ làm chậm bước chân."]}
const CLANS := ["Rừng Thẳm", "Thiết Giáp", "Băng Lam", "Tro Đỏ", "Dạ Tinh", "Hoàng Kim", "Huyết Nguyệt", "Gió Lốc", "Độc Nha", "Sấm Tím", "Vương Miện"]
const MOVES := {"idle": "Đứng", "walk": "Đi", "run": "Chạy", "talk": "Nói", "work": "Làm việc", "attack1": "Đòn 1", "attack2": "Đòn 2", "attack3": "Đòn 3", "rise": "Vọt lên", "guard": "Thủ thế", "stun": "Choáng", "howl": "Hú", "thrust": "Đâm", "sweep": "Quét", "bell": "Chuông", "dash": "Lướt", "drink": "Uống thuốc", "hit": "Trúng đòn", "die": "Gục"}

# what the villagers wear in each chapter: linen, shirt, main cloth, trimming, dark cloth
const WARDROBE := [
	["d8cdb8", "b5a68c", "6a5040", "a0452f", "3f3833"], ["e4dcc4", "b9a878", "4f6b38", "9a6630", "4a4030"], ["d2d4c4", "a9ad92", "3a6466", "8a8a44", "3c4440"], ["dccbb0", "a88a66", "7a4c30", "c8743a", "453a34"], ["dcd8cf", "a39c92", "54505e", "7a644a", "35323a"],
	["d4d6d8", "9aa6b0", "2f4a66", "b88c48", "333a44"], ["e0d2c0", "b09a8a", "7c2f34", "c09a50", "40343a"], ["e8eef2", "b9c8d2", "4f6f92", "9cc0d8", "3f4a58"], ["e2cdb2", "b99a74", "8a3a26", "e0923c", "42302a"], ["f2efe4", "d2dcc6", "5a8f6c", "dcb858", "4c5a50"]]
const WEARS := [[0, 0, 2, 3], [4, 1, 2, 3], [0, 4, 2, 3]]   # which of these goes to the four places of each villager's clothes

static func beast(kind: String, clan: int) -> Actor: return Actor.make(kind, clan)
static func beast_name(kind: String, clan: int) -> String: return "%s · %s" % [KINDS[kind][0], CLANS[clan]]

## One of the villagers dan_0, dan_1, dan_2, dressed for a chapter (1 to 10).
static func villager(i: int, chapter := 1) -> Actor:
	var p := {}; var w: Array = WARDROBE[clampi(chapter, 1, 10) - 1]
	for k in 4: p[str(k + 1)] = w[WEARS[i][k]]
	return Actor.make("dan_%d" % i, -1, {"pal": p})
