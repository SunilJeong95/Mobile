extends Node2D
## A pet cut into parts (tools/voxel/rig_parts.py) and moved part by part. The feet lead: each one is planted on the
## floor or swung forward, and the two-joint leg is bent to reach it, so feet never slide. Everything soft follows a
## beat late on springs: the trunk dips and overshoots, the head trails the trunk, ears and tail trail the head and
## the speed. An item on the head is a second head picture (the image model's redraw of the head wearing it) plus the
## item alone on top, so the ears swing underneath it.
## godot --path game rig/rig_pet.tscn [-- --pet=dog] [-- --demo]   (--demo plays a fixed sequence, then quits)

var pet := "dog"
var views := {}            # "side" / "front" -> {node, parts {name: Sprite2D}, tex {name: Texture2D}}
var view := "front"
var root := Node2D.new()   # moves across the floor and hops; flipped to face left
var shadow := Polygon2D.new()
var t := 0.0
var walk := 0.0            # walk cycle, 1.0 = one full stride
var moving := 0.0          # where it wants to go: -1 left, 0 still, 1 right
var vel := 0.0             # how fast it goes there, px/s
var yaw := 0.0             # which way it faces: -1 left side, 0 front, 1 right side
var turn_from := 0.0
var turn_to := 0.0
var turn_u := 1.0          # 0..1 through a turn, 1 = not turning
var last_lift := 0.0
var springs := {}          # name -> Vector2(value, speed)
var air := -1.0            # jump clock, -1 when on the ground
var hat := false
var face := "front"
var demo := false
var k := 1.0
var head_size := {}        # view -> size of the head without its ears, in picture px
var head_ahead := 0.0      # side view: how far the middle of the head is ahead of the neck joint

const SPEED := 100.0       # px/s
const STRIDE := 30.0       # how far a foot reaches ahead of and behind its hip, in picture px
const JUMP := {crouch = 0.2, up = 0.52, land = 0.12}


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--pet="): pet = arg.trim_prefix("--pet=")
		if arg == "--demo": demo = true
	RenderingServer.set_default_clear_color(Color("f6efe3"))
	var size := get_viewport_rect().size
	shadow.polygon = _ellipse(1.0, 1.0)
	shadow.color = Color(0.45, 0.32, 0.2, 0.16)
	add_child(shadow)
	add_child(root)
	root.position = Vector2(size.x * 0.5, size.y * 0.74)
	for v in ["side", "front"]:
		views[v] = _build(v)
	for v in views:
		var used: Rect2i = views[v].tex["head" if v == "side" else "head_front"].get_image().get_used_rect()
		head_size[v] = Vector2(used.size)
		if v == "side":
			head_ahead = used.get_center().x - views[v].parts.neck.get_meta("pivot").x
	_set_view("front")
	if demo:
		_demo()


func _build(v: String) -> Dictionary:
	var dir := "res://rig/%s/%s/" % [pet, v]
	var rig: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "rig.json"))
	var node := Node2D.new()
	root.add_child(node)
	var feet := Vector2(rig.feet[0], rig.feet[1])
	k = get_viewport_rect().size.x * 0.55 / float(rig.canvas[0]) if v == "side" else k
	node.scale = Vector2.ONE * k
	var parts := {}
	var tex := {}
	for p in rig.parts:
		var s := Node2D.new()                      # "node" entries are bare joints (trunk, neck)
		var pivot := Vector2(p.pivot[0], p.pivot[1])
		if not p.has("node"):
			var img := Image.load_from_file(ProjectSettings.globalize_path(dir + p.name + ".png"))
			img.fix_alpha_edges()                  # no dark fringe where a part was cut
			img.generate_mipmaps()
			tex[p.name] = ImageTexture.create_from_image(img)
			s = Sprite2D.new()
			s.texture = tex[p.name]
			s.centered = false
			s.offset = -pivot
			s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		s.position = pivot - feet
		if p.has("parent"):
			# hangs from its parent and moves with it (a lower leg from its knee, an ear from the neck joint)
			var par: Node2D = parts[p.parent]
			s.position = pivot - par.get_meta("pivot")
			s.show_behind_parent = p.has("behind")
			par.add_child(s)
		else:
			node.add_child(s)
		s.set_meta("pivot", pivot)
		s.set_meta("rest", s.position)
		parts[p.name] = s
	return {"node": node, "parts": parts, "tex": tex}


func _set_view(v: String) -> void:
	view = v
	for name in views:
		views[name].node.visible = name == v
	_heads()


