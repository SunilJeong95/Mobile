class_name Creature
extends RefCounted
## Builds one creature from a seed: species parts, colours, pattern, eyes, headwear, held item and proportions.
## The same seed always gives the same creature. Feet rest on y = 0, the face looks toward +z.

const SPECIES: Array[String] = ["bear", "rabbit", "cat", "penguin", "hamster", "fox",
	"dog", "frog", "sheep", "deer", "owl", "dragon"]
const PATTERNS: Array[String] = ["plain", "spots", "stripes", "socks", "patch", "half", "freckles", "dipped"]
## Hand-drawn eyes. # dark, w white, i iris, . untouched. Every row is even, so eyes mirror cleanly.
const EYE_ART: Dictionary = {
	"round": [".####.", "#ww###", "#ww###", "######", "####w#", "#iiii#", ".####."],
	"big": ["..####..", ".######.", "##ww####", "#www####", "#ww#####", "######w#", "##iiii##", ".#iiii#.", "..####.."],
	"tall": [".##.", "#ww#", "#ww#", "####", "####", "#ii#", ".##."],
	"sparkle": [".######.", "##ww####", "#wwww###", "##ww##w#", "########", "#w#iii##", ".#iiii#.", "..####.."],
	"dot": [".##.", "#w##", "####", "####", ".##."],
	"sleepy": ["#......#", "##....##", ".######."],
	"happy": [".######.", "##....##", "#......#"],
	"sleepy_small": ["#....#", ".####."],
	"happy_small": [".####.", "#....#"],
	"owl": ["..######..", ".########.", "##www#####", "#wwww#####", "#www######", "#######ww#", "#######ww#", "##iiiiii##", ".##iiii##.", "..######.."],
}
const EYES: Array[String] = ["round", "big", "tall", "sparkle", "dot", "sleepy", "happy"]
## Small faces use the smaller drawing of the same mood.
const SMALL_EYES: Dictionary = {"big": "round", "sparkle": "round", "round": "dot", "sleepy": "sleepy_small", "happy": "happy_small"}
const MOUTHS: Array = [
	["#....#", ".####."],
	["..##..", "#.##.#", ".#..#."],
	[".####.", ".#pp#.", "..##.."],
	[".##."],
]
const HATS: Array[String] = ["none", "sprout", "moss", "mushroom", "flower", "bow", "star", "snow",
	"acorn", "candle", "cloud", "crown"]
const ITEMS: Array[String] = ["none", "flower", "book", "lantern", "fish", "heart", "leaf", "ball"]
## Fur, second colour (pattern, ears), belly.
const COATS: Array = [
	["cf9350", "8f5a2c", "fff6e0"], ["f2d3a0", "c98d4f", "fffaf0"], ["f1ece2", "b9c3d6", "fdfaf2"],
	["8d8f9e", "565a6e", "f1f1f4"], ["4b4a5c", "8c86b8", "e9e4f2"], ["f29a4b", "a84f24", "fff3e0"],
	["f6b3c0", "d9748c", "fff3f2"], ["9cc7e8", "5687c2", "f3fbff"], ["a8d49a", "5e9c64", "f8fbe6"],
	["c5a8e6", "8662b8", "f8f2ff"], ["f5dc6e", "d09a2e", "fffbe2"], ["7b4b36", "4c2c22", "f2dcc0"],
	["79c9bd", "37877f", "f0fbf6"], ["e87f6f", "a3433c", "ffeee6"],
]
const IRIS: Array[String] = ["1f120e", "8a5226", "2f66a8", "3c8450", "7a4a9c", "b5542f"]
const DARK := Color("1f120e")
const PINK := Color("ff9fa6")
## What makes each species its own shape. Sizes in cubes.
## pose, head centre, head radii, eye spacing, eye height from the head centre, eye scale, natural coats.
const FORMS: Dictionary = {
	"bear": ["sit", Vector3(0, 29, 0), Vector3(18, 13.5, 13.5), 9.0, -1.0, 1.0, [0, 1, 11]],
	"rabbit": ["upright", Vector3(0, 29, 1), Vector3(12.5, 11.5, 11.5), 7.0, 0.5, 0.8, [2, 1, 6]],
	"cat": ["upright", Vector3(0, 28, 1), Vector3(16.5, 11, 11.5), 7.0, 0.0, 0.82, [3, 4, 5]],
	"penguin": ["egg", Vector3(0, 27, 0), Vector3(13, 12.5, 12), 6.0, 0.0, 0.8, [4, 7, 3]],
	"hamster": ["ball", Vector3(0, 19, 0), Vector3(20, 17.5, 16), 8.0, 3.0, 0.8, [1, 5, 0]],
	"fox": ["stand", Vector3(0, 28, 11), Vector3(15.5, 10.5, 10.5), 7.5, 1.0, 0.75, [5, 13, 2]],
	"dog": ["sit", Vector3(0, 30, 1), Vector3(14, 13.5, 12.5), 7.0, 2.0, 0.85, [1, 0, 11]],
	"frog": ["squat", Vector3(0, 16, 1), Vector3(20.5, 9.5, 14), 11.0, 8.5, 1.05, [8, 12, 10]],
	"sheep": ["wool", Vector3(0, 25, 14), Vector3(10, 10, 8), 5.0, 1.0, 0.6, [11, 4, 1]],
	"deer": ["tall", Vector3(0, 41, 11), Vector3(11, 10, 9.5), 6.0, 1.0, 0.62, [0, 11, 1]],
	"owl": ["egg", Vector3(0, 22, 0), Vector3(18, 16, 13), 8.0, 2.0, 1.45, [0, 11, 3]],
	"dragon": ["upright", Vector3(0, 33, 2), Vector3(14, 11, 12), 7.5, 3.0, 0.75, [8, 12, 13]],
}

