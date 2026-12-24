class_name Songs
extends RefCounted
## The twenty quiet pieces and where they belong. am/nhac-ai-NN.ogg (played over by tuyen/nhac-ai.py) comes before am/nhac-co-NN.ogg (reckoned by tuyen/nhac-co.py).
## A piece is played once, then for GAP seconds only the land is heard, then the next one of this place. Day and night have their own.
const GAP := 120.0
const LIST := [      # the name on the screen, from whom it comes, where and when it is heard, seconds
	["When the Air Grows Still", "Piero, Italy, about 1340", "Land 1, by day"], ["The White Lamb", "Giovanni da Cascia, Italy, about 1340", "Land 2, by day"], ["Beside a Clear River", "Giovanni da Cascia, Italy, about 1340", "Land 3, by day"], ["With Open Arms", "Giovanni da Cascia, Italy, about 1340", "Land 4, by day"], ["Kyrie of the Round", "Unknown, Italy, 14th century", "Land 5, by day"],
	["Upon the Riverbank", "Giovanni da Cascia, Italy, about 1340", "Land 6, by day"], ["The High Eagle", "Jacopo da Bologna, Italy, about 1345", "Land 7, by day"], ["The Hidden Face", "Giovanni da Cascia, Italy, about 1340", "Land 8, by day"], ["The Great Fury", "Jacopo da Bologna, Italy, about 1345", "Land 9, by day"], ["This Maiden, Love", "After Francesco Landini, Italy, about 1380", "Land 10, by day"],
	["The Riders", "Piero, Italy, about 1340", "Towns and cities, by day"], ["Greensleeves", "English song, 1580", "Towns and cities, by day"], ["Scarborough Fair", "Old English song", "Fishing village, by day"],
	["How Sweetly", "Giovanni da Cascia, Italy, about 1340", "Lands 1 and 9, by night"], ["A Lady Once Fair", "Giovanni da Cascia, Italy, about 1340", "Lands 2 and 10, by night"], ["Newly Come", "Jacopo da Bologna, Italy, about 1345", "Lands 3 and 6, by night"], ["In the Shade of a Tree", "Piero, Italy, about 1340", "Lands 4 and 7, by night"], ["Agnus Dei", "Gherardello da Firenze, Italy, about 1350", "Lands 5 and 8, by night"],
	["The Inn by the Gate", "Đội 7 Studio, in the manner of an estampie", "Towns and cities, by night"], ["Evening Blessing", "Unknown, Italy, 14th century", "Fishing village, by night"]]
const DAY := {1: [1, 7], 2: [2, 10], 3: [3, 6], 4: [4, 8], 5: [5, 3], 6: [6, 3], 7: [7, 5], 8: [8, 5], 9: [9, 1], 10: [10, 2], 11: [9, 5], 12: [13, 12]}
const NIGHT := {1: [14, 16], 2: [15, 14], 3: [16, 18], 4: [17, 15], 5: [18, 17], 6: [16, 15], 7: [17, 18], 8: [18, 14], 9: [14, 18], 10: [15, 17], 11: [18, 16], 12: [20, 15]}

static func file(i: int) -> String: var n := "nhac-ai-%02d" % i; return n if Sound.there(n) else "nhac-co-%02d" % i
static func town(plan: Dictionary) -> bool: return bool(plan.get("town", false)) or bool(plan.get("city", false))
static func village(plan: Dictionary) -> bool: return int(plan.get("biome", 0)) == 12
static func here(plan: Dictionary, day: bool) -> Array:      # what is played in this place at this hour, one after the other
	var land := int(plan.get("biome", plan.get("land", plan.get("chapter", 3)))); var l: Array = ([11, 12] if day else [19, 17]) if town(plan) else (DAY if day else NIGHT).get(land, [3, 6])
	return l.map(file).filter(Sound.there)