## Turns to a side (-1, 1) or to the front (0) in one small hop. No extra picture: the side view narrows its body as
## it comes round (the head keeps its width and slides to the middle), hands over to the front view, and back out.
func _turn_to(to: float) -> void:
	if turn_u >= 1.0 and to != yaw:
		turn_from = yaw
		turn_to = to
		turn_u = 0.0


func _heads() -> void:
	var P: Dictionary = views[view].parts
	var want := ("head_hat" if hat else "head") if view == "side" else ("head_hat_" if hat else "head_") + face
	for name in P:
		if name.begins_with("head"):
			P[name].visible = name == want
		elif name == "hat_over" or name.ends_with("_hat"):
			P[name].visible = hat
		elif P.has(name + "_hat"):
			P[name].visible = not hat


## A value pulled to its target by a spring: it starts late, runs past a little and settles.
func _spring(name: String, target: float, delta: float, stiff: float, damp: float) -> float:
	var s: Vector2 = springs.get(name, Vector2(target, 0.0))
	var n := 4
	for i in n:
		s.y += ((target - s.x) * stiff - s.y * damp) * delta / n
		s.x += s.y * delta / n
	springs[name] = s
	return s.x


func _process(delta: float) -> void:
	if demo and OS.has_feature("movie"):
		RenderingServer.force_draw(false)          # a covered window is not redrawn otherwise, and the recording freezes
	t += delta
	delta = minf(delta, 0.05)
	# speed eases in and out; to go the other way it first slows down, then turns around
	var wrong_way := moving != 0.0 and signf(moving) != yaw
	var go := moving if absf(yaw) == 1.0 and not wrong_way else 0.0
	vel = move_toward(vel, go * SPEED, delta * (420.0 if go != 0.0 else 520.0))
	if wrong_way and absf(vel) < 15.0 and air < 0.0:
		_turn_to(signf(moving))
	root.position.x += vel * delta
	var fwd := vel * root.scale.x / SPEED          # 0..1, how much it is walking forward
	walk = fposmod(walk + absf(vel) * delta / (4.0 * STRIDE * k), 1.0) if absf(vel) > 1.0 else 0.0

	# jump: crouch, fly (rise and fall like a thrown ball), land
	var lift := 0.0
	var dip := 0.0
	var fly := -1.0                                 # 0..1 while off the ground
	if air >= 0.0:
		air += delta
		if air < JUMP.crouch:
			dip = 26.0
		elif air < JUMP.crouch + JUMP.up:
			fly = (air - JUMP.crouch) / JUMP.up
			lift = 4.0 * fly * (1.0 - fly) * 150.0
		elif air < JUMP.crouch + JUMP.up + JUMP.land:
			dip = 30.0
		else:
			air = -1.0
	# turning: a hop, longer for a full about-turn
	if turn_u < 1.0:
		turn_u = minf(1.0, turn_u + delta / (0.16 + 0.12 * absf(turn_to - turn_from)))
		yaw = lerpf(turn_from, turn_to, smoothstep(0.0, 1.0, turn_u)) if turn_u < 1.0 else turn_to
		lift += 4.0 * turn_u * (1.0 - turn_u) * 26.0
	var side_on := clampf(absf(yaw) * 2.0 - 1.0, 0.0, 1.0)      # side view: 0 just come round, 1 full side
	var to_side := clampf(yaw * 2.0, -1.0, 1.0)                 # front view: how far it leans to a side
	var v := "side" if absf(yaw) >= 0.5 else "front"
	if v != view:
		_set_view(v)
	root.scale.x = signf(yaw) if v == "side" else 1.0
	var rise := (lift - last_lift) / maxf(delta, 0.001)      # px/s, up is positive
	last_lift = lift
	var stretch := absf(rise) / 1150.0 * 0.07 if fly >= 0.0 else 0.0
	stretch = _spring("stretch", stretch - dip * 0.0016, delta, 700.0, 30.0)

	var P: Dictionary = views[view].parts
	var node: Node2D = views[view].node
	node.scale = Vector2(k * (1.0 - stretch * 0.7), k * (1.0 + stretch))
	node.position = Vector2(0, -lift)
	var narrow := lerpf(0.62, 1.0, side_on) if view == "side" else 1.0 - 0.06 * absf(to_side)
	node.scale.x *= narrow
	# both views meet at the same head size, so the head neither swells nor shrinks when they swap
	var meet: Vector2 = (head_size.side + head_size.front) * 0.5
	var near: float = side_on if view == "side" else 1.0 - absf(to_side)
	var head_k: Vector2 = (meet / head_size[view]).lerp(Vector2.ONE, near)
	P.neck.scale = Vector2(head_k.x / narrow, head_k.y)
	if view == "side":                                          # the head starts where the front view had it
		var ahead: float = (P.trunk.get_meta("rest") + P.neck.get_meta("rest")).x + head_ahead / narrow * head_k.x
		node.position.x = lerpf(14.0 - ahead * node.scale.x, 0.0, side_on)
	else:
		node.position.x = 14.0 * to_side
	shadow.position = root.position
	var w := 1.0 - lift / 400.0
	shadow.scale = Vector2(150.0 * w, 16.0 * w)

	# ears and tail trail behind the speed and float up on the way down
	var fall := maxf(0.0, -rise) / 1150.0
	var ear := _spring("ear", clampf(fwd * 0.10 + fall * 0.55 - maxf(0.0, rise) / 1150.0 * 0.12, -0.2, 0.7), delta, 160.0, 9.0)
	if view == "side":
		_side(P, delta, fwd, dip, fly, ear)
	else:
		var breathe := sin(t * 2.4)
		var late := sin(t * 2.4 - 0.7)
		P.body.scale = Vector2(1.0 - breathe * 0.008, 1.0 + breathe * 0.012)
		var tilt := sin(t * 1.1) * 0.035
		if view == "front":
			tilt += _spring("cheer", (0.05 * sin(t * 9.0)) if face == "happy" else 0.0, delta, 200.0, 14.0)
		P.neck.position = P.neck.get_meta("rest") + Vector2(0, -late * 3.0)
		P.neck.rotation = tilt
		# hanging ears stay upright a moment longer than the head they hang from
		var sway := _spring("sway", -tilt * 1.6 + (turn_to - turn_from) * 0.12 * float(turn_u < 1.0), delta, 90.0, 6.0)
		# while turning the ears lie against the head, as wide as the side view's
		var fold := 0.3 if turn_u < 1.0 and turn_from != 0.0 and turn_to != 0.0 else 0.3 * absf(clampf(yaw * 2.0, -1.0, 1.0))
		for name in P:
			if name.begins_with("ear_l"):
				P[name].rotation = sway + late * 0.025 + 0.02 - fold
			elif name.begins_with("ear_r"):
				P[name].rotation = sway - late * 0.025 - 0.02 + fold


