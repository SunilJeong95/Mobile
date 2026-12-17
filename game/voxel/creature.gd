class_name Creature
extends RefCounted
## Builds one creature from a seed: species parts, colours, pattern, eyes, headwear, held item and proportions.
## The same seed always gives the same creature. Feet rest on y = 0, the face looks toward +z.

const SPECIES: Array[String] = ["bear", "rabbit", "cat", "penguin", "hamster", "fox",
	"dog", "frog", "sheep", "deer", "owl", "dragon"]
const PATTERNS: Array[String] = ["plain", "spots", "stripes", "socks", "patch", "half", "freckles", "dipped"]
const EYES: Array[String] = ["round", "big", "sleepy", "tall", "sparkle", "dot"]
const HATS: Array[String] = ["none", "sprout", "moss", "mushroom", "flower", "bow", "star", "snow",
	"acorn", "candle", "cloud", "crown"]
const ITEMS: Array[String] = ["none", "flower", "book", "lantern", "fish", "heart", "leaf", "ball"]
## Fur, second colour (pattern, ears), belly.
const COATS: Array = [
	["cf9350", "8f5a2c", "fff6e0"], ["f2d3a0", "c98d4f", "fffaf0"], ["f4f1ea", "b9c3d6", "ffffff"],
	["8d8f9e", "565a6e", "f1f1f4"], ["4b4a5c", "8c86b8", "e9e4f2"], ["f29a4b", "a84f24", "fff3e0"],
	["f6b3c0", "d9748c", "fff3f2"], ["9cc7e8", "5687c2", "f3fbff"], ["a8d49a", "5e9c64", "f8fbe6"],
	["c5a8e6", "8662b8", "f8f2ff"], ["f5dc6e", "d09a2e", "fffbe2"], ["7b4b36", "4c2c22", "f2dcc0"],
	["79c9bd", "37877f", "f0fbf6"], ["e87f6f", "a3433c", "ffeee6"],
]
const IRIS: Array[String] = ["1f120e", "1f120e", "1b2a52", "20492f", "5a2440", "5b3410"]
const DARK := Color("1f120e")
const PINK := Color("ff9fa6")
const CY := 29.0  ## Height of the head's centre.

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


func _init(creature_seed: int, forced_species := "") -> void:
	_rng.seed = creature_seed
	_noise.seed = _rng.randi()
	_noise.frequency = _rng.randf_range(0.07, 0.13)
	species = forced_species if forced_species else _pick(SPECIES)
	coat = _pick(COATS)
	pattern = _pick(PATTERNS)
	eyes = _pick(EYES)
	hat = _pick(HATS)
	item = _pick(ITEMS)
	_fur = Color(coat[0])
	_second = Color(coat[1])
	_belly = Color(coat[2])
	_iris = Color(_pick(IRIS))
	_head = Vector3(_rng.randf_range(16.0, 19.0), _rng.randf_range(12.5, 14.5), 13.5)
	_ear = _rng.randf_range(0.85, 1.25)
	_jaw = _rng.randf_range(0.0, 2.0)


func _pick(from: Array) -> Variant:
	return from[_rng.randi() % from.size()]


func build() -> ArrayMesh:
	_body()
	_tail()
	_g.fill(Vector3i(-23, 13, -16), Vector3i(22, 45, 15), _fur, func(p: Vector3) -> bool: return _skull(p, 0.0))
	_ears()
	_pattern()
	_limbs()
	_face()
	_headwear()
	_held()
	return _g.build()


func _skull(p: Vector3, grow: float) -> bool:
	var y := p.y - CY
	var q := (Vector3(p.x, y, p.z) / (_head + Vector3(_jaw * smoothstep(5.0, -6.0, y), 0, 0) + Vector3.ONE * grow)).abs()
	return pow(q.x, 2.35) + pow(q.y, 2.35) + pow(q.z, 2.2) <= 1.0