var species: String
var coat: Array
var pattern: String
var eyes: String
var hat: String
var item: String

var _rng := RandomNumberGenerator.new()
var _noise := FastNoiseLite.new()
var _g := VoxelGrid.new()
var _fur: Color
var _second: Color
var _belly: Color
var _iris: Color
var _head: Vector3
var _ear: float
var _jaw: float
var _form: Array
var _pose: String
var _c: Vector3  ## Centre of the head.
var _hold: Vector3  ## Where a held item sits.


func _init(creature_seed: int, forced_species := "") -> void:
	# Neighbouring seeds give related random streams, so scramble the number first.
	_rng.seed = hash("creature %d" % creature_seed)
	_noise.seed = _rng.randi()
	_noise.frequency = _rng.randf_range(0.07, 0.13)
	species = forced_species if forced_species else _pick(SPECIES)
	_form = FORMS[species]
	_pose = _form[0]
	_c = _form[1]
	# Mostly the colours of the species, sometimes any colour at all.
	coat = COATS[_pick(_form[6])] if _rng.randf() < 0.6 else _pick(COATS)
	pattern = _pick(PATTERNS)
	eyes = _pick(EYES)
	hat = _pick(HATS)
	item = _pick(ITEMS)
	if species == "sheep":
		# Caps sink into the wool, so sheep wear something that sits on top.
		hat = {"moss": "sprout", "mushroom": "flower", "acorn": "crown", "snow": "star"}.get(hat, hat)
	_fur = Color(coat[0])
	_second = Color(coat[1])
	_belly = Color(coat[2])
	_iris = Color(_pick(IRIS))
	_head = _form[2] * Vector3(_rng.randf_range(0.94, 1.06), _rng.randf_range(0.95, 1.05), 1.0)
	_ear = _rng.randf_range(0.85, 1.25)
	_jaw = _rng.randf_range(0.0, 2.0)


func _pick(from: Array) -> Variant:
	return from[_rng.randi() % from.size()]


func build() -> ArrayMesh:
	_body()
	_tail()
	_g.fill(Vector3i(-25, 0, -16), Vector3i(24, 60, 28), _fur, func(p: Vector3) -> bool: return _skull(p, 0.0))
	_ears()
	_pattern()
	_limbs()
	_face()
	_headwear()
	_held()
	return _g.build(true)


func _skull(p: Vector3, grow: float) -> bool:
	var d := p - _c
	var r := _head + Vector3.ONE * grow
	match species:
		"fox": r.x *= lerpf(0.55, 1.05, smoothstep(-_head.y, 1.0, d.y))          # narrow chin
		"cat": r.x *= lerpf(0.8, 1.0, smoothstep(-_head.y, -1.0, d.y))
		"deer", "dragon": r.x *= lerpf(0.75, 1.0, smoothstep(-_head.y, 2.0, d.y))
		"hamster": r.x *= lerpf(0.72, 1.06, smoothstep(_head.y, -5.0, d.y))      # pear: all cheeks
		"penguin": r.x *= lerpf(1.1, 0.95, smoothstep(-_head.y, 4.0, d.y))
		_: r.x += _jaw * smoothstep(5.0, -6.0, d.y)
	var q := (d / r).abs()
	# A high power in z keeps the front of the face flat, so eyes and mouth read clearly.
	return pow(q.x, 2.4) + pow(q.y, 2.4) + pow(q.z, 3.6 if d.z > 0.0 else 2.3) <= 1.0