func _side(P: Dictionary, delta: float, fwd: float, dip: float, fly: float, ear: float) -> void:
	var on := smoothstep(0.0, 0.35, absf(fwd))
	# trunk: a low point at every footfall, breathing when still, a dip before and after a jump
	var bob := (3.0 + 4.0 * cos(walk * TAU * 2.0)) * on + (1.0 - on) * (1.5 + sin(t * 2.4) * 1.5)
	var low := bob + _spring("dip", dip, delta, 520.0, 26.0)
	var pitch_to := -0.2 * cos(fly * PI) if fly >= 0.0 else (0.05 if dip > 0.0 else fwd * 0.03)
	var pitch := _spring("pitch", pitch_to, delta, 380.0, 24.0) + sin(walk * TAU * 2.0 + 0.6) * 0.018 * on
	P.trunk.position = P.trunk.get_meta("rest") + Vector2(0, low)
	P.trunk.rotation = pitch
	# diagonal legs move together
	_leg(P, "front", walk, on, fly)
	_leg(P, "far_hind", walk + 0.04, on, fly)
	_leg(P, "hind", walk + 0.5, on, fly)
	_leg(P, "far_front", walk + 0.54, on, fly)
	# head: follows the trunk late, and stays more level than it
	var lag := clampf(_spring("head", low, delta, 260.0, 20.0) - low, -10.0, 10.0)
	P.neck.position = P.neck.get_meta("rest") + Vector2(0, lag)
	P.neck.rotation = -pitch * 0.6 + sin(walk * TAU * 2.0 - 0.9) * 0.025 * on + sin(t * 1.3) * 0.02 * (1.0 - on)
	var nod := _spring("nod", lag, delta, 140.0, 8.0) * 0.012
	P.ear.rotation = ear + nod - P.neck.rotation * 0.5
	# tail: the tip whips after the base
	var wag := t * lerpf(5.0, 13.0, on)
	var trail := _spring("tail", pitch * 1.5, delta, 120.0, 8.0)
	P.tail.rotation = sin(wag) * lerpf(0.14, 0.2, on) + trail
	P.tail_tip.rotation = sin(wag - 1.1) * lerpf(0.2, 0.32, on) + trail * 0.8


