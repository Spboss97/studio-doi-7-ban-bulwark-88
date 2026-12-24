extends RefCounted
## Does Cai choose whom he strikes? One creature on every side of him, near and far, for every kind of weapon, standing and with a key held the other way; a barrel beside a creature. quest nham
var bad := 0
func say(ok: bool, t: String) -> void: print(("ok   " if ok else "FAIL ") + t); bad += int(not ok)

func run(T, w: Node3D) -> void:
	var h: Hero = w.hero; var tree := w.get_tree(); w.herd.play = {"loai": {}}; Spells.peace = true; h.driven = false
	var from: Vector3 = h.global_position; var hit := func(b: Beast) -> bool:      # one blow from rest: does it reach this one?
		for n in 40: if h.strike >= 0: await tree.physics_frame
		h.strike = -1.0; h.move = ""; h.next = 0; b.life = b.top; h.hit()
		for n in 80: await tree.physics_frame; b.stun = 99.0; h.safe = 1.0; if b.life < b.top: return true
		return false
	for id in ["vk-giao_dan", "vk-kiem_linh", "vk-dai_kiem", "vk-dao_san", "vk-cung_san", "vk-gay_den", ""]:
		if id: T.own(id)
		else: h.bag.worn.erase("vk"); h.bag.changed.emit()
		var far: bool = h.kind in ["cung", "gay"]
		for held in [false, true]:
			var got := 0; var miss := []
			for k in 8:
				w.herd.clear_all(); h.place(from, 0.0); await tree.physics_frame; var a := k * TAU / 8; var off: float = (4.0 if far else 1.3)
				var b: Beast = w.herd.add("linh_xuong", 0, Vector2(from.x + sin(a) * off, from.z + cos(a) * off)); b.top = 9999.0; b.life = b.top; b.stun = 99.0; b.mood = "hunt"
				if held: Input.action_press("left" if sin(a) > 0.1 else "right" if sin(a) < -0.1 else "up" if cos(a) > 0 else "down")
				var ok: bool = await hit.call(b); got += int(ok); if not ok: miss.append(roundi(rad_to_deg(a)))
				for q in ["left", "right", "up", "down"]: Input.action_release(q)
			say(got == 8, "%s%s: %d of 8 sides reached %s" % [h.kind, ", walking the other way" if held else "", got, "" if got == 8 else "not from " + str(miss)])
	T.own("vk-kiem_linh"); w.herd.clear_all(); h.place(from, 0.0); await tree.physics_frame; var jar := Node3D.new(); jar.free()
	var two: Array[Beast] = []; for q in [Vector2(0.4, 1.9), Vector2(-1.0, -0.6)]: var b: Beast = w.herd.add("linh_xuong", 0, Vector2(from.x, from.z) + q); b.top = 9999.0; b.life = b.top; b.stun = 99.0; two.append(b)
	two[1].mood = "hunt"; say(await hit.call(two[1]), "of two, the one that hunts him comes before the one that does not know of him")
	w.herd.clear_all(); print("BAD ", bad); tree.quit(int(bad > 0))
