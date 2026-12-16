class_name MosBaby
extends Node3D
## 모스 (baby) as real cubes: separate parts on pivots, animated in code.
## One unit is one cube. The feet rest on y = 0 and the face looks toward +z.

const FUR := Color("dbac74")
const FUR_LIGHT := Color("e8c08c")
const CREAM := Color("fff3d8")
const PINK := Color("f7a1a1")
const PAD := Color("e89a94")
const DARK := Color("2b1b14")
const MOSS := Color("7cc850")
const MOSS_DARK := Color("4f9e36")
const WHITE := Color("ffffff")

enum Face { OPEN, CLOSED, HAPPY }

var hop_time := -1.0

var _material: ShaderMaterial
var _root := Node3D.new()
var _head := Node3D.new()
var _sprout := Node3D.new()
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _body: MeshInstance3D
var _faces: Dictionary[Face, MeshInstance3D] = {}
var _time := 0.0


func _ready() -> void:
	_material = ShaderMaterial.new()
	_material.shader = load("res://voxel/voxel.gdshader")
	add_child(_root)
	_body = _part(_root, _make_body(), Vector3(0, 10, 0))
	_root.add_child(_head)
	_head.position = Vector3(0, 18, 0)
	for face: Face in Face.values():
		_faces[face] = _part(_head, _make_head(face), Vector3(0, 13, 1))
	_head.add_child(_sprout)
	_sprout.position = Vector3(0, 32, 0)
	_part(_sprout, _make_sprout(), Vector3.ZERO)
	for side: int in [-1, 1]:
		var arm := Node3D.new()
		arm.position = Vector3(side * 8.5, 16, 3)
		_root.add_child(arm)
		_part(arm, _make_arm(side), Vector3.ZERO)
		_arms.append(arm)
		var leg := Node3D.new()
		leg.position = Vector3(side * 9, 6, 3)
		_root.add_child(leg)
		_part(leg, _make_leg(), Vector3.ZERO)
		_legs.append(leg)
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
	_head.position.y = 18.0 + 0.35 * breath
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
			arm_lift = 1.9 * sin(air * PI)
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