func _body() -> void:
	var belly := Vector3(7.4, 7.2, 7.0)  # half width, half height, centre height
	_hold = Vector3(0, 11.5, 13.5)
	match _pose:
		"sit":
			_g.ellipsoid(Vector3(0, 9, 0), Vector3(12, 10, 9), _fur, 2.3)
		"upright":
			var wide := 9.5 if species != "dragon" else 11.0
			_g.ellipsoid(Vector3(0, 8, -1), Vector3(wide + 1.5, 8, 9), _fur, 2.3)
			_g.ellipsoid(Vector3(0, 14, 0), Vector3(wide - 2.0, 10, 7), _fur, 2.2)
			belly = Vector3(5.5, 10.0, 12.0)
			_hold = Vector3(0, 13.0, 12.5)
		"egg":
			_g.ellipsoid(Vector3(0, 15, 0), Vector3(14.5 if species == "penguin" else 16.0, 15, 12), _fur, 2.3)
			belly = Vector3(10.0, 13.0, 13.0)
			_hold = Vector3(0, 10.0, 15.5)
		"ball":
			belly = Vector3(11.0, 9.0, 8.0)
			_hold = Vector3(0, 9.0, 17.0)
		"squat":
			_g.ellipsoid(Vector3(0, 8, -3), Vector3(15, 8, 12), _fur, 2.3)
			belly = Vector3(11.0, 6.0, 6.0)
			_hold = Vector3(0, 4.5, 16.5)
		"stand":
			_g.ellipsoid(Vector3(0, 14.5, -3), Vector3(8.5, 7, 13), _fur, 2.3)
			_g.ellipsoid(Vector3(0, 17, 7), Vector3(6.5, 8, 5.5), _belly, 2.0)
			belly = Vector3.ZERO
			_hold = Vector3(0, 16.0, 22.0)
		"tall":
			_g.ellipsoid(Vector3(0, 20, -3), Vector3(7.5, 6.5, 12), _fur, 2.3)
			for i in 10:
				_g.ellipsoid(Vector3(0, 22 + i * 1.6, 5 + i * 0.5), Vector3(4.8, 4, 4.4), _fur)
			_g.paint(_belly, func(p: Vector3) -> bool: return p.z > 7.0 and p.y < 34.0 and absf(p.x) < 3.5)
			belly = Vector3.ZERO
			_hold = Vector3(0, 25.5, 14.5)
		"wool":
			_g.ellipsoid(Vector3(0, 19, -2), Vector3(15, 12, 15), _belly, 2.2)
			for i in 110:
				var d := Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()
				_g.ellipsoid(Vector3(0, 19, -2) + d * Vector3(15, 12, 15), Vector3.ONE * _rng.randf_range(2.8, 4.4), _belly)
			belly = Vector3.ZERO
			_hold = Vector3(0, 13.5, 21.0)
	if belly != Vector3.ZERO and _pose != "ball":
		_g.paint(_belly, func(p: Vector3) -> bool:
			return p.z > 0.0 and Vector2(p.x / belly.x, (p.y - belly.z) / belly.y).length() <= 1.0)
	if species == "dragon":
		_g.paint(_second, func(p: Vector3) -> bool:
			return _g.cells[Vector3i(p.floor())] == _belly and posmod(int(floorf(p.y)), 4) == 0)


func _tail() -> void:
	match species:
		"fox":
			for i in 16:
				var t := i / 15.0
				_g.ellipsoid(Vector3(9.0 * sin(t * 2.4), 15.0 + 20.0 * t, -16.0 - 5.0 * sin(t * PI)),
					Vector3.ONE * (2.4 + 4.6 * sin(minf(t * 1.25, 1.0) * PI * 0.9)), _belly if t > 0.72 else _fur)
		"cat":
			for i in 22:
				var t := i / 21.0
				_g.ellipsoid(Vector3(9.0 + 6.0 * sin(t * PI), 2.5 + 22.0 * t, -8.0), Vector3.ONE * 2.0, _second if t > 0.75 else _fur)
		"dog":
			for i in 8:
				_g.ellipsoid(Vector3(8.0 + i * 1.3, 5.0 + i * 1.5, -8.5), Vector3.ONE * 2.2, _second if i > 4 else _fur)
		"dragon":
			for i in 16:
				var t := i / 15.0
				_g.ellipsoid(Vector3(24.0 * t * t + 6.0 * t, 3.5 + 7.0 * t * t, -9.0 + 6.0 * t), Vector3.ONE * (4.6 - 2.8 * t), _fur)
			_g.ellipsoid(Vector3(31, 13, -3), Vector3(2.5, 3.5, 1.6), _second, 1.3)
			for side: int in [-1, 1]:
				for k in 3:
					_g.ellipsoid(Vector3(side * (9.0 + k * 3.4), 21.0 + k * 1.6, -7.5), Vector3(2.8, 9.5 - k * 2.0, 1.2), _second, 2.0,
						Basis(Vector3.BACK, -side * 0.35 * (k + 1)))
		"penguin", "owl":
			_g.ellipsoid(Vector3(0, 3, -11), Vector3(4.0, 1.5, 4.0), _second)
		"deer":
			_g.ellipsoid(Vector3(0, 23, -15), Vector3(2.4, 3.6, 2.0), _belly)
		"rabbit":
			_g.ellipsoid(Vector3(0, 6, -11), Vector3.ONE * 4.2, _belly)
		"bear", "hamster":
			_g.ellipsoid(Vector3(0, 6, -10.5 if species == "bear" else -16.0), Vector3.ONE * 3.0, _second)


