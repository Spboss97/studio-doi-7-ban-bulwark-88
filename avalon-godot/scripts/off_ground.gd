class_name OffGround
extends Node
## What he holds never goes into the ground: when he falls, gets up or sits down, a long blade turns about his fist until it lies on the floor, and an upright shaft slides up through his hand. A child of the thing; who: he who holds it.
const SOFT := 0.012
static var known := {}      # the outermost points of a thing, by its name
var who: Actor; var thing: Node3D; var pts: PackedVector3Array; var base: Transform3D; var off := false

func of(a: Actor, t: Thing) -> OffGround:
	who = a; thing = t; name = "OffGround"; process_priority = 60
	if not known.has(t.id): known[t.id] = t.look.mesh.create_convex_shape(true, true).points
	pts = known[t.id]; return self

func _process(_dt: float) -> void:
	var hold := thing.get_parent() as Node3D
	if hold == null or not thing.is_visible_in_tree(): return
	if not off: base = thing.transform
	var floor_ := who.global_position.y + SOFT; var x := hold.global_transform * base; var low := _low(x)
	if low.y >= floor_:
		if off: thing.transform = base; off = false
		return
	off = true; var shaft := x.basis.y.normalized()
	for k in 5:
		low = _low(x); var d := floor_ - low.y
		if d <= 0.001: break
		var arm := low - x.origin; var flat := Vector3(arm.x, 0, arm.z)
		if absf(shaft.y) > 0.8 or flat.length() < 0.40: x.origin += (shaft * (d / shaft.y)) if absf(shaft.y) > 0.8 else Vector3.UP * d
		else: x.basis = Basis(flat.normalized().cross(Vector3.UP), minf(asin(minf(d / arm.length(), 1.0)) * 1.05, 0.5)) * x.basis
	thing.transform = hold.global_transform.affine_inverse() * x

func _low(x: Transform3D) -> Vector3:
	var best := Vector3(0, INF, 0)
	for p in pts:
		var q := x * p
		if q.y < best.y: best = q
	return best
