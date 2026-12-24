class_name Mover
extends Node
## Moves the bones, the cloth and the hair of one body beside the game: every skeleton is a group of its own, and the groups are shared out among all the cores of the machine (Actor.steady).
## The game waits until all are done, so nothing is seen a picture later than before. In here nothing may touch what lies outside this skeleton.
var tree: AnimationTree; var skel: Skeleton3D; var owed := 0.0
func _process(_dt: float) -> void:
	if owed > 0.0: var t := owed; owed = 0.0; tree.advance(t); skel.advance(t)
