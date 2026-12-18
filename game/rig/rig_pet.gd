extends Node2D
## A pet cut into parts (tools/voxel/rig_parts.py) and moved part by part: legs swing to walk, the body crouches and
## stretches to jump, the head bobs a beat behind, the tail wags. An item on the head is a second head picture
## (the image model's redraw of the head wearing it), so it follows every move with nothing to line up.
## godot --path game rig/rig_pet.tscn [-- --pet=dog] [-- --demo]   (--demo plays a fixed sequence, then quits)

var pet := "dog"
var views := {}            # "side" / "front" -> {node, parts {name: Sprite2D}, tex {name: Texture2D}}
var view := "front"
var root := Node2D.new()   # moves across the floor and hops; flipped to face left
var shadow := Polygon2D.new()
var t := 0.0
var walk := 0.0            # walk cycle phase
var moving := 0.0          # -1 left, 0 still, 1 right
var air := -1.0            # jump clock, -1 when on the ground
var hat := false
var face := "front"
var demo := false
var k := 1.0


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
		var img := Image.load_from_file(ProjectSettings.globalize_path(dir + p.name + ".png"))
		tex[p.name] = ImageTexture.create_from_image(img)
		var s := Sprite2D.new()
		s.texture = tex[p.name]
		s.centered = false
		var pivot := Vector2(p.pivot[0], p.pivot[1])
		s.offset = -pivot
		s.position = pivot - feet
		s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		s.set_meta("rest", s.position)
		node.add_child(s)
		parts[p.name] = s
	return {"node": node, "parts": parts, "tex": tex}


func _set_view(v: String) -> void:
	view = v
	for name in views:
		views[name].node.visible = name == v
	_heads()


func _heads() -> void:
	var P: Dictionary = views[view].parts
	if view == "side":
		P.head.visible = not hat
		if P.has("head_hat"): P.head_hat.visible = hat
	else:
		for name in P:
			if name.begins_with("head_"):
				P[name].visible = name == ("head_hat_" if hat else "head_") + face


func _process(delta: float) -> void:
	t += delta
	var P: Dictionary = views[view].parts
	var lift := 0.0
	var sq := Vector2.ONE
	if moving != 0.0:
		walk += delta * 9.0
		root.position.x += moving * delta * 90.0
		root.scale.x = signf(moving)
	if air >= 0.0:
		air += delta
		var a := air
		if a < 0.14:                                  # crouch
			sq = Vector2(1.08, 0.88)
		elif a < 0.62:                                # up and down
			var u := (a - 0.14) / 0.48
			lift = sin(u * PI) * 150.0
			sq = Vector2(0.94, 1.08) if u < 0.5 else Vector2(0.98, 1.03)
		elif a < 0.78:                                # land
			sq = Vector2(1.1, 0.88)
		else:
			air = -1.0
	var node: Node2D = views[view].node
	node.scale = Vector2(k * sq.x, k * sq.y)
	node.position.y = -lift
	var s := get_viewport_rect().size
	shadow.position = Vector2(root.position.x, root.position.y)
	var w := 1.0 - lift / 400.0
	shadow.scale = Vector2(150.0 * w, 16.0 * w)
	if view == "side":
		var swing := sin(walk) * 0.42 if moving != 0.0 else 0.0
		var tuck := 0.0
		if air >= 0.14 and air < 0.62:
			tuck = 0.5
		P.front.rotation = swing - tuck
		P.far_hind.rotation = swing + tuck
		P.hind.rotation = -swing + tuck
		P.far_front.rotation = -swing - tuck
		var bob := absf(sin(walk)) * 8.0 if moving != 0.0 else sin(t * 2.4) * 2.0
		P.body.position = P.body.get_meta("rest") + Vector2(0, -bob)
		for h in ["head", "head_hat"]:
			if P.has(h):
				P[h].position = P[h].get_meta("rest") + Vector2(0, -absf(sin(walk - 0.5)) * 10.0 if moving != 0.0 else -sin(t * 2.4 - 0.6) * 3.0)
				P[h].rotation = sin(walk * 2.0) * 0.03 if moving != 0.0 else sin(t * 1.3) * 0.02
		P.tail.rotation = sin(t * (14.0 if moving != 0.0 else 6.0)) * 0.35
	else:
		var breathe := sin(t * 2.4)
		P.body.scale = Vector2(1.0 - breathe * 0.008, 1.0 + breathe * 0.012)
		for name in P:
			if name.begins_with("head_"):
				P[name].position = P[name].get_meta("rest") + Vector2(0, -breathe * 3.0)
				P[name].rotation = sin(t * 1.1) * 0.035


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
		[1.8, func(): _set_view("side"); moving = 1.0],
		[2.9, func(): jump()],
		[3.6, func(): moving = -1.0],
		[5.4, func(): jump()],
		[7.2, func(): moving = 1.0],
		[9.0, func(): moving = 0.0],
		[9.4, func(): _set_view("front"); root.scale.x = 1.0; _face("happy")],
		[10.4, func(): hat = true; _face("front")],
		[11.4, func(): _face("blink")], [11.55, func(): _face("front")],
		[12.0, func(): _face("happy")], [12.6, func(): _face("front")],
		[13.2, func(): _set_view("side"); moving = 1.0],
		[14.3, func(): jump()],
		[15.0, func(): moving = -1.0],
		[16.8, func(): jump()],
		[18.6, func(): moving = 1.0],
		[20.4, func(): moving = 0.0],
		[20.8, func(): _set_view("front"); root.scale.x = 1.0; _face("happy")],
		[22.0, func(): get_tree().quit()],
	]
	for st in steps:
		get_tree().create_timer(st[0]).timeout.connect(st[1])
