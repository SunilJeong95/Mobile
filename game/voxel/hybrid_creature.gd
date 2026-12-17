class_name HybridCreature
extends Creature
## A creature whose body was shaped by an image-to-3D model (voxel/bases/*.json, see tools/voxel/make_base.py).
## Colours, pattern, face, headwear and held item still come from the seed.

const ROLES := ".FSBPIDCHW"
## Head centre, head radii, eye spacing, eye height from the centre, small eyes, held item, snout (nose height, 0 = none).
const BASES: Dictionary = {
	"dog": [Vector3(0, 41, 6), Vector3(15, 14, 13), 9, -2.0, false, Vector3(0, 5, 19.5), 34.0],
	"frog": [Vector3(0, 37, 8), Vector3(21, 9, 14), 16, 4.5, false, Vector3(0, 6, 19.5), 0.0],
	"deer": [Vector3(0, 36, 2), Vector3(11.5, 10.5, 9), 6, -2.0, true, Vector3(2.5, 14.5, 12.5), 30.5],
}

var _solid: Dictionary[Vector3i, bool] = {}
var _shade: Dictionary[Vector3i, float] = {}


static func has_base(name: String) -> bool:
	return BASES.has(name)


func build() -> ArrayMesh:
	var base: Array = BASES[species]
	_c = base[0]
	_head = base[1]
	_hold = base[5]
	_form = _form.duplicate()
	_form[3] = float(base[2])
	_form[4] = base[3]
	if species == "frog":
		# Caps would hide the eyes, which sit on top of the head.
		hat = {"moss": "sprout", "mushroom": "flower", "acorn": "crown", "snow": "cloud"}.get(hat, hat)
	_load_body()
	_pattern()
	# Light and dark cubes on the front, as painted by the model.
	for p: Vector3i in _shade:
		var c := _g.cells[p]
		_g.cells[p] = Color(c.r * _shade[p], c.g * _shade[p], c.b * _shade[p])
	_draw_face(base)
	if hat not in ["moss", "mushroom", "acorn", "snow"]:
		# Small things rest on the real top of the head, not on the rounded one.
		var top := int(_c.y + _head.y) + 4
		while top > int(_c.y) and not _solid.has(Vector3i(0, top, int(_c.z))):
			top -= 1
		_head.y = top + 1 - _c.y
	_headwear()
	_held()
	return _g.build(true)


func _load_body() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://voxel/bases/%s.json" % species))
	var size := Vector3i(data.size[0], data.size[1], data.size[2])
	var count := size.x * size.y * size.z
	var roles := Marshalls.base64_to_raw(data.roles).decompress(count, FileAccess.COMPRESSION_DEFLATE)
	var shade := Marshalls.base64_to_raw(data.shade).decompress(count, FileAccess.COMPRESSION_DEFLATE)
	var colors := {"F": _fur, "S": _second, "B": _belly, "P": PINK, "I": PINK, "D": DARK,
		"C": Color(["d8434a", "3f8fd0", "f0b030", "58a860"][_rng.randi() % 4]), "H": Color("a9794a"), "W": Color("fdfaf2")}
	var i := 0
	for x in size.x:
		for y in size.y:
			for z in size.z:
				if roles[i]:
					var p := Vector3i(x - size.x / 2, y, z - size.z / 2)
					_g.cells[p] = colors[ROLES[roles[i]]]
					_solid[p] = true
					if shade[i] != 100:
						_shade[p] = shade[i] / 100.0
				i += 1


## Hats follow the real head: anything touching it counts as just outside the skull.
func _skull(p: Vector3, _grow: float) -> bool:
	var cell := Vector3i(p.floor())
	if absf(p.x) > _head.x or p.y > _c.y + _head.y + 2.0:
		return false
	for n: Vector3i in [Vector3i.ZERO, Vector3i.LEFT, Vector3i.RIGHT, Vector3i.DOWN, Vector3i.FORWARD, Vector3i.BACK]:
		if _solid.has(cell + n):
			return true
	return false


func _draw_face(base: Array) -> void:
	var side_eye := float(base[2])
	var y := _c.y + float(base[3])
	var art := eyes
	if species == "frog" and eyes not in ["sleepy", "happy"]:
		art = "owl"
	elif base[4]:
		art = SMALL_EYES.get(eyes, eyes) if eyes not in ["round", "sparkle"] else "round"
	for side: int in [-1, 1]:
		var cheek := Vector2(12, -6) if species == "dog" else Vector2(18.5, 31.5 - y) if species == "frog" else Vector2(8, -5)
		_stamp([".pppp.", "pppppp", ".pppp."] if not base[4] else ["pppp", "pppp"], side * cheek.x, y + cheek.y)
		_stamp(EYE_ART[art], side * side_eye, y)
	var nose: float = base[6]
	if nose > 0.0:
		_stamp(["######", "######", ".####."] if species == "dog" else ["####", "####", ".##."], 0, nose)
		_stamp(MOUTHS[[0, 2, 3][_rng.randi() % 3]], 0, nose - 4.0)
