class_name Parts
extends RefCounted
## Where the main thread spends a frame, on the average: the sixty steps of the game, everybody's _process, the bones (all cores), and the drawing with the wait for the card. fps map.json quai=100 phan
class Mark extends Node:
	var to: Callable; var name_ := ""
	func _process(_d: float) -> void: to.call(name_)
	func _physics_process(_d: float) -> void: to.call(name_)
var sum := {}; var last := 0
func _at(n: String) -> void:      # what has passed since the last mark belongs to n
	var t := Time.get_ticks_usec(); sum[n] = sum.get(n, 0) + t - last if last else 0; last = t
func begin(w: Node) -> Parts:
	for q in [["rest", -99999, true, false], ["steps", 99999, true, false], ["rest", -99999, false, false], ["process", 99999, false, false], ["bones", 0, false, true]]:
		var m := Mark.new(); m.name_ = q[0]; m.to = _at; m.set_process(not q[2]); m.set_physics_process(q[2]); m.process_priority = q[1]; m.process_physics_priority = q[1]
		if q[3]: m.process_thread_group = Node.PROCESS_THREAD_GROUP_MAIN_THREAD; m.process_thread_group_order = 9
		w.add_child(m); m.set_process(not q[2]); m.set_physics_process(q[2])
	RenderingServer.frame_pre_draw.connect(_at.bind("deferred")); RenderingServer.frame_post_draw.connect(_at.bind("draw")); return self
func told(frames: int) -> String: return ", ".join(sum.keys().map(func(k): return "%s %.2f" % [k, sum[k] / 1000.0 / frames])) + " ms a frame"