func _ears() -> void:
	var top := _c.y + _head.y
	var z := _c.z
	for side: int in [-1, 1]:
		match species:
			"bear":
				_hollow_ear(side, Vector3(side * (_head.x - 2.0), top - 4.0, z - 1.0), Vector3(7.4 * _ear, 7.4 * _ear, 4.4), Basis.IDENTITY)
			"hamster":
				_hollow_ear(side, Vector3(side * 12.0, top - 2.0, z), Vector3(4.2, 4.2, 3.4) * _ear, Basis.IDENTITY)
			"rabbit":
				var droop := 0.14 if _ear < 1.12 else 0.75
				var tilt := Basis(Vector3.BACK, -side * droop)
				_hollow_ear(side, Vector3(side * 5.0, top - 3.0, z - 1.0) + tilt * Vector3(0, 11.5, 0), Vector3(3.9, 14.0, 3.0), tilt)
			"cat":
				_triangle_ear(side, 8.0 * _ear)
			"fox":
				_triangle_ear(side, 13.0 * _ear)
			"dog":
				_g.ellipsoid(Vector3(side * (_head.x + 1.0), _c.y - 1.0, z), Vector3(3.6, 12.0 * _ear, 5.6), _second, 2.3, Basis(Vector3.BACK, side * 0.14))
			"frog":
				_g.ellipsoid(Vector3(side * 11.0, top - 0.5, z + 4.0), Vector3(6.4, 6.4, 6.4), _fur)
			"sheep":
				_g.ellipsoid(Vector3(side * (_head.x + 3.5), _c.y + 2.0, z - 2.0), Vector3(5.5, 2.4, 2.2), _fur, 2.0, Basis(Vector3.BACK, side * -0.35))
			"deer":
				_hollow_ear(side, Vector3(side * (_head.x + 4.0), _c.y + 5.0, z), Vector3(7.0, 3.2, 2.6) * _ear, Basis(Vector3.BACK, side * 0.35))
				_antler(side, top)
			"owl":
				_g.ellipsoid(Vector3(side * 12.0, top - 1.0, z), Vector3(3.2, 7.5 * _ear, 3.0), _second, 2.0, Basis(Vector3.BACK, -side * 0.6))
			"dragon":
				_g.ellipsoid(Vector3(side * 8.0, top + 4.0, z - 4.0), Vector3(2.4, 8.0 * _ear, 2.4), _belly, 1.6, Basis(Vector3.BACK, -side * 0.4))
	if species == "dragon":
		for i in 4:
			_g.ellipsoid(Vector3(0, top - i * 6.0, z - 5.0 - 6.0 * sin(minf(i, 2) * 0.7)), Vector3(1.2, 3.4, 3.4), _second, 1.4)
	if species == "sheep":
		for i in 26:
			_g.ellipsoid(Vector3(_rng.randf_range(-7, 7), top + _rng.randf_range(-2, 2), z + _rng.randf_range(-7, 3)), Vector3.ONE * _rng.randf_range(2.6, 3.8), _belly)


func _hollow_ear(side: int, c: Vector3, r: Vector3, tilt: Basis) -> void:
	_g.ellipsoid(c, r, _fur, 2.0, tilt)
	for p: Vector3i in _g.cells.keys():
		var q := tilt.inverse() * (VoxelGrid.center(p) - c)
		if pow(q.x / (r.x * 0.62), 2) + pow(q.y / (r.y * 0.68), 2) <= 1.0 and absf(q.z) <= r.z and not _skull(VoxelGrid.center(p), 0.0):
			if q.z > r.z * 0.35:
				_g.cells.erase(p)
			elif q.z > -0.5:
				_g.cells[p] = PINK


func _triangle_ear(side: int, size: float) -> void:
	var base := _c.y + _head.y - 5.0
	var out := _head.x * 0.62
	for y in int(size) + 4:
		var half := (size + 4.0 - y) * 0.58
		for x in range(-8, 9):
			for z in range(-2, 2):
				if absf(x + 0.5) <= half:
					var inner := z == 1 and absf(x + 0.5) < half - 1.8 and y < size
					var tip := species == "fox" and y > size * 0.65
					_g.cells[Vector3i(int(side * out) + x + int(side * y * 0.15), int(base) + y, int(_c.z) + z)] = \
						PINK if inner else _second if tip else _fur


func _antler(side: int, top: float) -> void:
	var c := Color("a9794a")
	var at := Vector3(0, top, _c.z - 1.0)
	for i in 14:
		_g.ellipsoid(at + Vector3(side * (4.0 + i * 0.55), i, 0), Vector3.ONE * 1.2, c)
	for i in 5:
		_g.ellipsoid(at + Vector3(side * (6.5 + i), 5.0 + i * 0.7, 0), Vector3.ONE * 1.1, c)
		_g.ellipsoid(at + Vector3(side * (9.0 - i), 9.0 + i * 0.9, 0), Vector3.ONE * 1.1, c)


func _pattern() -> void:
	var cut := _rng.randf_range(-5.0, 5.0)
	var lean := _rng.randf_range(-0.5, 0.5)
	var eye_side := -1.0 if _rng.randf() < 0.5 else 1.0
	var step := _rng.randf_range(1.0, 1.5)
	var tabby := pattern == "stripes"
	for p: Vector3i in _g.cells:
		if _g.cells[p] != _fur:
			continue
		var c := VoxelGrid.center(p)
		var n := _noise.get_noise_3dv(c)
		var hit := false
		match pattern:
			"spots": hit = n > 0.22
			"stripes":
				var d := c - _c
				if d.z > 0.0 and absf(d.x) < _head.x * 0.7 and d.y > -_head.y:
					# Three clean bars on the forehead.
					hit = tabby and d.y > _head.y * (0.45 if absf(d.x) < 1.0 else 0.6) and (absf(d.x) < 1.0 or absf(absf(d.x) - 4.0) < 1.0)
				else:
					hit = sin(c.y * step + n * 5.0) > 0.45
			"socks": hit = c.y > _c.y + _head.y - 3.0 + n * 6.0
			"patch": hit = Vector2(c.x - eye_side * 9.0, c.y - _c.y + 1.0).length() < 8.0 + n * 8.0 and c.z > 0.0
			"half": hit = c.x + lean * (c.y - _c.y) + n * 8.0 > cut
			"freckles": hit = posmod(hash(p + Vector3i(_noise.seed % 997, 0, 0)), 100) < 7
			"dipped": hit = c.y < 9.0 + n * 8.0
		if hit:
			_g.cells[p] = _second