func _body() -> void:
	_g.ellipsoid(Vector3(0, 8.5, 0), Vector3(12, 9, 9), _fur, 2.3)
	_g.paint(_belly, func(p: Vector3) -> bool:
		return p.z > 0.0 and pow(p.x / 7.4, 2) + pow((p.y - 7.0) / 7.2, 2) <= 1.0)
	if species == "sheep":
		for i in 46:
			var a := _rng.randf() * TAU
			var h := _rng.randf_range(2.0, 15.0)
			var out := Vector3(cos(a) * 11.0, h, sin(a) * 8.0)
			if out.z < 5.0:
				_g.ellipsoid(out, Vector3.ONE * _rng.randf_range(2.6, 3.8), _belly)


func _tail() -> void:
	match species:
		"fox", "cat", "dog":
			var r := 3.6 if species == "fox" else 1.7
			for i in 12:
				var t := i / 11.0
				var tip := species == "fox" and t > 0.7
				_g.ellipsoid(Vector3(8.0 + 8.0 * sin(t * 2.0), 3.0 + 14.0 * t, -9.0),
					Vector3.ONE * r * (0.75 + 0.5 * sin(t * PI)), _belly if tip else _second if t > 0.7 else _fur)
		"dragon":
			for i in 10:
				var t := i / 9.0
				_g.ellipsoid(Vector3(16.0 * t, 2.5, -8.0 - 4.0 * sin(t * PI)), Vector3.ONE * (3.4 - 2.2 * t), _fur)
			for side: int in [-1, 1]:
				_g.ellipsoid(Vector3(side * 13.5, 15.0, -7.0), Vector3(5.5, 4.0, 1.2), _second, 2.0, Basis(Vector3.BACK, side * 0.6))
		"frog", "penguin", "owl":
			_g.ellipsoid(Vector3(0, 3, -9), Vector3(3.0, 1.5, 2.5), _second)
		_:
			_g.ellipsoid(Vector3(0, 5, -9.5), Vector3.ONE * 3.6, _belly)


func _ears() -> void:
	var top := CY + _head.y
	for side: int in [-1, 1]:
		match species:
			"bear", "hamster":
				var r := (7.4 if species == "bear" else 5.4) * _ear
				_hollow_ear(side, Vector3(side * (_head.x - 2.0), top - 4.0, -1.0), Vector3(r, r, 4.4), Basis.IDENTITY)
			"rabbit":
				var droop := 0.25 if _ear < 1.12 else 1.1
				var tilt := Basis(Vector3.BACK, -side * droop)
				_hollow_ear(side, Vector3(side * 7.5, top - 2.0, -1.0) + tilt * Vector3(0, 8.0 * _ear, 0),
					Vector3(4.2, 10.5 * _ear, 3.0), tilt)
			"cat", "fox":
				_triangle_ear(side, 9.5 * _ear * (1.25 if species == "fox" else 1.0))
			"dog":
				_g.ellipsoid(Vector3(side * (_head.x + 1.0), CY + 1.0, 0), Vector3(3.2, 9.5 * _ear, 5.0), _second, 2.3,
					Basis(Vector3.BACK, side * 0.12))
			"frog":
				_g.ellipsoid(Vector3(side * 9.0, top - 1.0, 4.0), Vector3(6.0, 5.8, 5.6), _fur)
			"sheep", "deer":
				_g.ellipsoid(Vector3(side * (_head.x + 3.5), CY + 5.0, 0), Vector3(6.0, 2.8, 2.4) * _ear, _fur, 2.0,
					Basis(Vector3.BACK, side * (-0.3 if species == "sheep" else 0.3)))
				if species == "deer":
					_antler(side, top)
			"owl":
				_g.ellipsoid(Vector3(side * 11.0, top - 1.0, 0), Vector3(2.8, 6.0 * _ear, 2.6), _second, 2.0, Basis(Vector3.BACK, -side * 0.5))
			"dragon":
				_g.ellipsoid(Vector3(side * 9.0, top + 2.0, -2.0), Vector3(2.3, 6.5 * _ear, 2.3), _belly, 2.0, Basis(Vector3.BACK, -side * 0.35))
	if species == "dragon":
		for i in 5:
			_g.ellipsoid(Vector3(0, top - i * 6.0 - 1.0, -6.0 - 6.5 * sin(minf(i, 2) * 0.6)), Vector3(1.2, 2.8, 2.8), _second)
	if species == "sheep":
		for i in 60:
			var a := _rng.randf() * TAU
			var h := _rng.randf_range(0.3, 1.0)
			var ring := sqrt(1.0 - h * h * 0.8)
			_g.ellipsoid(Vector3(cos(a) * _head.x * ring * 0.9, CY + _head.y * h, sin(a) * 11.5 * ring - 1.5),
				Vector3.ONE * _rng.randf_range(2.8, 4.2), _belly)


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
	var base := CY + _head.y - 5.0
	for y in int(size) + 3:
		var half := (size + 3.0 - y) * 0.52
		for x in range(-8, 9):
			for z in range(-2, 2):
				if absf(x + 0.5) <= half:
					var inner := z == 1 and absf(x + 0.5) < half - 1.8 and y < size
					var tip := species == "fox" and y > size * 0.65
					_g.cells[Vector3i(int(side * 11.0) + x + int(side * y * 0.15), int(base) + y, z)] = \
						PINK if inner else _second if tip else _fur


