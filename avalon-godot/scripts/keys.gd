class_name Keys
extends RefCounted
## Which key does what. The game asks for a key by its first, plain name (KEY_M is the map): Keys.of(event) says which plain key the pressed one stands for, whatever the player has laid it on.
## What is held or pressed in the fight stands in the InputMap as well (left, run, hit ...). Prefs keeps the player's choice, setting.gd shows it. A new key of the game is written down here.

const ALL := {"left": ["Walk Left", KEY_A, KEY_LEFT], "right": ["Walk Right", KEY_D, KEY_RIGHT], "up": ["Walk Up", KEY_W, KEY_UP], "down": ["Walk Down", KEY_S, KEY_DOWN], "run": ["Run", KEY_SHIFT, 0], "sneak": ["Sneak", KEY_Z, KEY_CTRL], "sit": ["Sit Down", KEY_V, 0],
	"hit": ["Strike", KEY_SPACE, KEY_J], "bell": ["Ring the Bell", KEY_Q, KEY_K], "dash": ["Dash", KEY_C, KEY_L], "drink": ["Drink a Potion", KEY_H, KEY_X], "friend": ["Companion's Skill", KEY_R, 0], "beast": ["Creature's Great Skill", KEY_U, 0], "order": ["Order the Creature", KEY_Y, 0],
	"talk": ["Take, Talk, Open", KEY_E, 0], "camp": ["Forge, Camp, Save", KEY_F, 0], "map": ["Map", KEY_M, 0], "bag": ["Bag", KEY_I, KEY_B], "quests": ["Quests", KEY_N, 0], "party": ["Companions", KEY_P, 0], "nest": ["Nest and Creatures", KEY_O, 0]}
const HELD := ["left", "right", "up", "down", "run", "hit", "bell", "dash", "talk", "drink", "bag"]      # these are asked for as actions
const FIXED := [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_TAB, KEY_MINUS, KEY_EQUAL, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_F3, KEY_F8, KEY_F9, KEY_F10]      # they have their work already

static var now := plain(); static var stands := {}; static var said := {}; static var moved := false; static var told := {}

static func plain() -> Dictionary:
	var d := {}; for a in ALL: d[a] = [ALL[a][1], ALL[a][2]]
	return d
static func word(k: int) -> String: return OS.get_keycode_string(k) if k else "–"

static func put() -> void:      # after every change, and once at the start
	stands = {}; said = {}; told = {}; moved = now != plain()
	for a in ALL:
		said[word(ALL[a][1])] = word(now[a][0])
		for k in now[a]: if k: stands[k] = ALL[a][1]
	for a in HELD + ["dialogic_default_action"]:
		if InputMap.has_action(a): InputMap.action_erase_events(a)
		else: InputMap.add_action(a)
		for k in (now.talk + [KEY_ENTER] if a == "dialogic_default_action" else now[a]): if k: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
	Names.seen.clear()

static func pressed(e: InputEventKey) -> int: return e.physical_keycode if e.physical_keycode != KEY_NONE else e.keycode
static func of(e: InputEventKey) -> int:
	if stands.is_empty(): put()
	var k := pressed(e); if stands.has(k): return stands[k]
	if moved: for a in ALL: if k == ALL[a][1] or k == ALL[a][2]: return KEY_NONE      # it has been given up
	return e.keycode if e.keycode != KEY_NONE else k

## A new key for an action (at 0: the first, 1: the second). Whoever had it takes the old one; gives back who that was. "-": this key cannot be had.
static func lay(a: String, at: int, k: int) -> String:
	if k in FIXED or k == KEY_NONE: return "-"
	var next := now.duplicate(true); var old: int = next[a][at]; var who := ""
	for b in ALL: for i in 2: if next[b][i] == k: next[b][i] = old; who = b
	next[a][at] = k; for b in ALL: if next[b][0] == 0: next[b] = [next[b][1], 0]
	if next.values().any(func(q): return q[0] == 0): return "-"      # somebody would be left without any
	now = next; put(); return who if who != a else ""

static func shown(plain_: String) -> String: return said.get(plain_, plain_)      # what stands on the screen for "Space", "Q" ...
static var find := RegEx.create_from_string("^([A-Z])(?= · )|(?<=\\()[A-Z](?=\\)$)|(?<=[Pp]ress |[Hh]old )[A-Z](?![\\w'’])|(?<=Drink with )[A-Z](?=\\.)")
static func tell(t: String) -> String:      # "E · Open", "Close  (I)", "Press Y to call it back": with the key it lies on now. What came out of here is left alone when it is asked for again
	if not moved or told.has(t): return t
	var o := ""; var at := 0
	for m in find.search_all(t): o += t.substr(at, m.get_start() - at) + shown(m.get_string()); at = m.get_end()
	if at == 0: return t
	o += t.substr(at); told[o] = 1; return o
static func line() -> String:
	var way := ["W", "A", "S", "D"].map(shown); var l := [("" if way.all(func(q): return q.length() == 1) else "/").join(way) + " walk"]
	for q in [["Shift", "run"], ["Space", "strike"], ["Q", "bell"], ["C", "dash"], ["E", "take, talk"], ["F", "forge, camp, save"], ["I", "bag"], ["M", "map"], ["N", "quests"], ["O", "nest"], ["U", "great skill"], ["Y", "order"]]: l.append(shown(q[0]) + " " + q[1])
	return "    ".join(l + ["F10 settings, all keys"])