## Bends one leg so its foot lands on a point: on the floor (planted, sliding back exactly as fast as the pet walks),
## swinging forward, or tucked while flying.
func _leg(P: Dictionary, name: String, cycle: float, on: float, fly: float) -> void:
	var up: Node2D = P[name]
	var lower: Node2D = P[name + "_low"]
	var hip_rest: Vector2 = up.get_meta("rest")
	var l1: float = lower.get_meta("rest").y
	var trunk: Node2D = P.trunk
	var l2: float = -(trunk.get_meta("rest").y + hip_rest.y + l1)      # knee to floor (the feet line is y = 0)
	var foot: Vector2
	if fly >= 0.0:
		var back := name.ends_with("hind")
		var from := Vector2(-34, -4) if back else Vector2(16, -38)     # hind legs push off, front legs tuck
		var to := Vector2(12, -26) if back else Vector2(24, -4)        # hind legs gather, front legs reach down
		foot = hip_rest + Vector2(0, l1 + l2) + from.lerp(to, smoothstep(0.1, 0.9, fly))
	else:
		var u := fposmod(cycle, 1.0)
		var step := Vector2(STRIDE * (1.0 - 4.0 * u), 0.0)
		if u >= 0.5:
			var v := (u - 0.5) * 2.0
			step = Vector2(lerpf(-STRIDE, STRIDE, smoothstep(0.0, 1.0, v)), -20.0 * sin(v * PI))
		var floor_at: Vector2 = Vector2(trunk.get_meta("rest").x + hip_rest.x, 0.0) + step * on
		foot = trunk.transform.affine_inverse() * floor_at
	# ease between floor and air so take-off and landing do not snap
	var keep := "foot_" + name
	foot = Vector2(_spring(keep + "x", foot.x, get_process_delta_time(), 9000.0, 170.0),
			_spring(keep + "y", foot.y, get_process_delta_time(), 9000.0, 170.0)) if air >= 0.0 else foot
	if air < 0.0:
		springs[keep + "x"] = Vector2(foot.x, 0.0)
		springs[keep + "y"] = Vector2(foot.y, 0.0)
	var d := foot - hip_rest
	var len := clampf(d.length(), absf(l1 - l2) + 12.0, l1 + l2 - 0.01)
	var aim := atan2(-d.x, d.y)                     # 0 = straight down, positive = foot behind
	var knee := PI - acos(clampf((l1 * l1 + l2 * l2 - len * len) / (2.0 * l1 * l2), -1.0, 1.0))
	# the paw is a wide box, so tilting it far would push a corner through the floor: near the floor it stays almost
	# level, the upper leg points at wherever that puts the knee, and the paw slides up behind it when squeezed
	var paw := aim - asin(clampf(l2 * sin(knee) / len, -1.0, 1.0)) + knee
	var room := 1.0 if fly >= 0.0 else clampf(-(trunk.transform * foot).y / 20.0, 0.0, 1.0)
	var most := lerpf(0.1, 0.6, room)
	paw = clampf(paw + trunk.rotation, -most, most) - trunk.rotation
	var at := foot - Vector2(0, l2).rotated(paw)
	up.rotation = (at - hip_rest).angle() - PI * 0.5
	lower.position = (at - hip_rest).rotated(-up.rotation)
	lower.rotation = paw - up.rotation


func jump() -> void:
	if air < 0.0:
		air = 0.0


func _ellipse(rx: float, ry: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 32:
		var a := TAU * i / 32.0
		pts.append(Vector2(cos(a) * rx, sin(a) * ry))
	return pts


func _face(f: String) -> void:
	face = f
	_heads()


func _demo() -> void:
	var steps := [
		[1.0, func(): _face("blink")], [1.15, func(): _face("front")],
		[1.8, func(): moving = 1.0],
		[2.9, func(): jump()],
		[3.6, func(): moving = -1.0],
		[5.4, func(): jump()],
		[7.2, func(): moving = 1.0],
		[9.0, func(): moving = 0.0],
		[9.4, func(): _turn_to(0.0); _face("happy")],
		[10.8, func(): hat = true; _face("front")],
		[11.4, func(): _face("blink")], [11.55, func(): _face("front")],
		[12.0, func(): _face("happy")], [12.6, func(): _face("front")],
		[13.2, func(): moving = 1.0],
		[14.3, func(): jump()],
		[15.0, func(): moving = -1.0],
		[16.8, func(): jump()],
		[18.6, func(): moving = 1.0],
		[20.4, func(): moving = 0.0],
		[20.8, func(): _turn_to(0.0); _face("happy")],
		[22.0, func(): get_tree().quit()],
	]
	for st in steps:
		get_tree().create_timer(st[0]).timeout.connect(st[1])
