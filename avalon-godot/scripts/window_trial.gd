class_name WindowTrial
extends RefCounted
## Every window of the game opened and shut as a player does it: with a real click of the mouse on its Close, with its own key and with Esc. quest cua
var w: Node3D; var bad := 0

func say(ok: bool, t: String) -> void: print(("ok   " if ok else "FAIL ") + t); bad += int(not ok)
func wait(n := 6) -> void: for i in n: await w.get_tree().process_frame

func key(k: int) -> void:      # pressed as a frame begins, as a real one is
	await wait(1); var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e); await wait(); var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await wait()
func click(at: Vector2) -> void:
	var m := InputEventMouseMotion.new(); m.position = at; m.global_position = at; w.get_viewport().push_input(m, true); await wait(2)
	for on in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = on; e.position = at; e.global_position = at; e.button_mask = MOUSE_BUTTON_MASK_LEFT if on else 0; w.get_viewport().push_input(e, true); await wait(2)
	await wait()

func _close(n: Node) -> Button:      # its Close button
	for b: Button in n.find_children("*", "Button", true, false): if b.is_visible_in_tree() and (b.text.begins_with("Đóng") or b.text.begins_with("Close")): return b
	return null

func run(w_: Node3D) -> void:
	w = w_; var s: Adventure = w.story; var h: Hero = w.hero; Spells.peace = true; await wait(30); h.busy = false
	var wins := [["bag", s.pack, func(): s.pack.open(), KEY_I], ["party", s.party, func(): s.party.open(), KEY_P], ["nest", s.brood, func(): s.brood.open(), KEY_O], ["anvil", s.trade.ui, func(): s.trade.ui.open("ren"), KEY_F], ["kettle", s.trade.ui, func(): s.trade.ui.open("thuoc"), KEY_F], ["shop", s.shop, func(): s.shop.open({"name": "Thử", "shop": "giap"}, "tran-2"), KEY_F], ["map", s.chart.book, func(): s.chart.open(), KEY_M], ["settings", s.settings, func(): s.settings.open(), KEY_F10], ["quests", null, func(): w.errand.journal(), KEY_N]]
	for q in wins:
		var up := func() -> bool: return (q[1].visible if q[1] else w.errand.leaf != null) or h.busy or w.get_tree().paused
		for how in ["mouse", "own key", "Esc"]:
			q[2].call(); await wait(); if not up.call(): say(false, "%s does not open" % q[0]); break
			if how == "mouse":
				var b := _close(q[1] if q[1] else w.errand.leaf); if b == null: say(false, "%s has no Close to click" % q[0]); w.get_tree().paused = false; await key(KEY_ESCAPE); continue
				var r := b.get_global_rect(); var hit := 0
				for p in [Vector2(0.5, 0.5), Vector2(0.1, 0.85), Vector2(0.9, 0.85), Vector2(0.5, 0.15)]:
					if not up.call(): q[2].call(); await wait()
					await click(r.position + r.size * p); hit += int(not up.call())
				say(hit == 4, "%s: a click on Close shuts it, %d of 4 places on the button" % [q[0], hit])
				if up.call(): await key(KEY_ESCAPE)
			else: await key(q[3] if how == "own key" else KEY_ESCAPE); say(not up.call() and w.is_inside_tree(), "%s: %s shuts it" % [q[0], how])
			if not w.is_inside_tree(): print("BAD ", bad + 1); return
			if up.call(): await key(KEY_ESCAPE)
	await key(KEY_I); say(s.pack.visible, "I opens the bag"); await key(KEY_I); say(not s.pack.visible and not w.get_tree().paused and not h.busy, "I shuts it again, and the game goes on")
	print("BAD ", bad); w.get_tree().quit(int(bad > 0))