func _limbs() -> void:
	var paw := _second if pattern in ["socks", "dipped"] or species == "fox" else _fur
	for side: int in [-1, 1]:
		match _pose:
			"sit":
				_g.ellipsoid(Vector3(side * 10.0, 11.5, 5.0), Vector3(4.4, 5.0, 4.6), _fur, 2.2)
				_g.ellipsoid(Vector3(side * 6.4, 9.5, 9.0), Vector3(4.2, 3.3, 3.4), paw, 2.2)
				_foot(Vector3(side * 11.0, 6, 7), Vector3(6.2, 6, 7), side * 0.35, paw)
			"upright":
				var big := 1.25 if species == "rabbit" else 1.0
				_g.ellipsoid(Vector3(side * 6.5, 14.0, 5.5), Vector3(3.0, 4.8, 3.6), _fur, 2.2, Basis(Vector3.BACK, side * -0.3))
				_g.ellipsoid(Vector3(side * 4.6, 11.5, 8.0), Vector3(2.9, 2.6, 3.0), paw, 2.2)
				_g.ellipsoid(Vector3(side * 8.5, 5.5, 0), Vector3(5.0, 6.0, 7.0), _fur, 2.2)
				_g.ellipsoid(Vector3(side * 7.5, 2.2, 7.0), Vector3(3.8, 2.4, 6.0 * big), paw, 2.4)
			"egg":
				_g.ellipsoid(Vector3(side * (15.0 if species == "penguin" else 16.5), 15, 0), Vector3(2.4, 10.0, 6.0), _second, 2.0,
					Basis(Vector3.BACK, side * (0.4 if species == "penguin" else 0.12)))
				_g.ellipsoid(Vector3(side * 6.5, 1.5, 9.0), Vector3(5.0, 1.8, 5.5), Color("f2a33c"))
			"ball":
				_g.ellipsoid(Vector3(side * 6.0, 10.0, 15.0), Vector3(2.8, 2.4, 2.8), PINK)
				_g.ellipsoid(Vector3(side * 7.5, 1.8, 11.0), Vector3(4.0, 2.0, 4.5), PINK)
			"squat":
				_g.ellipsoid(Vector3(side * 16.0, 6.5, -2.0), Vector3(5.5, 6.5, 9.0), _fur, 2.2)
				_g.ellipsoid(Vector3(side * 16.0, 1.6, 6.0), Vector3(5.5, 1.8, 5.0), paw, 2.2)
				_g.ellipsoid(Vector3(side * 9.0, 3.5, 12.0), Vector3(2.8, 4.0, 2.8), _fur)
				_g.ellipsoid(Vector3(side * 9.5, 1.2, 14.0), Vector3(4.0, 1.4, 3.2), paw, 2.2)
			"stand", "tall", "wool":
				var h := 16.0 if _pose == "tall" else 10.0
				var w := 2.3 if _pose == "tall" else 3.1
				var x := 4.5 if _pose == "tall" else 8.0 if _pose == "wool" else 5.0
				for z: float in [-10.5, 5.0]:
					_g.fill(Vector3i(-14, 0, -16), Vector3i(13, int(h), 12), _fur, func(p: Vector3) -> bool:
						return Vector2(p.x - side * x, p.z - z).length() < w)
					_g.paint(_second if _pose != "wool" else DARK, func(p: Vector3) -> bool:
						return p.y < (5.0 if _pose == "stand" else 2.5) and Vector2(p.x - side * x, p.z - z).length() < w)
					if z < 0.0 and _pose != "wool":
						# Haunches: the back legs grow out of the body.
						_g.ellipsoid(Vector3(side * (x + 0.8), h + 2.0, z + 1.0), Vector3(3.6, 6.5, 5.2), _fur, 2.2)
					if _pose == "tall":
						_g.ellipsoid(Vector3(side * x, 8.0, z), Vector3(2.9, 2.2, 2.9), _fur)
						_g.ellipsoid(Vector3(side * x, 1.2, z + 0.8), Vector3(2.9, 1.8, 3.4), _second, 2.6)
					if _pose == "stand":
						_g.ellipsoid(Vector3(side * x, 1.2, z + 1.5), Vector3(3.7, 2.4, 4.4), _second, 2.6)


