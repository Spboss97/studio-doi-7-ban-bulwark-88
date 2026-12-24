class_name PlaceTrial
extends RefCounted
## Is this map alive wherever Cai walks? godot --headless --fixed-fps 60 -- khu MAP.json ten=FILE (all maps at once: python tuyen/thu-khu.py)
## 1. He walks with his own body from place to place all over the map: does he stay on the ground, never leap, wade slowly, dash and be thrown and come to rest?
## 2. What is heard on the way: how far does he walk before the land sounds different, and how many places are told apart?
## 3. Each weather of this map by day and by night: do wind, rain, what falls, the cloth on his body and the sounds agree?
## FILE: the names of all sounds (tuyen/am-thanh.py). No sound file is needed.

const DT := 1 / 60.0
const OTHER := 0.30      # so much must change in what is heard until it counts as another place
var w: Node3D; var h: Hero; var way: Way; var bad := []; var o := {}; var trail := []      # trail: [place, what is heard there]

func flat() -> Vector2: return Vector2(h.global_position.x, h.global_position.z)
func xy(p: Vector2) -> String: return "%.1f %.1f" % [p.x, p.y]
func fail(t: String) -> void: if not t in bad: bad.append(t)

func run(world: Node3D) -> void:
	w = world; h = w.hero; h.driven = true; h.set_physics_process(false); Spells.peace = true; w.herd.clear_all(); var names := {}
	for a in OS.get_cmdline_user_args(): if a.begins_with("ten="): for n in FileAccess.get_file_as_string(a.trim_prefix("ten=")).split("\n", false): names[n] = 1
	if names.is_empty(): print("KHU {}"); w.get_tree().quit(2); return
	Sound.fake = names; Sound.book = {}; Sound.streams = {}; Sound.enter(w); for i in 4: await w.get_tree().physics_frame
	way = Way.new().build(w.solids); for f in w.folk: way.block(Vector2(f.position.x, f.position.z), 0.35)
	var t0 := Time.get_ticks_msec(); var spent := []
	var parts := [_tour, _body, _heard, _live, _town, _skies] if DisplayServer.get_name() == "headless" else [_seen]      # drawn, only the look of it: the rest needs no picture
	for f: Callable in parts: await f.call(); spent.append(snappedf((Time.get_ticks_msec() - t0) / 1000.0, 0.1)); print("PART ", f.get_method(), " ", spent[-1])
	o.giay = spent[-1]
	o.map = w.key; o.loi = bad.size(); for q in bad.slice(0, 12): print("FAIL ", q)
	print("KHU ", JSON.stringify(o)); w.get_tree().quit(int(not bad.is_empty()))

