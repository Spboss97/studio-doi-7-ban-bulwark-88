class_name Fx
extends Node3D
## One skill on the stage: parts that come and go on a common clock. Everything is a function of its age, so scrub(0.6) shows it at that moment.
## A part begins at second a, stays d seconds, and swells and fades by env (shares of d). Places are in the world. The skills themselves are in spells.gd.

signal struck(who: Node3D, blow: Dictionary)
const PX := 1.0 / 58.0                      # one pixel of the drawn game in metres
const GLOWS := {                            # the bright and the deep colour of every element
	"lua": ["ff7a1e", "c41e04"], "bang": ["7fd8ff", "1f62c8"], "set": ["c48cff", "5a28f0"], "doc": ["9cf02c", "2f7a0c"], "bong": ["8a5cff", "240c68"], "thanh": ["ffcf66", "cc7a14"], "mau": ["ff2c40", "7a0210"],
	"gio": ["a8f4e4", "3aa09c"], "la": ["84e858", "267a22"], "da": ["ffb050", "7a4a1c"], "hon": ["66ecd0", "106a64"], "nuoc": ["66c0ff", "1450b4"], "to": ["dfe4ff", "7078b0"], "bun": ["a8b048", "3c3c14"], "am": ["ffd08a", "b06428"], "": ["cfe0ff", "4f7cc8"]}
static var pool := {}; static var sheet: ArrayMesh; static var grid: ArrayMesh; static var crowds := {}
static var land: Texture2D; static var land_box := Vector4.ZERO; static var floor_ := Callable()      # the hills, when there are any
static var shake := 0.0; static var quiet := false      # quiet: no lamps (many at once)
var age := 0.0; var span := 0.0; var parts: Array[Dictionary] = []; var blows: Array[Dictionary] = []; var shots: Array[Dictionary] = []; var prey := []; var hurt := 10.0; var tint := Color.WHITE; var rate := 1.0; var stay := false; var by: Node3D; var seed_ := 0.0; var cues: Array[Dictionary] = []; var hums := []      # cues: what is heard and when (Sound)

# ---------------------------------------------------------------- the few meshes everything is bent from
static func net(nx: int, ny: int) -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
	for j in ny + 1: for i in nx + 1: uv.append(Vector2(float(i) / nx, float(j) / ny)); v.append(Vector3(2.0 * i / nx - 1, 0, 2.0 * j / ny - 1))
	for j in ny: for i in nx: var k := j * (nx + 1) + i; ix.append_array([k, k + 1, k + nx + 1, k + 1, k + nx + 2, k + nx + 1])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

static func crowd(n: int) -> MultiMesh:     # n little sheets, each with its four numbers
	var size := 8
	while size < n: size *= 2
	if not crowds.has(size):
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = net(1, 1); m.instance_count = size; var g := RandomNumberGenerator.new(); g.seed = 7
		for i in size: m.set_instance_transform(i, Transform3D.IDENTITY); m.set_instance_custom_data(i, Color(g.randf(), g.randf(), g.randf(), g.randf()))
		crowds[size] = m
	return crowds[size]

static func _mat(file: String) -> ShaderMaterial:
	if sheet == null: sheet = net(36, 36); grid = net(72, 14)
	if not pool.has(file): pool[file] = load("res://shaders/%s.gdshader" % file)
	var m := ShaderMaterial.new(); m.shader = pool[file]; return m

static func pair(el: String, tint_ := Color.WHITE) -> Array:      # an element seen through the colour of a clan
	var g: Array = GLOWS.get(el, GLOWS[""]); var a := Color(g[0]); var b := Color(g[1])
	if tint_ != Color.WHITE: a = a.lerp(tint_.lightened(0.25), 0.42); b = b.lerp(tint_.darkened(0.35), 0.42)
	return [a, b]

static func down(p: Vector3) -> Vector3: return Vector3(p.x, floor_.call(p.x, p.z), p.z) if floor_.is_valid() else Vector3(p.x, 0, p.z)
static func yaw(d: Vector3) -> float: return atan2(d.x, d.z)