func _foot(c: Vector3, r: Vector3, angle: float, color: Color) -> void:
	var turn := Basis(Vector3.UP, angle)
	_g.ellipsoid(c, r, color, 2.4, turn)
	_g.paint(PINK, func(p: Vector3) -> bool:
		var q := turn.inverse() * (p - c)
		return q.length() < 9.5 and q.z > 3.0 and (Vector2(q.x / 3.3, (q.y + 1.2) / 2.6).length() <= 1.0
			or Vector2(absf(q.x) - 2.6, q.y - 2.6).length() < 0.9 or Vector2(q.x, q.y - 3.2).length() < 0.9))


func _face() -> void:
	var fz := _c.z + _head.z  # front of the face
	var at := func(p: Vector3) -> Vector3: return p - _c
	var front := func(p: Vector3) -> bool: return p.z > _c.z + 3.0 and absf(p.y - _c.y) < _head.y + 8.0
	var cheek := Vector2(_head.x * 0.74, -_head.y * 0.5)
	var nose := Vector3(0, _c.y - 5.0, fz + 1.0)
	match species:
		"bear":
			_g.ellipsoid(Vector3(0, _c.y - 8.0, fz - 5.0), Vector3(8.0, 5.2, 6.8), _belly, 2.3)
		"dog":
			# A long square snout that sticks out.
			_g.ellipsoid(Vector3(0, _c.y - 6.5, fz + 0.5), Vector3(6.8, 4.8, 6.5), _belly, 2.6)
			nose = Vector3(0, _c.y - 3.2, fz + 5.5)
		"fox":
			_g.paint(_belly, func(p: Vector3) -> bool:
				var d: Vector3 = at.call(p)
				return front.call(p) and d.y < 0.5 - absf(absf(d.x) - 7.5) * 0.5 and d.y < 0.0)
			_g.ellipsoid(Vector3(0, _c.y - 5.0, fz + 1.5), Vector3(3.6, 3.0, 6.5), _belly)
			nose = Vector3(0, _c.y - 3.6, fz + 7.0)
		"cat":
			for side: int in [-1, 1]:
				_g.ellipsoid(Vector3(side * 2.6, _c.y - 5.5, fz - 1.5), Vector3(3.2, 2.5, 3.0), _belly)
			nose = Vector3(0, _c.y - 3.6, fz + 0.8)
		"rabbit":
			_g.ellipsoid(Vector3(0, _c.y - 5.5, fz - 2.0), Vector3(4.8, 3.6, 3.6), _belly)
			nose = Vector3(0, _c.y - 3.6, fz + 1.0)
		"hamster":
			_g.paint(_belly, func(p: Vector3) -> bool:
				var d: Vector3 = at.call(p)
				return p.z > 2.0 and d.y < -1.0 and Vector2(d.x / 15.0, (d.y + 8.0) / 10.0).length() < 1.0)
			nose = Vector3(0, _c.y - 1.0, fz + 0.3)
			cheek = Vector2(13.0, -4.0)
		"sheep":
			nose = Vector3(0, _c.y - 4.0, fz + 0.2)
		"deer":
			_g.ellipsoid(Vector3(0, _c.y - 5.0, fz + 0.5), Vector3(4.6, 3.8, 5.5), _belly)
			nose = Vector3(0, _c.y - 3.2, fz + 5.0)
		"dragon":
			_g.ellipsoid(Vector3(0, _c.y - 5.5, fz + 0.5), Vector3(8.5, 4.6, 6.0), _fur, 2.6)
			_g.paint(_belly, func(p: Vector3) -> bool: return front.call(p) and p.y < _c.y - 7.0 and absf(p.x) < 9.0)
		"penguin", "owl":
			var r := 6.5 if species == "penguin" else 8.2
			_g.paint(_belly, func(p: Vector3) -> bool:
				return front.call(p) and Vector2(absf(p.x) - _form[3], p.y - _c.y - _form[4]).length() <= r)
			nose = Vector3(0, _c.y + _form[4] - 4.0, fz + 0.5)
		"frog":
			_g.paint(_belly, func(p: Vector3) -> bool: return front.call(p) and p.y < _c.y - 3.0)
	var small: bool = _form[5] < 0.82
	if species != "owl":
		for side: int in [-1, 1]:
			_stamp([".pppp.", "pppppp", ".pppp."] if not small else ["pppp", "pppp"], side * roundf(cheek.x), _c.y + cheek.y)
	var art := "owl" if species == "owl" and eyes not in ["sleepy", "happy"] else eyes
	if small:
		art = SMALL_EYES.get(art, art)
	for side: int in [-1, 1]:
		_stamp(EYE_ART[art], side * roundf(_form[3]), _c.y + _form[4])
	_mouth(nose)