# ---------------------------------------------------------------- he walks
func _tour() -> void:      # to spots spread over all the ground he can reach, the nearest next, and to the exit at last
	var a := Vector2(w.plan.start[0], w.plan.start[1]); var out := Vector2(w.plan.exit[0], w.plan.exit[1]) if w.plan.get("exit") else a; var from := way.spread(a, 0.30); var spots := []
	for k in from.size():
		if from[k] == Way.FAR or way.land[k] < 0.4: continue
		var p := way.spot(k); if spots.all(func(q): return q.distance_to(p) > 5.0): spots.append(p)
	h.place(Vector3(a.x, 0, a.y)); var fast := 0.0; var least := 9.0; var high := 0.0; var jump := 0.0; var far_ := 0.0; var lead := StuckTrial.new(); lead.w = w; lead.h = h; lead.way = way; var wet := 0; var decks := 0; var slow_ := []; var free_ := []; var count := 0; var last := flat(); var feet := {}; spots.append(out)
	o.cho = spots.size()
	while spots:
		var best := 0; if spots.size() > 1: for i in spots.size() - 1: if flat().distance_to(spots[i]) < flat().distance_to(spots[best]): best = i
		var to: Vector2 = spots.pop_at(best); var far := way.spread(to, 0.30); if lead.road(far).is_empty() and flat().distance_to(to) > 0.8: _home(a); if lead.road(far).is_empty(): continue      # from a tight corner he begins again at the entrance
		var n := 0; var held := 0; var tries := 0; var line := lead.road(far)
		while flat().distance_to(to) > 0.6 and n < 3000:
			var me := flat(); while line.size() > 1 and (me.distance_to(line[0]) < 0.12 or way.straight(me, line[1], 0.30)): line.pop_front()
			if line.size() == 1 and me.distance_to(line[0]) < 0.25: line.clear()
			var aim: Vector2 = line[0] if line else to
			var was := h.global_position; var dir := (aim - flat()).normalized(); var run_ := n % 400 < 300; h.step(dir, run_, DT); n += 1; count += 1
			var now := h.global_position; var gone := Vector2(now.x - was.x, now.z - was.z).length(); far_ += gone; jump = maxf(jump, gone); var floor_ := Land.floor_at(now.x, now.z); var off := absf(now.y - floor_); high = maxf(high, off)
			if gone > 0.12: fail("nhảy %.2f m trong một bước ở %s" % [gone, xy(flat())])
			if off > 0.16: fail("chân cách đất %.2f m ở %s" % [off, xy(flat())])
			if not Hero.dry(flat()): fail("rơi vào nước sâu hoặc ra ngoài map ở %s" % xy(flat()))
			if Land.deck(now.x, now.z) > -9: decks += 1
			var wade: bool = h.wading; if wade: wet += 1
			if n > 30: (slow_ if wade else free_).append(gone / DT / ((Hero.RUN if run_ else Hero.WALK) * Air.help(dir)))
			held = held + 1 if gone < 0.002 else 0
			if held > 30 and tries < 5: tries += 1; held = 0; line = lead.road(far); for k in 25: h.step(Vector2.from_angle(tries * 2.4), true, DT)      # what a player would do
			if held > 90: fail("đứng im trên đường tới %s, ở %s" % [xy(to), xy(flat())]); break
			if flat().distance_to(last) > 0.5: last = flat(); feet[Sound.steps(w, now)] = feet.get(Sound.steps(w, now), 0) + 1; trail.append([last, loud(Sound.me._airs())])
	o.met = snappedf(far_, 0.1); o.lech_dat = snappedf(high, 0.001); o.buoc_xa = snappedf(jump, 0.001); o.cau = decks; o.loi_nuoc = wet; o.chan = feet; free_.sort(); slow_.sort()
	if free_: o.toc_do = snappedf(free_[free_.size() / 2], 0.01); if absf(o.toc_do - 1.0) > 0.08: fail("tốc độ giữa là %.2f lần tốc độ đúng" % o.toc_do)
	if slow_.size() > 60: o.toc_do_nuoc = snappedf(slow_[slow_.size() / 2], 0.01); if absf(o.toc_do_nuoc - 0.5) > 0.08: fail("lội nước nhanh %.2f lần tốc độ trên cạn" % o.toc_do_nuoc)
	for k in feet: if not Sound.fake.has(k + "-1") and not Sound.fake.has(k): fail("bước chân không có tiếng: " + k)

func _home(a: Vector2) -> void: h.place(Vector3(a.x, 0, a.y))

func _body() -> void:      # a dash and a throw from places with room, in four directions
	var l := []; for q in trail: if way.room(q[0]) > 1.2 and l.size() < 6 and l.all(func(p): return p.distance_to(q[0]) > 6.0): l.append(q[0])
	var dash := []; var thrown := []
	for p: Vector2 in l:
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2 + 0.3); h.place(Vector3(p.x, 0, p.y)); h.facing = atan2(d.x, d.y); h.dash = 0.34; for k in 40: h.step(Vector2.ZERO, false, DT)
			if Hero.dry(flat()): dash.append(flat().distance_to(p))
			else: fail("lướt ra ngoài chỗ đi được ở %s" % xy(p))
			h.dash = 0.0; h.place(Vector3(p.x, 0, p.y)); h.shove = d * 7.0; var still := -1
			for k in 120: var was := flat(); h.step(Vector2.ZERO, false, DT); if still < 0 and flat().distance_to(was) < 0.001 and k > 3: still = k
			if not Hero.dry(flat()): fail("bị hất ra ngoài chỗ đi được ở %s" % xy(p))
			if still < 0: fail("bị hất rồi trôi mãi ở %s" % xy(p))
			thrown.append(flat().distance_to(p))
	dash.sort(); thrown.sort(); if dash: o.luot = [snappedf(dash[0], 0.01), snappedf(dash[-1], 0.01)]; o.hat = [snappedf(thrown[0], 0.01), snappedf(thrown[-1], 0.01)]; if dash[-1] < 1.5 or dash[-1] > 3.6: fail("lướt xa %.2f m" % dash[-1])
	await w.get_tree().process_frame

# ---------------------------------------------------------------- what he hears
static func apart(a: Dictionary, b: Dictionary) -> float:
	var s := 0.0; for k in a: s += absf(a[k] - b.get(k, 0.0))
	for k in b: if not a.has(k): s += b[k]
	return s
static func loud(a: Dictionary) -> Dictionary:      # only so many are heard
	var l := a.keys(); l.sort_custom(func(x, y): return a[x] > a[y]); var r := {}; for k in l.slice(0, Sound.LOOPS): r[k] = a[k]
	return r