# ---------------------------------------------------------------- parts
func _add(n: Node3D, m: ShaderMaterial, a: float, d: float, o: Dictionary) -> Dictionary:
	if m:
		var c: Array = o.get("c", pair(o.get("el", ""), tint)); m.set_shader_parameter("c1", c[0]); m.set_shader_parameter("c2", c[1]); m.set_shader_parameter("seed", o.get("seed", fposmod(parts.size() * 3.7 + seed_, 50.0))); m.set_shader_parameter("power", o.get("power", 1.0))
	var p := {n = n, m = m, a = a, d = maxf(d, 0.01), env = o.get("env", Vector2(0.06, 0.4)), o = o, on = false}; n.visible = false
	if n is GeometryInstance3D: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.material_override = m; n.set("custom_aabb", AABB(Vector3.ONE * -14, Vector3.ONE * 28))
	add_child(n); parts.append(p); span = maxf(span, a + d); return p

## A picture on the land. size: radius, or half width and half length of a lane that lies along turn.
func ground(what: int, at: Vector3, size: Variant, a: float, d: float, o := {}) -> Dictionary:
	var m := _mat("fx_ground"); var n := MeshInstance3D.new(); n.mesh = sheet; n.position = down(at); n.rotation.y = o.get("turn", 0.0); m.set_shader_parameter("what", what); m.set_shader_parameter("size", size if size is Vector2 else Vector2.ONE * float(size)); m.set_shader_parameter("arg", o.get("arg", 0.0)); if o.has("hole"): m.set_shader_parameter("hole", o.hole); m.set_shader_parameter("gate", o.get("gate", Vector2.ZERO))
	m.render_priority = -1 if what in [6, 7, 9, 10, 15] else 0
	if land: m.set_shader_parameter("land", land); m.set_shader_parameter("land_box", land_box)
	return _add(n, m, a, d, o)

## Light with a body: form 0 arc, 1 tube, 2 ball, 3 sheet to the eye, 4 cone along z.
func shape(form: int, what: int, at: Vector3, dim: Vector4, a: float, d: float, o := {}) -> Dictionary:
	var m := _mat("fx_shape"); var n := MeshInstance3D.new(); n.mesh = grid; n.position = at; n.basis = o.get("basis", Basis(Vector3.UP, o.get("turn", 0.0))); m.set_shader_parameter("form", form); m.set_shader_parameter("what", what); m.set_shader_parameter("dim", dim); return _add(n, m, a, d, o)

func sparks(what: int, road: int, at: Vector3, n: int, a: float, d: float, o := {}) -> Dictionary:
	var m := _mat("fx_spark"); var q := MultiMeshInstance3D.new(); q.multimesh = crowd(n); q.position = at; q.basis = o.get("basis", Basis(Vector3.UP, o.get("turn", 0.0))); m.set_shader_parameter("what", what); m.set_shader_parameter("road", road); m.set_shader_parameter("life", o.get("life", d - float(o.get("late", 0.0))))
	for k in ["late", "speed", "cone", "grav", "drag", "radius", "rise", "whirl", "grow", "stretch", "to"]: if o.has(k): m.set_shader_parameter("turn" if k == "whirl" else k, o[k])
	if not o.has("env"): o.env = Vector2(0.0, 0.15)
	return _add(q, m, a, d, o)

## Lightning (0), a ray (1), pulses that flow back (2), a strand (3) from one place to another. from and to may be nodes or callables.
func thread(what: int, from: Variant, to: Variant, a: float, d: float, o := {}) -> Dictionary:
	var m := _mat("fx_bolt"); var n := MeshInstance3D.new(); n.mesh = grid; m.set_shader_parameter("what", what); m.set_shader_parameter("wide", o.get("wide", 0.12)); m.set_shader_parameter("jag", o.get("jag", 0.35)); o.from = from; o.to_ = to; return _add(n, m, a, d, o)

