class_name Stir
extends Node
## What is heard of a large body when it moves: its feet when they come down, a weapon, an arm, a tail or a wing that goes fast, and all he wears and is made of when he begins something.
## It listens to the bones themselves, so every move has its sounds at the right moment, also moves that are made later. For bosses, side bosses and elites: Stir.of(self) once, in their _ready.
## The plain creatures have only their steps, and only the few that are nearest to him are listened to.
## The sounds are buoc-, vung-, dong- and truot- with Sound.voice(owner) behind (tuyen/tieng-trum.py).

const EACH := 1.0 / 32.0      # so often the bones are looked at
const FEET := "^(q_)?(foot[LR]|h?paw[LR]|leg\\dc[LR]|lg\\dc[LR])$"; const ARMS := "^(handx?[LR]|itemx?[LR]|c[p]?[LR]|tailend|tail[34]|duoi9|duoi23|tr6|gac[LR]|wing3[LR]|canhB[LR]|ngon0[LR])$"
const GLIDES := ["04", "ta_hon_lanh", "ta_dom_lua", "hon_lanh", "dom_lua"]; const FLAPS := ["ta_qua_sat", "ta_doi_do", "qua_sat", "doi_do"]      # these have no step: they slide and float, or beat their wings
var f: Node3D; var body: Actor; var who := ""; var feet := []; var arms := []; var saved := 0.0; var clock := 0.0; var trod := -1.0; var swung := -1.0; var doing := ""; var way := 0.0; var steps := 0; var idle := 4.0; var high := 0.0; var falls := 0.0; var dug := 0.0; var rng := RandomNumberGenerator.new(); var tall := 3.0; var most := 0.0; var over := 0.0; var act_on := 0.0; var given := false; var mark := -1.0; var last_ := Vector3.ZERO
const FEW := 3; const EAR := 9.0; static var near_: Array[Stir] = []; var plain := false; var ask := randf() * 0.4      # plain: one of the many
static var heard := {}      # for tests: how often each of them was asked for, by who and what

static func of(f_: Node3D) -> Stir: var s := Stir.new(); s.f = f_; s.plain = f_ is Beast and not f_.elite; s.name = "Stir"; s.process_priority = 5; f_.add_child(s); return s

func _learn() -> void:      # a body it has not seen yet, or the second shape of a king
	body = f.body; body.heard = not plain; who = Sound.voice(f); feet = []; arms = []; tall = float(body.body.meta.get("tall", 3.0)) * body.size * body.scale.y; high = f.global_position.y; var a := RegEx.create_from_string(FEET); var b := RegEx.create_from_string(ARMS)
	for i in body.skel.get_bone_count():
		var n := body.skel.get_bone_name(i); var p := _at(i)
		if n.begins_with("wing3") if who in FLAPS else (a.search(n) != null and not who in GLIDES): feet.append({i = i, y = p.y, low = p.y, up = false})
		if b.search(n): arms.append({i = i, p = p})
func _look() -> Vector3: var l := arms if arms else feet; return _at(l[0].i) + _at(l[-1].i) * 3.0
func _at(i: int) -> Vector3: return body.skel.get_bone_global_pose(i).origin * body.size * body.scale.y

func _say(what: String, db: float, up := 0.0) -> void:
	db += {"vung": 3.5, "dong": 6.0}.get(what, 0.0)      # softer kinds in Sound.KINDS, for Cai and his like
	heard[who + " " + what] = heard.get(who + " " + what, 0) + 1; Sound.at("%s-%s" % [what, who], f.global_position + Vector3(0, tall * up, 0), db)

func gone() -> bool: return f.mood == "dead" if f is Beast else f.dead
func _process(dt: float) -> void:
	if plain and not _chosen(dt): return
	saved += dt; if saved < EACH: return
	if is_instance_valid(f.body) and f.body == body and saved < 0.12 and not (feet.is_empty() and arms.is_empty()):      # the bones have not moved since: a body that is out of sight moves every third frame
		var p := _look(); if p == last_: return
		last_ = p
	var d := saved; saved = 0.0; clock += d
	if not is_instance_valid(f.body) or gone(): return
	if f.body != body: _learn(); return
	if not Sound.near(f.global_position): return
	if f is Rival and f.under:      # the mole digs
		if clock > dug: dug = clock + 1.35; _say("truot", 0.0)
		return
	if plain: _tread(d); return
	_fall(d); _tread(d); _wear(d); _swing(d)