func _heard() -> void:
	if trail.is_empty(): return
	var kinds := []; var mark: Dictionary = trail[0][1]; var longest := 0.0; var where: Vector2 = trail[0][0]; var turns := 0; var names := {}; var before: Vector2 = where
	for q in trail:
		var now: Dictionary = q[1]; var gone := before.distance_to(q[0]); if gone > longest: longest = gone; where = q[0]
		for k in now: names[k] = 1
		if now.is_empty(): fail("không nghe gì ở %s" % xy(q[0]))
		if apart(now, mark) > OTHER: turns += 1; mark = now; before = q[0]      # as the crow flies: who wanders about in one wood rightly hears that wood
		if kinds.all(func(z): return apart(z, now) > OTHER * 1.5): kinds.append(now)
	o.khu = kinds.size(); o.doi = turns; o.dai_nhat = snappedf(longest, 0.1); o.o_dau = xy(where); o.tieng = names.keys().size()
	if kinds.size() < 3 or longest > 18.0: fail("tiếng cảnh ít đổi: %d khu nghe khác nhau, cách %.0f m, tới %s vẫn nghe như cũ" % [kinds.size(), longest, xy(where)])

func _seen() -> void:      # with a picture: in a strong wind the land itself moves, and by the water the water does (only with a window, --headless leaves this out; --fixed-fps 10 makes it short)
	h.visible = false; w.hint.visible = false; w.clock.visible = false; w.free_cam = true; w.far = 25; var a := Vector2(w.plan.start[0], w.plan.start[1]); var b := Vector2(w.plan.exit[0], w.plan.exit[1]) if w.plan.get("exit") else a; var got := []
	var vp := w.get_viewport(); vp.use_taa = false; vp.msaa_3d = Viewport.MSAA_DISABLED; for k in ["ssao_enabled", "ssil_enabled", "sdfgi_enabled", "ssr_enabled", "volumetric_fog_enabled", "glow_enabled"]: w.get_world_3d().environment.set(k, false)
	w.heaven.set_now(12.0, "gio" if "gio" in w.heaven.list else w.heaven.list[0]); for f in w.folk: f.visible = false
	for k: float in [0.2, 0.5, 0.8]:
		var p := a.lerp(b, k); w.aim = Vector3(p.x, 0.5, 0.2); w._camera(1.0); for i in 3: await w.get_tree().process_frame
		var two := []; for i in 2:
			await RenderingServer.frame_post_draw; two.append(w.get_viewport().get_texture().get_image()); for j in 4: await w.get_tree().process_frame
		var n := 0; var all := 0; for x in range(0, two[0].get_width(), 4): for y in range(0, two[0].get_height(), 4): all += 1; var c: Color = two[0].get_pixel(x, y); var d: Color = two[1].get_pixel(x, y); n += int(absf(c.r - d.r) + absf(c.g - d.g) + absf(c.b - d.b) > 0.06)
		got.append(snappedf(100.0 * n / all, 0.1))
	o.hinh_dong = got; if got.max() < 1.0: fail("gió thổi mà cảnh đứng im: %s %% điểm ảnh động" % str(got))

func _town() -> void:      # where people live they are heard: by day, more softly by night, the tower at noon
	if not Songs.town(w.plan) and not Songs.village(w.plan): return
	var what := "canh-pho" if Songs.town(w.plan) else "canh-xom"; var loud := []; var f: Node3D = w.folk[0] if w.folk else null; if f: h.place(f.global_position + Vector3(0, 0, 1.4))
	for q in [[12.0, "-ngay"], [0.5, "-dem"]]:
		w.heaven.set_now(q[0], "quang" if "quang" in w.heaven.list else w.heaven.list[0]); await w.get_tree().process_frame; var a: Dictionary = Sound.me._airs(); loud.append(snappedf(a.get(what + q[1], 0.0), 0.01)); if loud[-1] < 0.1 or loud[-1] > 0.65: fail("tiếng người ở %s là %.2f" % [what + q[1], loud[-1]])
	w.heaven.hour = 11.99; Sound.note = true; Sound.asked = {}; for i in 120: await w.get_tree().process_frame
	if not Sound.asked.has("chuong-pho"): fail("giữa trưa không nghe chuông")
	Sound.me.street = 0.0; for i in 4: await w.get_tree().process_frame
	o.pho = loud; o.nhac = [Songs.here(w.plan, true), Songs.here(w.plan, false)]; Sound.note = false