## Something solid. rise: comes up out of the ground; fall: comes down from so high; to: flies there, lob: over a hill of air; spin: turns a second.
func prop(id: String, at: Vector3, a: float, d: float, o := {}) -> Dictionary:
	var t := Thing.make(id, 1); t.position = at; var c: Array = o.get("c", pair(o.get("el", ""), tint)); var pal: PackedVector3Array = t.mat.get_shader_parameter("pal"); pal[5] = Vector3(c[0].r, c[0].g, c[0].b); t.mat.set_shader_parameter("pal", pal); t.mat.set_shader_parameter("power", o.get("power", 1.3)); t.mat.set_shader_parameter("gone_col", Vector3(c[0].r, c[0].g, c[0].b))
	if t.lamp: t.lamp.visible = false
	if o.has("ghost"): t.mat.set_shader_parameter("rim", 2.4); t.mat.set_shader_parameter("rim_col", Vector3(c[0].r, c[0].g, c[0].b))
	var p := _add(t, null, a, d, o); p.at = at; return p

func lamp(at: Vector3, a: float, d: float, el: String, energy := 3.0, reach := 5.0) -> void:
	if quiet: return
	var l := OmniLight3D.new(); l.position = at + Vector3(0, 0.6, 0); l.light_color = pair(el, tint)[0]; l.omni_range = reach; var p := _add(l, null, a, d, {}); p.energy = energy * 0.55

## Something is heard at second a. The same sound at the same place is not laid down twice.
func cue(a: float, name_: String, at: Vector3, db := 0.0, from := 0.0) -> void:
	for c in cues: if c.name == name_ and absf(c.a - a) < 0.6 and c.at.distance_to(at) < 0.8: c.a = minf(c.a, a); c.db = maxf(c.db, db); return
	cues.append({a = a, name = name_, at = at, db = db, from = from, done = false})
func gather(a: float, d: float, el: String, at: Vector3, db := 0.0) -> void:      # a spell gathers for d seconds: the sound rises for 1.1 seconds and is to be at its top when it strikes
	if d < 0.2 or cues.any(func(c): return c.name.begins_with("gom-") and absf(c.a - a) < 0.5): return
	cue(a + maxf(0.0, d - 1.1), "gom-" + (el if el else "phep"), at, db, maxf(0.0, 1.1 - d))
func sign(n: String, db := 0.0) -> void:      # the sound of just this skill, when it strikes; what strikes again later is heard once more, but softer
	n = "chieu-" + n; if quiet or not Sound.note and Sound.takes(n).is_empty(): return
	var l := []; for b in (blows if blows else shots): l.append([float(b.a), b.at if b.has("at") else b.from])
	l.sort_custom(func(x, y): return x[0] < y[0]); var warned: Variant = get("w"); var place: Variant = get("m"); if l.is_empty(): l = [[warned if warned != null else Spells.T, place if place != null else position]]
	var was := -9.0; var k := 0; if o_ghost(): db -= 8.0
	for q in l: if q[0] - was >= 0.7 and k < 4: cue(q[0], n, q[1], db - (6.0 if k else 0.0)); was = q[0]; k += 1
func o_ghost() -> bool: var o = get("o_"); return o is Dictionary and o.has("ghost")
func _hear() -> void:
	for c in cues:
		if c.done or age < c.a: continue
		c.done = true; if age - c.a > 0.3: continue      # that moment is long past: somebody has turned the clock on
		var n := Sound.at(c.name, c.at, c.db, c.from); if n and c.name.begins_with("gom-"): hums.append([n, c.a + 1.1 - c.from])
func _exit_tree() -> void: for q in hums: if age < q[1]: Sound.stop(q[0])      # what he was about to do comes to nothing

## Whoever did it is no more: what has begun goes out, nothing new begins, and nobody is hurt by it.
func go_out(secs := 0.9) -> void:
	prey = []; blows.clear(); cues.clear(); parts = parts.filter(func(q): return q.a <= age); shots = shots.filter(func(q): return q.a <= age); span = age
	for q in parts: q.d = minf(q.d, age - q.a + secs); span = maxf(span, q.a + q.d)

func jolt(a: float, much: float) -> void: parts.append({n = null, a = a, d = 0.05, much = much, on = false}); span = maxf(span, a + 0.1)