func _antler(side: int, top: float) -> void:
	var c := Color("a9794a")
	for i in 9:
		_g.ellipsoid(Vector3(side * (6.5 + i * 0.5), top + i, -1), Vector3.ONE * 1.1, c)
	for i in 4:
		_g.ellipsoid(Vector3(side * (8.5 + i), top + 4.0 + i * 0.6, -1), Vector3.ONE * 1.0, c)
		_g.ellipsoid(Vector3(side * (8.5 - i), top + 6.0 + i * 0.8, -1), Vector3.ONE * 1.0, c)


func _pattern() -> void:
	var cut := _rng.randf_range(-5.0, 5.0)
	var lean := _rng.randf_range(-0.5, 0.5)
	var eye_side := -1.0 if _rng.randf() < 0.5 else 1.0
	var step := _rng.randf_range(1.0, 1.5)
	for p: Vector3i in _g.cells:
		if _g.cells[p] != _fur:
			continue
		var c := VoxelGrid.center(p)
		var n := _noise.get_noise_3dv(c)
		var hit := false
		match pattern:
			"spots": hit = n > 0.22
			"stripes": hit = sin(c.y * step + n * 5.0) > 0.55 and (c.z < 6.0 or c.y > CY + 6.0)
			"socks": hit = c.y > CY + _head.y - 3.0 + n * 6.0
			"patch": hit = Vector2(c.x - eye_side * 9.0, c.y - CY + 1.0).length() < 8.0 + n * 8.0 and c.z > 0.0
			"half": hit = c.x + lean * (c.y - CY) + n * 8.0 > cut
			"freckles": hit = posmod(hash(p + Vector3i(_noise.seed % 997, 0, 0)), 100) < 7
			"dipped": hit = c.y < 9.0 + n * 8.0
		if hit:
			_g.cells[p] = _second


func _limbs() -> void:
	var paw := _second if pattern in ["socks", "dipped"] or species == "penguin" else _fur
	var foot := Color("f2a33c") if species in ["penguin", "owl"] else paw
	for side: int in [-1, 1]:
		if species in ["penguin", "owl"]:
			_g.ellipsoid(Vector3(side * 12.5, 9.5, 0), Vector3(2.4, 7.5, 5.0), _second, 2.0, Basis(Vector3.BACK, side * 0.35))
			_g.ellipsoid(Vector3(side * 6.0, 1.5, 8.0), Vector3(4.8, 1.8, 5.0), foot)
			continue
		_g.ellipsoid(Vector3(side * 10.0, 11.5, 5.0), Vector3(4.4, 5.0, 4.6), _fur, 2.2)
		_g.ellipsoid(Vector3(side * 6.4, 9.5, 9.0), Vector3(4.2, 3.3, 3.4), paw, 2.2)
		var turn := Basis(Vector3.UP, side * 0.35)
		var c := Vector3(side * 9.5, 6, 2) + turn * Vector3(side * 1.5, 0, 5)
		_g.ellipsoid(c, Vector3(6.2, 6, 7), foot, 2.4, turn)
		_g.paint(PINK, func(p: Vector3) -> bool:
			var q := turn.inverse() * (p - c)
			return q.z > 3.0 and (Vector2(q.x / 3.3, (q.y + 1.2) / 2.6).length() <= 1.0
				or Vector2(absf(q.x) - 2.6, q.y - 2.6).length() < 0.9 or Vector2(q.x, q.y - 3.2).length() < 0.9))


