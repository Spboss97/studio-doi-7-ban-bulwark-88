class_name Body
extends Resource
## What the sculptor made of one character: its bones, its skin, its moves, and what hangs loose on it.
@export var bones := PackedStringArray()
@export var parents := PackedInt32Array()
@export var offsets := PackedVector3Array()
@export var mesh: Mesh
@export var moves: AnimationLibrary
@export var springs: Array = []
@export var shields: Array = []
@export var meta: Dictionary = {}