func _mouth(nose: Vector3) -> void:
	match species:
		"penguin":
			_g.ellipsoid(nose, Vector3(3.6, 1.8, 4.5), Color("f2a33c"), 1.6)
		"owl":
			_g.ellipsoid(nose, Vector3(2.0, 3.6, 2.8), Color("f2a33c"), 1.4)
		"frog":
			# One wide grin from cheek to cheek.
			_g.paint(DARK, func(p: Vector3) -> bool:
				return p.z > _c.z + 2.0 and absf(p.x) < 15.0 and absf(p.y - (_c.y - 3.5 + floorf(absf(p.x) / 5.0))) < 0.6)
		"dragon":
			for side: int in [-1, 1]:
				_g.paint(DARK, func(p: Vector3) -> bool:
					return p.z > _c.z + _head.z + 3.0 and Vector2(p.x - side * 3.0, p.y - _c.y + 3.5).length() < 0.9)
			_g.paint(DARK, func(p: Vector3) -> bool: return p.z > _c.z + 8.0 and absf(p.x) < 6.0 and absf(p.y - _c.y + 6.5) < 0.6)
		_:
			var small := species in ["cat", "rabbit", "hamster", "sheep"]
			var color := PINK if small and (species != "sheep" or _fur.v < 0.5) else DARK
			_g.ellipsoid(nose, Vector3(1.7, 1.1, 1.2) if small else Vector3(2.6, 1.8, 1.8), color, 2.6)
			var art: Array = MOUTHS[1] if species == "cat" else MOUTHS[[0, 0, 2, 3][_rng.randi() % 4]]
			_stamp(art, 0, nose.y - (2.4 if small else 3.2) - (art.size() - 1) / 2.0)
			if species == "cat":
				for k in 2:
					for x in range(int(_head.x) - 1, int(_head.x) + 4):
						for side: int in [-1, 1]:
							_g.cells[Vector3i(side * x - (1 if side < 0 else 0), int(_c.y) - 3 - k * 3, int(_c.z) + 3)] = DARK


## Draws rows of characters onto the front of the model, centred on (cx, cy).
func _stamp(rows: Array, cx: float, cy: float) -> void:
	var colors := {"#": DARK, "w": Color.WHITE, "i": _iris, "p": PINK}
	var left := int(roundf(cx - rows[0].length() / 2.0))
	var top := int(roundf(cy + rows.size() / 2.0)) - 1
	for j in rows.size():
		for i in rows[j].length():
			if rows[j][i] == ".":
				continue
			for z in range(30, int(_c.z) - 2, -1):
				var p := Vector3i(left + i, top - j, z)
				if _g.cells.has(p):
					# Paint a little depth too, so the steps of a curved face stay covered.
					for k in 3:
						if _g.cells.has(p - Vector3i(0, 0, k)):
							_g.cells[p - Vector3i(0, 0, k)] = colors[rows[j][i]]
					break


func _headwear() -> void:
	var top := _c.y + _head.y + (3.0 if species == "sheep" else 0.0)
	var z := int(_c.z)
	var green := Color("6fbe44")
	var deep := Color("3f8c2e")
	var always := func(_p: Vector3) -> bool: return true
	var brow: float = _c.y + _form[4] + 5.5  # hats never cover the eyes
	var cap := func(color: Color, low: float, dome: float) -> void:
		var rim := low if species == "frog" else maxf(low, brow)
		_g.fill(Vector3i(-25, 10, -18), Vector3i(24, 72, 28), color, func(p: Vector3) -> bool:
			return p.y > rim + sin(atan2(p.z - _c.z, absf(p.x)) * 6.0) and absf(p.x) < _head.x - 2.5 \
				and (_skull(p, 1.1) or ((p - _c) / Vector3(_head.x - 1.0, _head.y + dome, _head.z + 1.5)).length() <= 1.0))
	if hat == "none" and species not in ["frog", "sheep", "dragon"]:
		# A little tuft instead of a flat, empty crown.
		for i in 3:
			_g.ellipsoid(Vector3(i * 1.8 - 1.8, top + 0.8 - absf(i - 1) * 0.8, z + 1.0), Vector3(1.4, 2.6, 1.6), _fur, 2.0, Basis(Vector3.BACK, (1 - i) * 0.45))
	match hat:
		"sprout", "moss":
			if hat == "moss":
				cap.call(green, top - 7.0, 4.5)
				top += 4.0
			_g.fill(Vector3i(-1, int(top) - 1, z - 1), Vector3i(0, int(top) + 3, z), deep, always)
			_g.ellipsoid(Vector3(3.8, top + 4.8, z), Vector3(3.8, 2.0, 2.4), green, 2.0, Basis(Vector3.BACK, 0.45))
			_g.ellipsoid(Vector3(-2.6, top + 4.0, z), Vector3(2.4, 1.5, 1.8), green, 2.0, Basis(Vector3.BACK, -0.45))
		"mushroom":
			cap.call(Color("e2564d"), top - 5.5, 7.0)
			_g.paint(Color("fff6e0"), func(p: Vector3) -> bool:
				return p.y > top - 5.0 and _g.cells[Vector3i(p.floor())] == Color("e2564d") and sin(p.x * 0.75) * sin(p.z * 0.75 + p.y * 0.5) > 0.6)
		"snow":
			cap.call(Color("f7fbff"), top - 6.0, 3.5)
			_g.ellipsoid(Vector3(0, top + 5.0, z), Vector3.ONE * 3.2, Color("bcd9f2"))
		"acorn":
			cap.call(Color("8a5a34"), top - 5.0, 5.0)
			_g.paint(Color("6f4424"), func(p: Vector3) -> bool:
				return _g.cells[Vector3i(p.floor())] == Color("8a5a34") and posmod(int(floorf(p.x)) + int(floorf(p.y)), 3) == 0)
			_g.fill(Vector3i(-1, int(top) + 4, z - 1), Vector3i(0, int(top) + 7, z), Color("6f4424"), always)
		"flower":
			_blossom(Vector3(-_head.x * 0.55, top - 3.0, z + _head.z * 0.7), Color("ff86a8") if _rng.randf() < 0.5 else Color("fff3da"))
		"bow":
			for side: int in [-1, 1]:
				_g.ellipsoid(Vector3(side * 4.0, top + 1.5, z + 3), Vector3(3.8, 3.0, 1.8), Color("e2564d"), 2.0, Basis(Vector3.BACK, side * 0.3))
			_g.ellipsoid(Vector3(0, top + 1.2, z + 3.5), Vector3(1.6, 1.6, 2.0), Color("a3332f"))
		"star":
			for i in 5:
				var a := TAU * i / 5.0 + PI / 2.0
				for k in 5:
					_g.ellipsoid(Vector3(cos(a) * k, top + 5.5 + sin(a) * k, z), Vector3.ONE * (2.3 - k * 0.3), Color("ffd04a"))
		"candle":
			_g.fill(Vector3i(-2, int(top) - 1, z - 2), Vector3i(1, int(top) + 4, z + 1), Color("fff6e0"), always)
			_g.ellipsoid(Vector3(0, top + 7.5, z), Vector3(1.6, 2.6, 1.6), Color("ffb02e"))
		"cloud":
			for c: Vector3 in [Vector3(-5, 2, 0), Vector3(0, 4, 0), Vector3(5, 2.5, 0), Vector3(0, 2, 3)]:
				_g.ellipsoid(c + Vector3(0, top, z), Vector3(4.4, 3.4, 4.0), Color("f7fbff"))
		"crown":
			_g.fill(Vector3i(-7, int(top) - 2, z - 7), Vector3i(6, int(top) + 4, z + 6), Color("ffd04a"), func(p: Vector3) -> bool:
				var r := Vector2(p.x, p.z - z).length()
				return r < 7.0 and r > 5.4 and p.y < top + 1.5 + 2.6 * absf(sin(atan2(p.z - z, p.x) * 3.0)))


