class_name Songs
extends RefCounted
## The twenty quiet pieces and where they belong. am/nhac-ai-NN.ogg (played over by tuyen/nhac-ai.py) comes before am/nhac-co-NN.ogg (reckoned by tuyen/nhac-co.py).
## A piece is played once, then for GAP seconds only the land is heard, then the next one of this place. Day and night have their own.
const GAP := 120.0
const LIST := [      # the name on the screen, from whom it comes, where and when it is heard, seconds
	["A Dark Cloud Rising", "German song, about 1600", "Land 1, by day"], ["Machaut's Dance", "Guillaume de Machaut, about 1350", "Land 2, by day"], ["La Folia", "Francisco Salinas, 1577", "Land 3, by day"], ["The Armed Man", "French song, about 1450", "Land 4, by day"], ["Since You Never See Us", "Juan del Encina, about 1500", "Land 5, by day"],
	["A Ship Comes Laden", "German song, about 1600", "Land 6, by day"], ["Fair One Who Holds My Life", "Thoinot Arbeau, 1588", "Land 7, by day"], ["Green Grows the Holly", "Henry VIII, about 1515", "Land 8, by day"], ["Doves Figary", "John Playford, 1651", "Land 9, by day"], ["The Morning Star", "German song, 16th century", "Land 10, by day"],
	["Schiarazula Marazula", "Giorgio Mainerio, 1578", "Towns and cities, by day"], ["Greensleeves", "English song, 1580", "Towns and cities, by day"], ["Scarborough Fair", "Old English song", "Fishing village, by day"], ["May Time", "Neidhart, about 1230", "Lands 1 and 9, by night"], ["La Mourisque", "Tielman Susato, 1551", "Lands 2 and 10, by night"],
	["The Minstrel Sang", "German song, 16th century", "Lands 3 and 6, by night"], ["Galliard by Lantern", "Thoinot Arbeau, 1588", "Lands 4 and 7, by night"], ["English Dance", "From an old lute book", "Lands 5 and 8, by night"], ["Ductia and Canaries", "French dances, 13th and 16th century", "Towns and cities, by night"], ["A Dance of 1508", "French dance, 1508", "Fishing village, by night"]]
## Of the two pieces of a place one is led by strings and one by the piano, turn about.
const DAY := {1: [1, 9], 2: [2, 10], 3: [3, 6], 4: [4, 8], 5: [5, 3], 6: [6, 3], 7: [7, 5], 8: [8, 5], 9: [9, 1], 10: [10, 2], 11: [9, 5], 12: [13, 12]}
const NIGHT := {1: [14, 15], 2: [15, 16], 3: [16, 17], 4: [17, 14], 5: [18, 15], 6: [16, 15], 7: [17, 18], 8: [18, 17], 9: [14, 17], 10: [15, 18], 11: [18, 15], 12: [20, 15]}

static func file(i: int) -> String: var n := "nhac-ai-%02d" % i; return n if Sound.there(n) else "nhac-co-%02d" % i
static func town(plan: Dictionary) -> bool: return bool(plan.get("town", false)) or bool(plan.get("city", false))
static func village(plan: Dictionary) -> bool: return int(plan.get("biome", 0)) == 12
static func here(plan: Dictionary, day: bool) -> Array:      # what is played in this place at this hour, one after the other
	var land := int(plan.get("biome", plan.get("land", plan.get("chapter", 3)))); var l: Array = ([11, 12] if day else [19, 17]) if town(plan) else (DAY if day else NIGHT).get(land, [3, 6])
	return l.map(file).filter(Sound.there)