# ---------------------------------------------------------------- what hurts. kind: ring, lane, cone
func blow(kind: String, at: Vector3, r: float, a: float, o := {}) -> void: blows.append({kind = kind, at = at, r = r, a = a, turn = o.get("turn", 0.0), long = o.get("long", 0.0), arg = o.get("arg", PI), n = o.get("n", 1.0), slow = o.get("slow", false), push = o.get("push", 0.0), done = false}); blows[-1].merge(o); var its := str(o.get("snd", o.get("el", ""))); cue(a, "no-" + (its if its else "phep"), at, -2.0 if r < 1.2 else 0.0); span = maxf(span, a + 0.05)      # hole: nothing happens nearer than this; gate: nor in this direction (middle, half its width)

static func inside(b: Dictionary, p: Vector3) -> bool:
	var d := Vector2(p.x - b.at.x, p.z - b.at.z).rotated(b.turn); var body := 0.22      # d.y: along the lane
	match b.kind:
		"lane": return absf(d.x) < b.r + body and absf(d.y) < b.long + body
		"cone": return d.length() < b.r + body and (absf(atan2(d.x, d.y)) < b.arg or d.length() < 0.5)
	if b.has("spots"): for q: Vector3 in b.spots: if Vector2(p.x - q.x, p.z - q.z).length() < b.spot: return false      # shelters
	if d.length() < b.get("hole", 0.0) or (b.has("gate") and absf(angle_difference(atan2(p.x - b.at.x, p.z - b.at.z), b.gate.x)) < b.gate.y): return false
	return d.length() < b.r + body

static func spot(w: Node3D, from: Vector3) -> Vector3: return w.near_to(from) if w.has_method("near_to") else w.global_position      # long and wide bodies are hit where they are nearest

func _hurt(b: Dictionary, who: Node3D) -> void:
	struck.emit(who, b); if get("great"): b.king = true
	if hurt > 0 and b.n > 0 and who.has_method("suffer"):
		var n: float = hurt * b.n * (by.worth(who) if is_instance_valid(by) else 1.0)      # by: his own shot, which may strike twice as hard and wake what sleeps in his things
		who.suffer(n, b.get("from", b.at), b); if is_instance_valid(by): by.landed(who, n); by.gifts.on("hit", who)

# ---------------------------------------------------------------- the clock
func _ready() -> void: scrub(age)
func _process(dt: float) -> void:
	if stay: return
	scrub(age + dt * rate)
	if age > span + 0.05: queue_free()

func scrub(x: float) -> void:
	age = x; if cues and not stay and not quiet: _hear()
	for p in parts:
		var t := age - float(p.a); var on: bool = t >= 0 and t <= p.d
		if p.n == null:
			if on and not p.on: shake = maxf(shake, p.much)
			p.on = on or p.on; continue
		if on != p.on: p.n.visible = on; p.on = on
		if on: _show(p, t, t / float(p.d))
	for b in blows:
		if not b.done and age >= b.a:
			b.done = true
			for w in prey: if is_instance_valid(w) and inside(b, spot(w, b.at)): _hurt(b, w)
	for s in shots:
		if s.done or age < s.a or age > s.a + s.d: continue
		var q := _shot_at(s, age - s.a)
		for w in prey: if is_instance_valid(w) and w.is_inside_tree() and Vector2(spot(w, q).x - q.x, spot(w, q).z - q.z).length() < s.r + 0.25: s.done = true; _hurt(s, w); _burst(s, q); break

func _shot_at(s: Dictionary, t: float) -> Vector3:
	var d: Vector3 = s.dir.rotated(Vector3.UP, s.bend * t); var v: Vector3 = s.from + (d * s.speed * t if s.bend == 0.0 else s.dir.rotated(Vector3.UP, s.bend * t * 0.5) * s.speed * t); v.y += s.lob * sin(PI * clampf(t / s.d, 0, 1)); return v