func _live() -> void:      # the loudspeakers themselves follow him from one place to the most different one
	if trail.size() < 2: return
	var pair := [0, 0, 0.0]; for i in range(0, trail.size(), 3): for j in range(i + 3, trail.size(), 7): var d := apart(trail[i][1], trail[j][1]); if d > pair[2]: pair = [i, j, d]
	var got := []
	for i in 2:
		var p: Vector2 = trail[pair[i]][0]; h.place(Vector3(p.x, 0, p.y)); for k in 240: await w.get_tree().process_frame
		var on := {}
		for k in 6:      # people walk about, so what is wanted may just have changed: it is given two seconds more
			on = {}; for v in Sound.me.loops: if v.p.playing: on[v.name] = v.k
			if Sound.me.airs.keys().all(func(n): return absf(on.get(n, 0.0) - Sound.me.airs[n]) <= 0.06): break
			for i_ in 20: await w.get_tree().process_frame
		got.append(on); var to: Dictionary = Sound.me.airs; for k in to: if absf(on.get(k, 0.0) - to[k]) > 0.06: fail("loa không theo kịp ở %s: %s là %.2f, cần %.2f" % [xy(p), k, on.get(k, 0.0), to[k]])
		if on.size() > Sound.LOOPS: fail("quá nhiều tiếng cảnh một lúc")
	o.xa_nhat = snappedf(pair[2], 0.01); o.hai_noi = [xy(trail[pair[0]][0]), got[0].keys(), xy(trail[pair[1]][0]), got[1].keys()]
	if apart(got[0], got[1]) < OTHER: fail("hai nơi khác nhau nhất vẫn nghe như nhau")

var hang := []
func _look() -> void:      # what swings is to be seen only in the moment when the skeleton has been worked on
	var s: Skeleton3D = h.body.skel; hang = []; for q in h.body.body.springs: var b := s.find_bone(q.end); if b >= 0: hang.append(s.get_bone_global_pose(b).origin)
func _swings(n: int) -> Array:      # how far his loose cloth hangs from where it was, on an average over n pictures
	var sum := []
	for i in n:
		await w.get_tree().process_frame; var l := hang; if sum.is_empty(): sum = l
		else: for k in l.size(): sum[k] += l[k]
	return sum.map(func(q): return q / n)

func _skies() -> void:
	var s: Heaven = w.heaven; var p: Vector2 = trail[0][0] if trail else flat(); h.place(Vector3(p.x, 0, p.y)); Sound.note = true; var seen := []; var day := {}; var night := {}; var kinds := {}; for k in s.list: kinds[k] = 1
	for k: String in kinds:
		for hour: float in [12.0, 0.5]:
			for a in Heaven.KINDS[k].get("air", {}): s.need(a)
			s.set_now(hour, k); await w.get_tree().process_frame; var want: Dictionary = Heaven.full(k); var e: Environment = w.env; var here := "%s lúc %d giờ" % [k, int(hour)]
			if absf(Air.wind - want.wind) > 0.01 or absf(Air.rain - want.air.get("rain", 0.0)) > 0.01: fail("gió hoặc mưa không khớp: " + here)
			for a in want.air: if s.air.has(a) and (not s.air[a][0].visible or s.air[a][0].amount_ratio < want.air[a] - 0.01): fail("không thấy %s rơi: %s" % [a, here])
			for a in s.air: if want.air.get(a, 0.0) == 0.0 and s.air[a][0].visible and not w.B.air.has(a): fail("vẫn còn %s: %s" % [a, here])
			if not is_finite(w.sun.light_energy) or w.sun.light_energy + e.ambient_light_energy < 0.35: fail("quá tối: %s (%.2f)" % [here, w.sun.light_energy + e.ambient_light_energy])
			var ears: Dictionary = Sound.me._airs(); var rain := 0.0; for a in ["mua", "mua-to", "mua-la"]: rain = maxf(rain, ears.get("canh-" + a, 0.0))
			if want.air.get("rain", 0.0) > 0.1 and rain < 0.12: fail("mưa mà không nghe mưa: " + here)
			if want.air.get("rain", 0.0) == 0.0 and rain > 0.0: fail("không mưa mà nghe mưa: " + here)
			if want.wind > 2.0 and maxf(ears.get("canh-gio-hu", 0.0), ears.get("canh-gio", 0.0)) < 0.35: fail("gió lớn mà không nghe gió: " + here)
			if hour > 6.0: day = ears
			else: night = ears
		seen.append([k, snappedf(apart(day, night), 0.01)])
		if Heaven.KINDS[k].get("bolts", 0.0) > 0:
			Sound.asked = {}; s.still = false; s.next_bolt = 0.0; s._lightning(0.02); s.still = true; for i in 130: await w.get_tree().process_frame
			if not Sound.asked.has("sam"): fail("chớp mà không có sấm: " + k)
	h.body.skel.skeleton_updated.connect(_look); o.troi = seen; s.set_now(12.0, "quang"); s.now.wind = 0.4; s.apply(); await _swings(60); var calm: Array = await _swings(60); s.now.wind = 2.6; s.apply(); await _swings(40); var gale: Array = await _swings(60); var most := 0.0
	for i in calm.size():
		if not gale[i].is_finite(): fail("vải trên người hỏng số")
		else: most = maxf(most, calm[i].distance_to(gale[i]))
	o.vai_bay = snappedf(most, 0.001); if most < 0.02: fail("gió lớn mà vải trên người không động")
	if most > 1.5: fail("vải trên người bị kéo xa %.1f m" % most)
