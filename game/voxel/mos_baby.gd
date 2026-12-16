class_name MosBaby
extends Node3D
## 모스 (baby) as real cubes: separate parts on pivots, animated in code.
## One unit is one cube. The feet rest on y = 0 and the face looks toward +z.

const FUR := Color("cf9350")
const FUR_SHADE := Color("b0763c")
const FUR_LIGHT := Color("e8c08c")
const CREAM := Color("fff6e0")
const PINK := Color("ff9fa6")
const PAD := Color("ffaba8")
const DARK := Color("1f120e")
const MOSS := Color("6fbe44")
const MOSS_DARK := Color("3f8c2e")
const WHITE := Color("ffffff")
const PETAL := Color("ff86a8")
const YELLOW := Color("ffd04a")

enum Face { OPEN, CLOSED, HAPPY }

const HEAD_Y := 16.0

var hop_time := -1.0

var _material: ShaderMaterial
var _root := Node3D.new()
var _head := Node3D.new()
var _sprout := Node3D.new()
var _flower := Node3D.new()
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _body: MeshInstance3D
var _faces: Dictionary[Face, MeshInstance3D] = {}
var _time := 0.0


func _ready() -> void:
	_material = ShaderMaterial.new()
	_material.shader = load("res://voxel/voxel.gdshader")
	add_child(_root)
	_body = _part(_root, _make_body(), Vector3(0, 8.5, 0))
	_root.add_child(_head)
	_head.position = Vector3(0, HEAD_Y, 0)
	for face: Face in Face.values():
		_faces[face] = _part(_head, _make_head(face), Vector3(0, 13, 1))
	_head.add_child(_sprout)
	_sprout.position = Vector3(0, 31, 0)
	_part(_sprout, _make_sprout(), Vector3.ZERO)
	for side: int in [-1, 1]:
		var arm := Node3D.new()
		arm.position = Vector3(side * 9.0, 14, 3)
		_root.add_child(arm)
		_part(arm, _make_arm(side), Vector3.ZERO)
		_arms.append(arm)
		var leg := Node3D.new()
		leg.position = Vector3(side * 9.5, 6, 2)
		_root.add_child(leg)
		_part(leg, _make_leg(side), Vector3.ZERO)
		_legs.append(leg)
	_flower.position = Vector3(0, 12.5, 12.5)
	_root.add_child(_flower)
	_part(_flower, _make_flower(), Vector3.ZERO)
	_show_face(Face.OPEN)


func hop() -> void:
	if hop_time < 0.0:
		hop_time = 0.0


func triangle_count() -> int:
	var total := 0
	for node: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if node.is_visible_in_tree():
			total += (node.mesh as ArrayMesh).surface_get_array_index_len(0) / 3
	return total


func _process(delta: float) -> void:
	_time += delta
	var breath := sin(_time * TAU / 2.4)
	_body.scale = Vector3(1.0 + 0.012 * breath, 1.0 + 0.02 * breath, 1.0 + 0.012 * breath)
	_head.position.y = HEAD_Y + 0.35 * breath
	_head.rotation = Vector3(0.02 * breath, 0.0, 0.05 * sin(_time * TAU / 4.8))
	_sprout.rotation = Vector3(0.0, 0.0, 0.12 * sin(_time * TAU / 2.4 - 0.9))
	var arm_lift := 0.04 * breath
	var leg_kick := 0.0
	_root.position.y = 0.0
	_root.scale = Vector3.ONE
	var face := Face.CLOSED if fmod(_time, 2.8) > 2.66 else Face.OPEN

	if hop_time >= 0.0:
		hop_time += delta
		face = Face.HAPPY
		# Two hops: crouch, fly, land.
		var t := fmod(hop_time, 0.6) / 0.6
		if t < 0.2:
			_squash(1.0 - 0.14 * sin(t / 0.2 * PI * 0.5))
		elif t < 0.8:
			var air := (t - 0.2) / 0.6
			_root.position.y = 9.0 * 4.0 * air * (1.0 - air)
			_squash(1.0 + 0.06 * sin(air * PI))
			arm_lift = 0.5 * sin(air * PI)
			leg_kick = 0.35 * sin(air * PI)
			_sprout.rotation.z += 0.35 * sin(air * TAU)
		else:
			_squash(1.0 - 0.14 * sin((1.0 - t) / 0.2 * PI))
		if hop_time >= 1.2:
			hop_time = -1.0
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(0.0, 0.0, side * arm_lift)
		_legs[i].rotation = Vector3(-leg_kick, 0.0, 0.0)
	# The flower stays between the paws and rises a little with them.
	_flower.position.y = 12.5 + 0.25 * breath + 1.5 * arm_lift
	_flower.rotation.z = 0.06 * sin(_time * TAU / 2.4 - 0.5)
	_show_face(face)


