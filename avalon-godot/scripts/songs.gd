class_name Songs
extends RefCounted
## The twenty quiet pieces and where they belong. am/nhac-ai-NN.ogg (played over by tuyen/nhac-ai.py) comes before am/nhac-co-NN.ogg (reckoned by tuyen/nhac-co.py).
## A piece is played once, then for GAP seconds only the land is heard, then the next one of this place. Day and night have their own.
const GAP := 120.0
const LIST := [      # the name on the screen, from whom it comes, where and when it is heard, seconds
	["When the Air Grows Still", "Piero, Ý, khoảng 1340", "Vùng 1, ban ngày"], ["The White Lamb", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 2, ban ngày"], ["Beside a Clear River", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 3, ban ngày"], ["With Open Arms", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 4, ban ngày"], ["Kyrie of the Round", "Khuyết danh, Ý, thế kỷ 14", "Vùng 5, ban ngày"],
	["Upon the Riverbank", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 6, ban ngày"], ["The High Eagle", "Jacopo da Bologna, Ý, khoảng 1345", "Vùng 7, ban ngày"], ["The Hidden Face", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 8, ban ngày"], ["The Great Fury", "Jacopo da Bologna, Ý, khoảng 1345", "Vùng 9, ban ngày"], ["This Maiden, Love", "Theo Francesco Landini, Ý, khoảng 1380", "Vùng 10, ban ngày"],
	["The Riders", "Piero, Ý, khoảng 1340", "Thị trấn và thành phố, ban ngày"], ["Greensleeves", "Dân ca Anh, 1580", "Thị trấn và thành phố, ban ngày"], ["Scarborough Fair", "Dân ca Anh cổ", "Làng biển, ban ngày"],
	["How Sweetly", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 1 và 9, ban đêm"], ["A Lady Once Fair", "Giovanni da Cascia, Ý, khoảng 1340", "Vùng 2 và 10, ban đêm"], ["Newly Come", "Jacopo da Bologna, Ý, khoảng 1345", "Vùng 3 và 6, ban đêm"], ["In the Shade of a Tree", "Piero, Ý, khoảng 1340", "Vùng 4 và 7, ban đêm"], ["Agnus Dei", "Gherardello da Firenze, Ý, khoảng 1350", "Vùng 5 và 8, ban đêm"],
	["The Inn by the Gate", "Đội 7 Studio, theo điệu estampie", "Thị trấn và thành phố, ban đêm"], ["Evening Blessing", "Khuyết danh, Ý, thế kỷ 14", "Làng biển, ban đêm"]]
const DAY := {1: [1, 7], 2: [2, 10], 3: [3, 6], 4: [4, 8], 5: [5, 3], 6: [6, 3], 7: [7, 5], 8: [8, 5], 9: [9, 1], 10: [10, 2], 11: [9, 5], 12: [13, 12]}
const NIGHT := {1: [14, 16], 2: [15, 14], 3: [16, 18], 4: [17, 15], 5: [18, 17], 6: [16, 15], 7: [17, 18], 8: [18, 14], 9: [14, 18], 10: [15, 17], 11: [18, 16], 12: [20, 15]}

static func file(i: int) -> String: var n := "nhac-ai-%02d" % i; return n if Sound.there(n) else "nhac-co-%02d" % i
static func town(plan: Dictionary) -> bool: return bool(plan.get("town", false)) or bool(plan.get("city", false))
static func village(plan: Dictionary) -> bool: return int(plan.get("biome", 0)) == 12
static func here(plan: Dictionary, day: bool) -> Array:      # what is played in this place at this hour, one after the other
	var land := int(plan.get("biome", plan.get("land", plan.get("chapter", 3)))); var l: Array = ([11, 12] if day else [19, 17]) if town(plan) else (DAY if day else NIGHT).get(land, [3, 6])
	return l.map(file).filter(Sound.there)