func _face() -> void:
	var front := func(p: Vector3) -> bool: return p.z > 4.0 and p.y > 12.0
	var eye_y := CY - 1.0
	var eye_x := 9.0
	if species in ["penguin", "owl"]:
		# A pale mask around the eyes.
		_g.paint(_belly, func(p: Vector3) -> bool:
			return front.call(p) and Vector2((absf(p.x) - 7.0) / 8.0, (p.y - CY + 2.5) / 8.5).length() <= 1.0)
	elif species == "frog":
		eye_y = CY + _head.y
		_g.paint(_belly, func(p: Vector3) -> bool: return front.call(p) and p.y < CY - 5.0 and absf(p.x) < 15.0)
	else:
		_g.ellipsoid(Vector3(0, CY - 8.5, 8.5), Vector3(9.0 if species != "fox" else 7.0, 4.6, 6.6), _belly, 2.3)
		_g.ellipsoid(Vector3(0, CY - 5.5, 8.5), Vector3(4.6, 4.2, 6.2), _belly, 2.2)
		if species == "fox":
			_g.paint(_belly, func(p: Vector3) -> bool: return front.call(p) and p.y < CY - 3.0 and absf(p.x) > 8.0)
	for side: int in [-1, 1]:
		_g.paint(PINK, func(p: Vector3) -> bool:
			return front.call(p) and Vector2((p.x - side * 13.5) / 3.7, (p.y - CY + 7.0) / 2.5).length() <= 1.0)
		_eye(side * eye_x, eye_y)
	var y0 := CY - 5.0
	if species in ["penguin", "owl"]:
		_g.ellipsoid(Vector3(0, y0, 14.5), Vector3(3.0, 2.0, 3.0), Color("f2a33c"), 1.6)
	elif species == "frog":
		_g.paint(DARK, func(p: Vector3) -> bool:
			return front.call(p) and absf(p.x) < 9.0 and absf(p.y - (CY - 5.5 + floorf(absf(p.x) / 4.0))) < 0.6)
	else:
		_g.ellipsoid(Vector3(0, y0, 14.5), Vector3(2.4, 1.6, 1.8), PINK if species in ["rabbit", "cat"] else DARK, 2.5)
		var smile := _rng.randi() % 3
		_g.paint(DARK, func(p: Vector3) -> bool:
			var x := absf(p.x)
			var y := p.y - CY
			if p.z < 11.0:
				return false
			match smile:
				0: return (x < 2.0 and y > -10.0 and y < -9.0) or (x > 2.0 and x < 3.0 and y > -9.0 and y < -8.0)
				1: return x < 1.0 and y > -10.0 and y < -8.0
			return (x < 3.0 and y > -10.0 and y < -9.0) or (x > 3.0 and x < 4.0 and y > -9.0 and y < -8.0))