func _make_head(face: Face) -> VoxelGrid:
	var g := VoxelGrid.new()
	var r := Vector3(18.0, 14.0, 13.5)
	for side: int in [-1, 1]:
		g.ellipsoid(Vector3(side * 17.0, 10.5, -2.0), Vector3(7.2, 7.2, 3.6), FUR)
		# Hollow the front of the ear and line it with pink.
		for p: Vector3i in g.cells.keys():
			var c := VoxelGrid.center(p)
			if signf(c.x) == side and _oval(c, side * 17.0, 10.0, 4.4, 4.6):
				if c.z > 0.0:
					g.cells.erase(p)
				elif c.z > -1.0:
					g.cells[p] = PINK
	g.ellipsoid(Vector3.ZERO, r, FUR, 2.3)
	# Cheeks and eyes are painted through the front half, so every step of the curve is covered.
	for side: int in [-1, 1]:
		g.paint(PINK, func(p: Vector3) -> bool:
			return p.z > 6.0 and _oval(p, side * 12.5, -6.0, 2.8, 2.1))
		g.paint(DARK, func(p: Vector3) -> bool:
			if p.z < 0.0:
				return false
			var dx := absf(p.x - side * 8.0)
			match face:
				Face.OPEN:
					return _oval(p, side * 8.0, -0.5, 3.2, 4.2)
				Face.CLOSED:
					return dx < 3.0 and absf(p.y - (-2.5 if dx < 2.0 else -1.5)) < 0.4
			return dx < 4.0 and absf(p.y - (0.5 - floorf(dx))) < 1.0)
		if face == Face.OPEN:
			g.paint(WHITE, func(p: Vector3) -> bool:
				var x := p.x - side * 8.0
				return p.z > 0.0 and ((x > -2.0 and x < 0.0 and p.y > 0.0 and p.y < 2.0)
					or (x > 1.0 and x < 2.0 and p.y > -3.0 and p.y < -2.0)))
	g.ellipsoid(Vector3(0, -7.5, 8.5), Vector3(7.4, 5.0, 7.2), CREAM, 2.3)
	# Nose and mouth sit on the front of the muzzle.
	g.paint(DARK, func(p: Vector3) -> bool:
		if p.z < 12.0:
			return false
		var x := absf(p.x)
		return (x < 1.0 and p.y > -8.0 and p.y < -6.0) or (x > 1.0 and x < 3.0 and p.y > -9.0 and p.y < -8.0))
	if face == Face.HAPPY:
		g.paint(Color("e8746c"), func(p: Vector3) -> bool:
			return p.z > 12.0 and absf(p.x) < 1.0 and p.y > -10.0 and p.y < -8.0)
	g.ellipsoid(Vector3(0, -4.5, 15.0), Vector3(2.4, 1.6, 1.6), DARK, 2.5)
	# Moss cap: a shell one cube larger than the skull plus a dome, with an uneven lower edge.
	var shell := Vector3(19.0, 15.4, 14.8)
	var dome := Vector3(17.5, 19.0, 15.0)
	g.fill(Vector3i(-20, 4, -16), Vector3i(19, 20, 15), MOSS, func(p: Vector3) -> bool:
		var q := (p / shell).abs()
		var rim := 6.5 + 1.0 * sin(atan2(p.z, absf(p.x)) * 6.0)
		var in_shell := pow(q.x, 2.3) + pow(q.y, 2.3) + pow(q.z, 2.3) <= 1.0
		return p.y > rim and absf(p.x) < 15.5 and (in_shell or (p / dome).length() <= 1.0))
	g.paint(MOSS_DARK, func(p: Vector3) -> bool:
		var rim := 6.5 + 1.0 * sin(atan2(p.z, absf(p.x)) * 6.0)
		var q := (p / r).abs()
		return p.y < rim + 1.5 and p.y > rim and absf(p.x) < 15.5 \
			and pow(q.x, 2.3) + pow(q.y, 2.3) + pow(q.z, 2.3) > 1.0)
	return g


func _make_sprout() -> VoxelGrid:
	var g := VoxelGrid.new()
	g.fill(Vector3i(-1, -1, -1), Vector3i(0, 4, 0), MOSS_DARK, func(_p: Vector3) -> bool: return true)
	g.ellipsoid(Vector3(4.5, 6.5, 0), Vector3(4.4, 2.3, 2.6), MOSS, 2.0, Basis(Vector3.BACK, 0.45))
	g.ellipsoid(Vector3(-3.0, 5.5, 0), Vector3(2.8, 1.6, 2.0), MOSS, 2.0, Basis(Vector3.BACK, -0.45))
	return g


func _make_body() -> VoxelGrid:
	var g := VoxelGrid.new()
	g.ellipsoid(Vector3.ZERO, Vector3(11.0, 10.4, 8.6), FUR, 2.3)
	g.paint(CREAM, func(p: Vector3) -> bool: return p.z > 0.0 and _oval(p, 0.0, -1.0, 6.6, 7.6))
	g.ellipsoid(Vector3(0, -5.0, -9.0), Vector3(3.2, 3.2, 3.0), FUR_LIGHT)
	return g


func _make_arm(side: int) -> VoxelGrid:
	var g := VoxelGrid.new()
	g.ellipsoid(Vector3(side * 2.0, -5.0, 2.0), Vector3(3.8, 7.0, 4.0), FUR, 2.2,
		Basis(Vector3.BACK, side * 0.22))
	return g


func _make_leg() -> VoxelGrid:
	var g := VoxelGrid.new()
	g.ellipsoid(Vector3(0, -0.5, 4.0), Vector3(5.5, 5.5, 7.5), FUR, 2.4)
	g.paint(PAD, func(p: Vector3) -> bool: return p.z > 8.0 and _oval(p, 0.0, -1.2, 3.2, 2.9))
	return g
