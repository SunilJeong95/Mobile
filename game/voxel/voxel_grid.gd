class_name VoxelGrid
extends RefCounted
## A sparse set of coloured cubes that turns into one mesh.
## Cube (x, y, z) fills x..x+1, so its centre is x+0.5 and shapes centred on 0 come out symmetric.

const DIRS: Array[Vector3i] = [
	Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 1, 0),
	Vector3i(0, -1, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1),
]
const AO: Array[float] = [0.60, 0.75, 0.90, 1.0]

var cells: Dictionary[Vector3i, Color] = {}


static func center(p: Vector3i) -> Vector3:
	return Vector3(p) + Vector3(0.5, 0.5, 0.5)


## Fills every cube whose centre makes `inside` true.
func fill(lo: Vector3i, hi: Vector3i, color: Color, inside: Callable) -> void:
	for x in range(lo.x, hi.x + 1):
		for y in range(lo.y, hi.y + 1):
			for z in range(lo.z, hi.z + 1):
				var p := Vector3i(x, y, z)
				if inside.call(center(p)):
					cells[p] = color


## `power` 2 is an ellipsoid; higher values are boxier. `basis` tilts the shape.
func ellipsoid(c: Vector3, r: Vector3, color: Color, power := 2.0, basis := Basis.IDENTITY) -> void:
	var m := ceilf(maxf(r.x, maxf(r.y, r.z))) + 1.0
	var inv := basis.inverse()
	fill(Vector3i((c - Vector3.ONE * m).floor()), Vector3i((c + Vector3.ONE * m).ceil()), color,
		func(p: Vector3) -> bool:
			var q := (inv * (p - c)).abs() / r
			return pow(q.x, power) + pow(q.y, power) + pow(q.z, power) <= 1.0)


## Recolours existing cubes only.
func paint(color: Color, where: Callable) -> void:
	for p: Vector3i in cells:
		if where.call(center(p)):
			cells[p] = color


## Directions for the wide shadow: how much of the open side of a face is blocked nearby.
const RAYS: Array[Vector3] = [
	Vector3(0, 0, 1), Vector3(0.7, 0, 0.7), Vector3(-0.7, 0, 0.7), Vector3(0, 0.7, 0.7), Vector3(0, -0.7, 0.7),
	Vector3(0.6, 0.6, 0.5), Vector3(-0.6, 0.6, 0.5), Vector3(0.6, -0.6, 0.5), Vector3(-0.6, -0.6, 0.5),
]


## 0 = open sky, 1 = buried. Looks up to nine cubes away, so chins and arms cast soft shade.
func _blocked(p: Vector3i, n: Vector3i, u: Vector3i, v: Vector3i) -> float:
	var sum := 0.0
	for ray in RAYS:
		var d := Vector3(u) * ray.x + Vector3(v) * ray.y + Vector3(n) * ray.z
		for step: float in [2.0, 4.0, 6.5, 9.0]:
			if cells.has(Vector3i((center(p) + d * step).floor())):
				sum += 1.0 - step * 0.08
				break
	return sum / RAYS.size()


## Light direction for a cube as if the model were smooth: points away from the filled cubes around it.
func _round_normal(p: Vector3i, reach: int) -> Vector3:
	var sum := Vector3.ZERO
	for x in range(-reach, reach + 1):
		for y in range(-reach, reach + 1):
			for z in range(-reach, reach + 1):
				if cells.has(p + Vector3i(x, y, z)):
					sum -= Vector3(x, y, z)
	return sum.normalized()


## `soft` adds the wide shadow and a gentle top-to-bottom tone. It suits models made as one piece.
## `round` > 0 lights every cube as if the surface were smooth (looked up that many cubes away), so stair steps
## stop catching light one by one. The cube shapes stay.
func build(soft := false, round := 0) -> ArrayMesh:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	var top := 1.0
	for p: Vector3i in cells:
		top = maxf(top, p.y)
	for p: Vector3i in cells:
		# A small fixed tint per cube keeps large areas from looking flat.
		var tint := 1.0 + (float(absi(hash(p)) % 1000) / 1000.0 - 0.5) * 0.13
		var base := cells[p]
		var smooth := Vector3.ZERO
		if round > 0 and DIRS.any(func(d: Vector3i) -> bool: return not cells.has(p + d)):
			smooth = _round_normal(p, round)
		for n in DIRS:
			if cells.has(p + n):
				continue
			var u := Vector3i(n.y, n.z, n.x).abs()
			var v := Vector3i(Vector3(n).cross(Vector3(u)))
			var start := verts.size()
			var tone := 1.0
			if soft:
				tone = (1.0 - 0.55 * _blocked(p, n, u, v)) * lerpf(0.9, 1.04, p.y / top)
			var ao := PackedFloat32Array()
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 0)]:
				var su := u * (corner.x * 2 - 1)
				var sv := v * (corner.y * 2 - 1)
				var a := cells.has(p + n + su)
				var b := cells.has(p + n + sv)
				var c := cells.has(p + n + su + sv)
				var level := 0 if a and b else 3 - int(a) - int(b) - int(c)
				ao.append(AO[level])
				# Shadows stay warm, and pure white (eye highlights) is never shaded.
				var shade := 1.0 if base == Color.WHITE else AO[level] * tint * tone
				verts.append(center(p) + Vector3(n + su + sv) * 0.5)
				normals.append(Vector3(n) if smooth == Vector3.ZERO else (smooth * 3.0 + Vector3(n)).normalized())
				uvs.append(Vector2(corner))
				colors.append(Color(base.r * pow(shade, 0.6), base.g * shade, base.b * pow(shade, 1.25)))
			# Split along the brighter diagonal so corner shadows stay even.
			var order := [0, 1, 2, 0, 2, 3] if ao[0] + ao[2] >= ao[1] + ao[3] else [1, 2, 3, 1, 3, 0]
			for i: int in order:
				index.append(start + i)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