func _blossom(c: Vector3, petal: Color) -> void:
	for i in 5:
		var a := TAU * i / 5.0 + PI / 2.0
		_g.ellipsoid(c + Vector3(cos(a) * 2.5, sin(a) * 2.5, 0), Vector3(1.8, 1.8, 1.2), petal)
	_g.ellipsoid(c + Vector3(0, 0, 0.8), Vector3(1.3, 1.3, 1.2), Color("ffd04a"))


func _held() -> void:
	var c := _hold
	match item:
		"flower":
			_g.fill(Vector3i(int(c.x) - 1, maxi(0, int(c.y) - 6), int(c.z)), Vector3i(int(c.x), int(c.y) - 2, int(c.z)), Color("3f8c2e"), func(_p: Vector3) -> bool: return true)
			_blossom(c + Vector3(0, 1.0, 0), Color("ff86a8") if _rng.randf() < 0.5 else Color("8fb8ff"))
		"book":
			_g.ellipsoid(c, Vector3(5.0, 4.0, 1.6), Color("3f6fae"), 9.0)
			_g.ellipsoid(c + Vector3(0.6, 0, 0), Vector3(4.6, 3.4, 0.6), Color("fffaf0"), 9.0)
			_g.paint(Color("ffd04a"), func(p: Vector3) -> bool: return p.z > c.z + 1.0 and absf(p.x - c.x) + absf(p.y - c.y) < 2.2 and absf(p.z - c.z) < 2.5)
		"lantern":
			_g.ellipsoid(c, Vector3(3.2, 3.8, 2.2), Color("ffb02e"), 3.0)
			for y: float in [-3.6, 3.6]:
				_g.ellipsoid(c + Vector3(0, y, 0), Vector3(2.6, 1.0, 2.0), Color("7b4b36"), 4.0)
		"fish":
			_g.ellipsoid(c, Vector3(4.8, 2.6, 1.6), Color("79b7e0"))
			_g.ellipsoid(c + Vector3(5.2, 0, 0), Vector3(1.6, 2.8, 1.0), Color("4d86b5"))
			_g.cells[Vector3i(int(c.x) - 3, int(c.y), int(c.z) + 2)] = DARK
		"heart":
			for side: int in [-1, 1]:
				_g.ellipsoid(c + Vector3(side * 1.9, 1.2, 0), Vector3(2.5, 2.5, 1.6), Color("f0566a"))
			_g.ellipsoid(c + Vector3(0, -1.0, 0), Vector3(2.7, 2.7, 1.4), Color("f0566a"), 1.1)
		"leaf":
			_g.ellipsoid(c, Vector3(5.0, 2.8, 1.2), Color("6fbe44"), 1.7, Basis(Vector3.BACK, 0.6))
		"ball":
			_g.ellipsoid(c, Vector3.ONE * 3.6, Color("e2564d"))
			_g.paint(Color("fffaf0"), func(p: Vector3) -> bool: return (p - c).length() < 3.8 and absf(p.y - c.y) < 1.0)