func _eye(cx: float, cy: float) -> void:
	var r: Vector2 = {"round": Vector2(3.6, 4.2), "big": Vector2(4.4, 5.0), "sleepy": Vector2(3.9, 4.0),
		"tall": Vector2(2.7, 4.7), "sparkle": Vector2(4.0, 4.6), "dot": Vector2(2.1, 2.6)}[eyes]
	for p: Vector3i in _g.cells:
		var c := VoxelGrid.center(p)
		var d := Vector2(c.x - cx, c.y - cy)
		if c.z < 4.0 or c.y < 15.0 or (d / r).length() > 1.0:
			continue
		var color := _iris if d.y < -r.y * 0.25 else DARK
		if eyes == "sleepy" and d.y > 1.0:
			color = _second if d.y < 2.0 else _fur
		elif eyes == "sleepy":
			color = Color.WHITE if d.x > -2.0 and d.x < 0.0 and d.y > -1.0 else color
		elif eyes == "dot":
			color = Color.WHITE if d.x > -1.1 and d.x < 0.0 and d.y > 0.0 and d.y < 1.1 else color
		elif d.x > -2.0 and d.x < 1.0 and d.y > 0.0 and d.y < 3.0:
			color = Color.WHITE
		elif d.x > 1.0 and d.x < 2.0 and d.y > -3.0 and d.y < -2.0:
			color = Color.WHITE
		elif eyes == "sparkle" and d.x > -3.0 and d.x < -1.0 and d.y > -3.0 and d.y < -2.0:
			color = Color.WHITE
		_g.cells[p] = color


func _headwear() -> void:
	var top := CY + _head.y
	var green := Color("6fbe44")
	var deep := Color("3f8c2e")
	var always := func(_p: Vector3) -> bool: return true
	var cap := func(color: Color, rim: float, dome: float) -> void:
		_g.fill(Vector3i(-22, 30, -17), Vector3i(21, 56, 16), color, func(p: Vector3) -> bool:
			return p.y > rim + sin(atan2(p.z, absf(p.x)) * 6.0) and absf(p.x) < _head.x - 2.5 \
				and (_skull(p, 1.1) or (Vector3(p.x, p.y - CY, p.z) / Vector3(_head.x - 1.0, _head.y + dome, 15.0)).length() <= 1.0))
	match hat:
		"sprout", "moss":
			if hat == "moss":
				cap.call(green, top - 7.0, 4.5)
				top += 4.0
			_g.fill(Vector3i(-1, int(top) - 1, -1), Vector3i(0, int(top) + 3, 0), deep, always)
			_g.ellipsoid(Vector3(3.8, top + 4.8, 0), Vector3(3.8, 2.0, 2.4), green, 2.0, Basis(Vector3.BACK, 0.45))
			_g.ellipsoid(Vector3(-2.6, top + 4.0, 0), Vector3(2.4, 1.5, 1.8), green, 2.0, Basis(Vector3.BACK, -0.45))
		"mushroom":
			cap.call(Color("e2564d"), top - 5.5, 7.0)
			_g.paint(Color("fff6e0"), func(p: Vector3) -> bool:
				return p.y > top - 5.0 and _g.cells[Vector3i(p.floor())] == Color("e2564d") and sin(p.x * 0.75) * sin(p.z * 0.75 + p.y * 0.5) > 0.6)
		"snow":
			cap.call(Color("f7fbff"), top - 6.0, 3.5)
			_g.ellipsoid(Vector3(0, top + 5.0, 0), Vector3.ONE * 3.2, Color("bcd9f2"))
		"acorn":
			cap.call(Color("8a5a34"), top - 5.0, 5.0)
			_g.paint(Color("6f4424"), func(p: Vector3) -> bool:
				return _g.cells[Vector3i(p.floor())] == Color("8a5a34") and posmod(int(floorf(p.x)) + int(floorf(p.y)), 3) == 0)
			_g.fill(Vector3i(-1, int(top) + 4, -1), Vector3i(0, int(top) + 7, 0), Color("6f4424"), always)
		"flower":
			_blossom(Vector3(-_head.x * 0.55, top - 3.0, 9.0), Color("ff86a8") if _rng.randf() < 0.5 else Color("fff3da"))
		"bow":
			for side: int in [-1, 1]:
				_g.ellipsoid(Vector3(side * 4.0, top + 1.5, 3), Vector3(3.8, 3.0, 1.8), Color("e2564d"), 2.0, Basis(Vector3.BACK, side * 0.3))
			_g.ellipsoid(Vector3(0, top + 1.2, 3.5), Vector3(1.6, 1.6, 2.0), Color("a3332f"))
		"star":
			for i in 5:
				var a := TAU * i / 5.0 + PI / 2.0
				for k in 5:
					_g.ellipsoid(Vector3(cos(a) * k, top + 5.5 + sin(a) * k, 0), Vector3.ONE * (2.3 - k * 0.3), Color("ffd04a"))
		"candle":
			_g.fill(Vector3i(-2, int(top) - 1, -2), Vector3i(1, int(top) + 4, 1), Color("fff6e0"), always)
			_g.ellipsoid(Vector3(0, top + 7.5, 0), Vector3(1.6, 2.6, 1.6), Color("ffb02e"))
		"cloud":
			for c: Vector3 in [Vector3(-5, 2, 0), Vector3(0, 4, 0), Vector3(5, 2.5, 0), Vector3(0, 2, 3)]:
				_g.ellipsoid(c + Vector3(0, top, 0), Vector3(4.4, 3.4, 4.0), Color("f7fbff"))
		"crown":
			_g.fill(Vector3i(-7, int(top) - 2, -7), Vector3i(6, int(top) + 4, 6), Color("ffd04a"), func(p: Vector3) -> bool:
				var r := Vector2(p.x, p.z).length()
				return r < 7.0 and r > 5.4 and p.y < top + 1.5 + 2.6 * absf(sin(atan2(p.z, p.x) * 3.0)))