func _exit_tree() -> void: near_.erase(self)
func _chosen(dt: float) -> bool:      # of the plain ones only so many at once, whoever is near and moves
	ask -= dt; if ask > 0: return self in near_
	ask = 0.4; var b := f as Beast; var on: bool = b.mood != "dead" and b.body.pace > 0.15 and not b.kind in GLIDES and Sound.near(f.global_position, EAR)
	if not on: near_.erase(self); saved = 0.0
	elif not self in near_ and near_.size() < FEW: near_.append(self); body = null; saved = 0.0
	return self in near_

func _fall(d: float) -> void:      # he comes down from a leap, or from the sky
	var y := f.global_position.y; var v := (y - high) / d; high = y
	if falls < -3.0 and v > -0.6: _say("buoc", 7.0); _say("dong", 5.0, 0.4); trod = clock
	falls = v

func _tread(d: float) -> void:
	way += absf(body.pace) * d; if way > (tall * 0.34 if feet.is_empty() else _stride() * 1.2): _step()      # it slides, or lifts its feet so little that nobody sees it
	var lift := tall * (0.10 if who in FLAPS else 0.05 if body.pace < 0.15 and body.acting == "" else 0.011)      # who shifts his weight where he stands takes no step
	for q in feet:
		var y := _at(q.i).y; q.y = y; q.low = minf(q.low + d * tall * 0.006, y)
		if y > q.low + lift * 2.0: q.up = true
		elif q.up and y < q.low + lift: q.up = false; _step()

func _stride() -> float: var g := "run" if body.gait > 1.5 and body.player.has_animation("run") else body.walk_(); return body.speed_of(g) * body.length_of(g) * 0.5      # how far he comes with one step
func _step() -> void:
	if clock - trod < (0.13 if f is Beast else 0.085): return
	trod = clock; way = 0.0; steps += 1; var fast: bool = body.pace > body.speed_of("run") * 0.6
	_say("buoc", (3.0 if body.acting != "" else 1.5 if fast else 0.0) + _size())
	if not plain and steps % (3 if fast else 4) == 0: _say("dong", -5.0, 0.4)
func _size() -> float: return clampf((tall - 3.0) * 2.0, -3.0, 2.5) - (7.0 if plain else 3.0 if f is Beast else 0.0)      # an elite is heard, a king more

## A limb goes fast: it is heard if it is faster than the last one has been, less and less as time goes by; so a long skill has its accents and is no steady hiss. And a blow that is no swing is heard when it lands.
func _swing(d: float) -> void:
	over = 0.0; for q in arms: var p := _at(q.i); over = maxf(over, (p - q.p).length() / d / (tall * 1.9)); q.p = p
	most *= exp(-d / 1.1)
	if body.acting == "" or body.acting in ["hit", "howl", "phase"]: most = maxf(most * 0.8, 0.0); return
	var need := maxf(0.9, most * 0.8)
	if over > need and clock - swung > 0.34 and body.act_t > minf(0.2, mark - 0.12): _whip(clampf(over * 2.0 - 1.0, 0.0, 4.0))
	most = maxf(most, over)
	if not given and mark > 0 and body.act_t > mark - 0.10:
		given = true; if clock - swung > 0.42: _whip(0.0)
func _whip(db: float) -> void: swung = clock; _say("vung", db + _size(), 0.55)

func _wear(d: float) -> void:
	idle -= d
	if body.acting != doing or body.act_t < act_on: doing = body.acting; given = false; mark = body.mark_of(doing) if doing != "" and body.player.get_animation(body.clip(doing)).has_marker("strike") else -1.0; if doing != "": _say("dong", 0.0, 0.4); idle = rng.randf_range(4.0, 8.0)
	elif idle < 0: idle = rng.randf_range(5.0, 9.0); _say("dong", -6.0, 0.4)
	act_on = body.act_t