func _squash(height: float) -> void:
	var wide := 1.0 / sqrt(height)
	_root.scale = Vector3(wide, height, wide)


func _show_face(face: Face) -> void:
	for key in _faces:
		_faces[key].visible = key == face


func _part(parent: Node3D, grid: VoxelGrid, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = grid.build()
	node.material_override = _material
	node.position = at
	parent.add_child(node)
	return node


static func _oval(p: Vector3, x: float, y: float, rx: float, ry: float) -> bool:
	return pow((p.x - x) / rx, 2.0) + pow((p.y - y) / ry, 2.0) <= 1.0


func _skull(p: Vector3, grow: float) -> bool:
	# Wider toward the jaw: the low, full cheeks are what makes the face read as a baby's.
	var wide := 18.0 + 1.6 * smoothstep(5.0, -6.0, p.y)
	var q := (p / (Vector3(wide, 13.5, 13.5) + Vector3.ONE * grow)).abs()
	return pow(q.x, 2.35) + pow(q.y, 2.35) + pow(q.z, 2.2) <= 1.0


func _make_head(face: Face) -> VoxelGrid:
	var g := VoxelGrid.new()
	for side: int in [-1, 1]:
		g.ellipsoid(Vector3(side * 17.0, 10.5, -1.0), Vector3(7.6, 7.6, 4.8), FUR)
		# Hollow the front of the ear and line it with pink.
		for p: Vector3i in g.cells.keys():
			var c := VoxelGrid.center(p)
			if signf(c.x) == side and _oval(c, side * 17.0, 9.5, 3.7, 4.4):
				if c.z > 1.0:
					g.cells.erase(p)
				elif c.z > 0.0:
					g.cells[p] = PINK
	g.fill(Vector3i(-21, -15, -15), Vector3i(20, 14, 14), FUR, func(p: Vector3) -> bool: return _skull(p, 0.0))
	# Muzzle: low, wide and nearly flush with the face.
	g.ellipsoid(Vector3(0, -8.5, 8.5), Vector3(9.0, 4.6, 6.6), CREAM, 2.3)
	g.ellipsoid(Vector3(0, -5.5, 8.5), Vector3(4.6, 4.2, 6.2), CREAM, 2.2)
	# Cheeks and eyes are painted through the front half, so every step of the curve is covered.
	for side: int in [-1, 1]:
		g.paint(PINK, func(p: Vector3) -> bool:
			return p.z > 5.0 and _oval(p, side * 13.5, -6.5, 3.7, 2.6))
		g.paint(DARK, func(p: Vector3) -> bool:
			if p.z < 4.0:
				return false
			var dx := absf(p.x - side * 9.0)
			match face:
				Face.OPEN:
					return _oval(p, side * 9.0, -1.0, 3.6, 4.2)
				Face.CLOSED:
					return dx < 4.0 and absf(p.y - (-3.5 if dx < 2.0 else -2.5)) < 0.6
			return dx < 4.0 and absf(p.y - (-0.5 if dx < 2.0 else -1.5 if dx < 3.0 else -2.5)) < 0.6)
		if face == Face.OPEN:
			g.paint(WHITE, func(p: Vector3) -> bool:
				var x := p.x - side * 9.0
				return p.z > 4.0 and ((x > -2.0 and x < 1.0 and p.y > -1.0 and p.y < 2.0)
					or (x > 1.0 and x < 2.0 and p.y > -3.0 and p.y < -2.0)))
	# A small smile under a small nose.
	g.paint(DARK, func(p: Vector3) -> bool:
		if p.z < 11.0:
			return false
		var x := absf(p.x)
		return (x < 2.0 and p.y > -10.0 and p.y < -9.0) or (x > 2.0 and x < 3.0 and p.y > -9.0 and p.y < -8.0))
	if face == Face.HAPPY:
		g.paint(Color("f0736f"), func(p: Vector3) -> bool:
			return p.z > 10.0 and absf(p.x) < 1.0 and p.y > -11.0 and p.y < -9.0)
	g.ellipsoid(Vector3(0, -5.0, 14.5), Vector3(2.6, 1.6, 1.8), DARK, 2.5)
	# Moss cap: a shell one cube larger than the skull plus a dome, with an uneven lower edge.
	var dome := Vector3(17.5, 18.0, 15.0)
	var capped := func(p: Vector3) -> bool:
		var rim := 5.5 + 1.0 * sin(atan2(p.z, absf(p.x)) * 6.0)
		return p.y > rim and absf(p.x) < 15.5 and (_skull(p, 1.1) or (p / dome).length() <= 1.0)
	g.fill(Vector3i(-20, 3, -17), Vector3i(19, 20, 16), MOSS, capped)
	g.paint(MOSS_DARK, func(p: Vector3) -> bool:
		return capped.call(p) and not capped.call(p + Vector3.DOWN * 1.5) and not _skull(p, 0.0))
	return g


func _make_sprout() -> VoxelGrid:
	var g := VoxelGrid.new()
	g.fill(Vector3i(-1, -1, -1), Vector3i(0, 3, 0), MOSS_DARK, func(_p: Vector3) -> bool: return true)
	g.ellipsoid(Vector3(3.8, 4.8, 0), Vector3(3.8, 2.0, 2.4), MOSS, 2.0, Basis(Vector3.BACK, 0.45))
	g.ellipsoid(Vector3(-2.6, 4.0, 0), Vector3(2.4, 1.5, 1.8), MOSS, 2.0, Basis(Vector3.BACK, -0.45))
	return g


func _make_body() -> VoxelGrid:
	var g := VoxelGrid.new()
	g.ellipsoid(Vector3.ZERO, Vector3(12.0, 9.0, 9.0), FUR, 2.3)
	# Painted shade under the chin and behind the arms separates the parts in soft light.
	g.paint(FUR_SHADE, func(p: Vector3) -> bool: return p.z > -2.0 or p.y > 6.0)
	g.paint(CREAM, func(p: Vector3) -> bool: return p.z > 0.0 and _oval(p, 0.0, -2.0, 7.4, 6.6))
	g.ellipsoid(Vector3(0, -3.5, -9.5), Vector3(3.6, 3.6, 3.2), FUR_LIGHT)
	return g


func _make_arm(side: int) -> VoxelGrid:
	var g := VoxelGrid.new()
	# Stubby arms curve in to hold the flower.
	g.ellipsoid(Vector3(side * 1.0, -2.5, 2.0), Vector3(4.4, 5.0, 4.6), FUR, 2.2)
	g.ellipsoid(Vector3(side * -2.6, -3.0, 6.5), Vector3(4.2, 3.3, 3.4), FUR, 2.2)
	g.paint(FUR_SHADE, func(p: Vector3) -> bool: return p.y < -5.0)
	return g


func _make_leg(side: int) -> VoxelGrid:
	var g := VoxelGrid.new()
	# Big feet, toes out.
	var turn := Basis(Vector3.UP, side * 0.35)
	g.ellipsoid(turn * Vector3(side * 1.5, 0.0, 5.0), Vector3(6.2, 6.0, 7.0), FUR, 2.4, turn)
	g.paint(PAD, func(p: Vector3) -> bool:
		var q := turn.inverse() * p - Vector3(side * 1.5, 0.0, 5.0)
		if q.z < 3.0:
			return false
		return _oval(q, 0.0, -1.2, 3.3, 2.6) or _oval(q, -2.6, 2.6, 0.9, 0.9) \
			or _oval(q, 0.0, 3.2, 0.9, 0.9) or _oval(q, 2.6, 2.6, 0.9, 0.9))
	return g


func _make_flower() -> VoxelGrid:
	var g := VoxelGrid.new()
	for i in 5:
		var a := TAU * i / 5.0 + PI / 2.0
		g.ellipsoid(Vector3(cos(a) * 2.5, sin(a) * 2.5, 0.5), Vector3(1.8, 1.8, 1.1), PETAL)
	g.fill(Vector3i(-1, -1, 0), Vector3i(0, 0, 1), YELLOW, func(_p: Vector3) -> bool: return true)
	g.fill(Vector3i(-1, -7, 0), Vector3i(0, -4, 0), MOSS_DARK, func(_p: Vector3) -> bool: return true)
	return g