func _blossom(c: Vector3, petal: Color) -> void:
	for i in 5:
		var a := TAU * i / 5.0 + PI / 2.0
		_g.ellipsoid(c + Vector3(cos(a) * 2.5, sin(a) * 2.5, 0), Vector3(1.8, 1.8, 1.2), petal)
	_g.ellipsoid(c + Vector3(0, 0, 0.8), Vector3(1.3, 1.3, 1.2), Color("ffd04a"))


func _held() -> void:
	var c := Vector3(0, 11.5, 13.5)
	match item:
		"flower":
			_g.fill(Vector3i(-1, 5, 13), Vector3i(0, 9, 13), Color("3f8c2e"), func(_p: Vector3) -> bool: return true)
			_blossom(c + Vector3(0, 1.0, 0), Color("ff86a8") if _rng.randf() < 0.5 else Color("8fb8ff"))
		"book":
			_g.ellipsoid(c, Vector3(5.0, 4.0, 1.4), Color("5687c2"), 9.0)
			_g.ellipsoid(c, Vector3(4.2, 4.6, 0.7), Color("fffaf0"), 9.0)
		"lantern":
			_g.ellipsoid(c, Vector3(3.2, 3.8, 2.2), Color("ffb02e"), 3.0)
			for y: float in [-3.6, 3.6]:
				_g.ellipsoid(c + Vector3(0, y, 0), Vector3(2.6, 1.0, 2.0), Color("7b4b36"), 4.0)
		"fish":
			_g.ellipsoid(c, Vector3(4.8, 2.6, 1.6), Color("79b7e0"))
			_g.ellipsoid(c + Vector3(5.2, 0, 0), Vector3(1.6, 2.8, 1.0), Color("4d86b5"))
			_g.cells[Vector3i(-3, 12, 15)] = DARK
		"heart":
			for side: int in [-1, 1]:
				_g.ellipsoid(c + Vector3(side * 1.9, 1.2, 0), Vector3(2.5, 2.5, 1.6), Color("f0566a"))
			_g.ellipsoid(c + Vector3(0, -1.0, 0), Vector3(2.7, 2.7, 1.4), Color("f0566a"), 1.1)
		"leaf":
			_g.ellipsoid(c, Vector3(5.0, 2.8, 1.2), Color("6fbe44"), 1.7, Basis(Vector3.BACK, 0.6))
		"ball":
			_g.ellipsoid(c, Vector3.ONE * 3.6, Color("e2564d"))
			_g.paint(Color("fffaf0"), func(p: Vector3) -> bool: return (p - c).length() < 3.8 and absf(p.y - c.y) < 1.0)