func _burst(s: Dictionary, q: Vector3) -> void:      # a shot that found someone ends there
	for p in s.parts: p.d = minf(p.d, age - p.a)
	sparks(1, 0, q, 24, age, 0.35, {el = s.el, speed = 4.0, grow = Vector2(0.09, 0.02), stretch = 1.0}); shape(3, 7, q, Vector4(0.6, 0, 0, 0), age, 0.22, {el = s.el})
	if age < span + 1.0 and s.el: Sound.at("no-" + str(s.el), q, -5.0)

func _show(p: Dictionary, t: float, x: float) -> void:
	var o: Dictionary = p.get("o", {}); var n: Node3D = p.n; var fade := smoothstep(0.0, maxf(p.env.x, 0.001), x) * (1.0 - smoothstep(1.0 - maxf(p.env.y, 0.001), 1.0, x))
	if p.m: p.m.set_shader_parameter("k", x); p.m.set_shader_parameter("t", t); p.m.set_shader_parameter("fade", fade)
	if p.has("energy"): n.light_energy = p.energy * fade; return
	if o.has("shot"):
		var q := _shot_at(o.shot, t); var q2 := _shot_at(o.shot, t + 0.02); n.position = q
		if o.has("aim"): n.basis = _up_to(q2 - q) * Basis(Vector3.UP, t * float(o.get("spin", 0.0))) * Basis.from_scale(Vector3.ONE * float(o.get("scale", 1.0)))
		return
	if o.has("on"): n.global_position = (o.on as Node3D).global_position + o.get("off", Vector3.ZERO) if is_instance_valid(o.on) else n.global_position
	if o.has("from"): p.m.set_shader_parameter("end_a", _place(o.from)); p.m.set_shader_parameter("end_b", _place(o.to_)); return
	if o.has("swell"): var s: Vector2 = o.swell; n.scale = Vector3.ONE * lerpf(s.x, s.y, 1.0 - pow(1.0 - x, 2.2))
	if o.has("whirl_") : n.rotation.y = o.get("turn", 0.0) + t * float(o.whirl_)
	if p.has("at"): _solid(p, o, n, t, x)

func _solid(p: Dictionary, o: Dictionary, n: Node3D, t: float, x: float) -> void:
	var at: Vector3 = p.at; var s := float(o.get("scale", 1.0)); var gone := 0.0
	if o.has("rise"): var u := clampf(t / float(o.get("quick", 0.13)), 0, 1); u = 1.0 - pow(1.0 - u, 3.0) + 0.12 * sin(u * PI); at.y -= float(o.rise) * s * (1.0 - u) + float(o.rise) * s * 1.1 * smoothstep(0.80, 1.0, x) * float(o.get("sink", 1.0))
	if o.has("fall"): var f := clampf(t / float(o.get("quick", 0.3)), 0, 1); at.y += float(o.fall) * (1.0 - f * f)
	if o.has("to"): at = at.lerp(o.to, clampf(t / float(o.get("quick", p.d)), 0, 1)); at.y += float(o.get("lob", 0.0)) * sin(PI * clampf(x, 0, 1))
	if o.has("bob"): at.y += sin(t * 5.0) * float(o.bob)
	if o.has("melt"): gone = smoothstep(1.0 - float(o.melt), 1.0, x)
	if o.has("swell"): s *= lerpf(o.swell.x, o.swell.y, 1.0 - pow(1.0 - clampf(t / float(o.get("quick", 0.2)), 0, 1), 3.0))
	n.position = at; var b: Basis = o.get("basis", Basis(Vector3.UP, o.get("turn", 0.0)))
	if o.has("spin"): b = b * Basis(o.get("axis", Vector3.UP), t * float(o.spin))
	if o.has("swing"): b = b * Basis(Vector3.BACK, sin(t * 11.0) * float(o.swing) * (1.0 - x))
	n.basis = b * Basis.from_scale(Vector3.ONE * s); Thing.fade(n.mat, gone)

static func _place(q: Variant) -> Vector3: return q.call() if q is Callable else q.global_position + Vector3(0, 0.9, 0) if q is Node3D else q
static func _up_to(d: Vector3) -> Basis:      # +y looks along d
	var y := d.normalized(); var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.BACK).normalized(); return Basis(x, y, x.cross(y))
