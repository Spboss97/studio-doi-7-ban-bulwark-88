class_name Bosses
extends RefCounted
## The kings of the chapters whose bodies are finished: who they are, what their two great spells are, and their measures.
## The body itself is nhan-vat/<id>.res; Foe reads foot and height from it, the numbers here are for books, maps and menus.

const ALL := {
	"trum_01": {
		"name": "Hươu Gác Mộ", "chapter": 1,
		"lore": "Con hươu trắng cõng cả một nghĩa địa trên lưng, bia nào cũng khắc ngày mai. Sợi chỉ đỏ của Elen quấn quanh gạc nó, từng có lúc buộc vào cổ tay Cai. Nó lùi lại khi thấy Cai, như sợ anh nhớ ra. Dưới lớp da ấy là người lính đã giúp Elen trốn đi.",
		"attack1": "Rừng Gai Thức Giấc", "attack2": "Gạc Xé Trăng",
		"foot": 1.1, "height": 4.3, "walk": 1.8, "run": 5.6,
	},
	"trum_02": {
		"name": "Lão Lái Đò", "chapter": 2,
		"lore": "Lão cõng chính con đò của mình trên lưng, mũi đò trùm qua đầu như mũ. Chỗ đáng lẽ là mặt chỉ có làn nước lặng, soi vào chẳng thấy ai. Ai qua sông không đủ tiền thì để lại khuôn mặt, lão treo chúng bên thắt lưng. Trong cuốn sổ đò có tên Elen, và ở trang cuối, lão đã bán cả cái bóng của mình.",
		"attack1": "Triều Ngược", "attack2": "Đò Chở Vong",
		"foot": 1.0, "height": 4.6, "walk": 1.5, "run": 4.4,
	},
	"trum_03": {
		"name": "Hiệp Sĩ Đá", "chapter": 3,
		"lore": "Người cuối cùng trong mười hiệp sĩ giữ đường lên tu viện. Đứng gác lâu quá, ông mọc liền với cánh cổng mình giữ: vai là hai tháp canh, lưng đeo khung cửa sắt, sau đầu treo quả chuông đá không có lưỡi. Chín ngọn nến trên người ông cháy tới chín giờ khác nhau, ngọn thứ mười là trái tim còn đập sau tấm giáp vỡ. Mỗi người trong họ đã cho đi một ký ức để nhà vua được ngủ yên. Chỉ khi đá vỡ, lời thề mới buông tha ông.",
		"attack1": "Cổng Thành Đổ", "attack2": "Đá Táng Quân",
		"foot": 1.0, "height": 4.2, "walk": 1.4, "run": 4.2,
	},
	"trum_10": {
		"name": "Vua Không Tên", "chapter": 10,
		"lore": "Vị vua lấy đi từng cái tên trong vương quốc của mình, cho tới cái cuối cùng là tên của chính ông, và khuôn mặt cũng đi theo nó. Dưới vương miện mười ngọn giờ chỉ còn bóng tối và hai khe sáng. Vòng lửa sau đầu là viền của mặt trời ông đã dập tắt.",
		"attack1": "Phán Quyết Vương Quyền", "attack2": "Nhật Thực Đen",
		"foot": 1.0, "height": 4.2, "walk": 1.5, "run": 5.0,
	},
}

static func of(id: String) -> Dictionary: return ALL.get(id, {})
static func of_chapter(n: int) -> Dictionary: return of("trum_%02d" % n)
