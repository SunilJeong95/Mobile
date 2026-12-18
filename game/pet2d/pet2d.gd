extends Node2D
## A pet drawn as one AI picture, brought to life by squash, stretch, tilt and face swaps.
## Tap: hop with a happy face and hearts, and one block drops into the pouch. Swipe sideways: turn around.
## Leave it alone: it falls asleep. When the pouch holds every block an item needs, the blocks fly onto the pet and
## it wears the item: the pet's frames switch to a set made with tools/voxel/wear_frames.py from the image model's own
## drawing of the pet wearing it (items/<name>/item.json "frames": {pet: folder}). Item and block icons are AI drawings.
## godot --path game pet2d/pet2d.tscn [-- --pet=dog] [-- --item=beanie] [-- --demo]   (--demo plays a fixed sequence, then quits)

const IDLE_SLEEP := 9.0
const BLOCK_SIZE := 58.0          # on screen, flying and in the pouch

var pet := "dog"
var faces := {}
var sprite := Sprite2D.new()
var body := Node2D.new()          # squash and hop act on this, tilt and breathing on the sprite
var shadow := Polygon2D.new()
var t := 0.0
var idle := 0.0
var blink_at := 2.0
var face := "front"
var mood := ""                    # "", "happy", "sleep"
var facing_back := false
var busy := false
var tilt := 0.0
var press := Vector2.INF
var demo := false
var item := {}                    # name, need {kind: count}, slot
var item_tex := {}                # "front" / "back" -> Texture2D, the item alone (pouch icon)
var pouch := preload("res://pet2d/pouch.gd").new()
var built := false
var gives: Array[String] = []     # the block each tap gives, in order


func _ready() -> void:
	var item_name := "beanie"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--pet="): pet = arg.trim_prefix("--pet=")
		if arg.begins_with("--item="): item_name = arg.trim_prefix("--item=")
		if arg == "--demo": demo = true
	for f in ["front", "blink", "happy", "sleep", "back"]:
		faces[f] = load("res://pet2d/%s/%s.png" % [pet, f])
	RenderingServer.set_default_clear_color(Color("f6efe3"))
	var size: Vector2 = get_viewport_rect().size
	var tex: Texture2D = faces.front
	var k := size.x * 0.8 / tex.get_width()
	shadow.polygon = _ellipse(tex.get_width() * k * 0.36, 16.0)
	shadow.color = Color(0.45, 0.32, 0.2, 0.16)
	shadow.position = Vector2(size.x / 2, size.y * 0.72)
	add_child(shadow)
	body.position = shadow.position
	add_child(body)
	sprite.texture = tex
	sprite.centered = false
	sprite.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height() + 6)
	sprite.scale = Vector2.ONE * k
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	body.add_child(sprite)
	item = JSON.parse_string(FileAccess.get_file_as_string("res://pet2d/items/%s/item.json" % item_name))
	for side in ["front", "back"]:
		item_tex[side] = load("res://pet2d/items/%s/%s.png" % [item_name, side])
	# hand the blocks out mixed, so every kind fills up along the way
	var left: Dictionary = item.need.duplicate()
	while left.values().any(func(v): return v > 0):
		for kind: String in left:
			if left[kind] > 0:
				gives.append(kind)
				left[kind] -= 1
	var ui := CanvasLayer.new()
	add_child(ui)
	pouch.setup(item, item_tex.front)
	pouch.position = Vector2(0, size.y - 190)
	pouch.size = Vector2(size.x, 130)
	ui.add_child(pouch)
	if demo:
		_play_demo()


func _block(kind: String, at: Vector2) -> Sprite2D:
	var b := Sprite2D.new()
	b.texture = load("res://pet2d/blocks/%s.png" % kind)
	b.scale = Vector2.ONE * BLOCK_SIZE / b.texture.get_width()
	b.position = at
	add_child(b)
	return b


## A tap's reward: one block pops out of the pet and drops into the pouch.
func _collect() -> void:
	if built or gives.is_empty():
		return
	var kind: String = gives.pop_front()
	var from := body.position + Vector2(0, -sprite.texture.get_height() * _k() * 0.5)
	var b := _block(kind, from)
	var s := b.scale
	b.scale = s * 0.3
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(b, "position", from + Vector2(randf_range(-140, 140), -230), 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tw.tween_property(b, "scale", s * 1.3, 0.35)
	tw.tween_property(b, "rotation", randf_range(-0.6, 0.6), 0.35)
	tw.set_parallel(false)
	tw.tween_interval(0.15)
	tw.set_parallel(true)
	tw.tween_property(b, "position", pouch.icon_position(kind), 0.5).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(b, "scale", s, 0.5)
	tw.tween_property(b, "rotation", 0.0, 0.5)
	tw.set_parallel(false)
	tw.tween_callback(func():
		b.queue_free()
		pouch.add(kind)
		_check_complete())


func _check_complete() -> void:
	if built or not pouch.full():
		return
	built = true
	var title := Label.new()
	title.text = "%s 완성!" % item.name
	title.add_theme_font_size_override("font_size", 52)
	title.add_theme_color_override("font_color", Color("c2414a"))
	title.position = Vector2(get_viewport_rect().size.x / 2 - 180, 140)
	add_child(title)
	var tw := create_tween()
	tw.tween_interval(1.6)
	tw.tween_property(title, "modulate:a", 0.0, 0.4)
	tw.tween_callback(title.queue_free)
	get_tree().create_timer(0.7).timeout.connect(_put_on)


## The blocks leave the pouch, meet above the head, burst, and the item is on.
func _put_on() -> void:
	busy = true
	var target := body.position + Vector2(0, -sprite.texture.get_height() * _k() * 0.92)
	var tw := create_tween().set_parallel(true)
	var i := 0
	for kind: String in item.need:
		for n in item.need[kind]:
			var b := _block(kind, pouch.icon_position(kind))
			var d := 0.1 * i
			tw.tween_property(b, "position", target + Vector2(randf_range(-40, 40), randf_range(-30, 30)), 0.5).set_delay(d).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
			tw.tween_property(b, "rotation", TAU, 0.5).set_delay(d)
			tw.tween_property(b, "scale", b.scale * 0.5, 0.15).set_delay(d + 0.5)
			tw.tween_callback(b.queue_free).set_delay(d + 0.65)
			pouch.take(kind)
			i += 1
	tw.chain().tween_callback(func(): _burst(target))
	tw.chain().tween_callback(func():
		var set: String = item.frames[pet]
		for f in faces:
			faces[f] = load("res://pet2d/%s/%s.png" % [set, f])
		_rest_face()
		pouch.worn = true
		pouch.queue_redraw()
		var pop := create_tween()
		pop.tween_property(body, "scale", Vector2(1.12, 0.9), 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.tween_property(body, "scale", Vector2.ONE, 0.14)
		pop.tween_callback(func():
			busy = false
			hop()))


func _burst(at: Vector2) -> void:
	var flash := Polygon2D.new()
	flash.polygon = _ellipse(60, 60)
	flash.color = Color(1, 1, 0.92, 0.9)
	flash.position = at
	add_child(flash)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(flash, "scale", Vector2.ONE * 4.0, 0.4).set_ease(Tween.EASE_OUT)
	tw.tween_property(flash, "modulate:a", 0.0, 0.4)
	tw.chain().tween_callback(flash.queue_free)
	for n in 8:
		_float_text("✦", Color("ffd34d"), at - body.position + Vector2(randf_range(-160, 160), randf_range(-60, 60)), 40)


func _ellipse(rx: float, ry: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 32:
		p.append(Vector2(cos(TAU * i / 32) * rx, sin(TAU * i / 32) * ry))
	return p


func _process(delta: float) -> void:
	t += delta
	idle += delta
	var slow := 0.55 if mood == "sleep" else 1.0
	# breathing: a little taller and narrower, feet stay put
	var b := sin(t * 2.3 * slow)
	var deep := 1.6 if mood == "sleep" else 1.0
	sprite.scale = Vector2(_k() * (1.0 - 0.008 * b), _k() * (1.0 + 0.014 * b * deep))
	sprite.rotation = tilt + sin(t * 0.9) * 0.018 * slow
	if not busy and mood == "" and idle > IDLE_SLEEP and not facing_back:
		_set_mood("sleep")
	if mood == "sleep" and fmod(t, 1.4) < delta:
		_float_text("z", Color("6f6390"), Vector2(150, -sprite.texture.get_height() * _k() * 0.95), 54)
	# blinking, now and then twice
	if mood == "" and not facing_back and t > blink_at:
		_blink()
		blink_at = t + randf_range(2.0, 4.5)
		if randf() < 0.25:
			get_tree().create_timer(0.28).timeout.connect(_blink)
	if mood == "" and not busy and randf() < delta / 6.0:
		_head_tilt()


func _k() -> float:
	return get_viewport_rect().size.x * 0.8 / faces.front.get_width()


func _show(name: String) -> void:
	face = name
	var tex: Texture2D = faces[name]
	sprite.texture = tex
	sprite.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height() + 6)   # feet stay put when frames grow taller


func _rest_face() -> void:
	_show("back" if facing_back else ("sleep" if mood == "sleep" else ("happy" if mood == "happy" else "front")))


func _blink() -> void:
	if mood != "" or facing_back:
		return
	_show("blink")
	get_tree().create_timer(0.12).timeout.connect(_rest_face)


func _set_mood(m: String) -> void:
	mood = m
	_rest_face()


func _head_tilt() -> void:
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	var to := randf_range(0.07, 0.11) * (1 if randf() < 0.5 else -1)
	tw.tween_property(self, "tilt", to, 0.35)
	tw.tween_interval(0.7)
	tw.tween_property(self, "tilt", 0.0, 0.4)


func _wake() -> void:
	idle = 0.0
	if mood == "sleep":
		_set_mood("")


func hop() -> void:
	if busy:
		return
	_wake()
	busy = true
	_set_mood("happy")
	_collect()
	var tw := create_tween()
	# crouch, spring up stretched, land squashed, settle
	tw.tween_property(body, "scale", Vector2(1.12, 0.86), 0.09).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func(): _hearts())
	tw.set_parallel(true)
	tw.tween_property(body, "scale", Vector2(0.92, 1.1), 0.14)
	tw.tween_property(body, "position:y", shadow.position.y - 90, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(shadow, "scale", Vector2(0.75, 0.75), 0.22)
	tw.set_parallel(false)
	tw.tween_property(body, "scale", Vector2.ONE, 0.08)
	tw.set_parallel(true)
	tw.tween_property(body, "position:y", shadow.position.y, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(shadow, "scale", Vector2.ONE, 0.2)
	tw.set_parallel(false)
	tw.tween_property(body, "scale", Vector2(1.14, 0.85), 0.07)
	tw.tween_property(body, "scale", Vector2(0.97, 1.03), 0.1)
	tw.tween_property(body, "scale", Vector2.ONE, 0.12)
	tw.tween_callback(func(): busy = false)
	tw.tween_interval(0.7)
	tw.tween_callback(func():
		if mood == "happy": _set_mood(""))


func turn() -> void:
	if busy:
		return
	_wake()
	busy = true
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(body, "scale:x", 0.0, 0.13)
	tw.tween_callback(func():
		facing_back = not facing_back
		_rest_face())
	tw.tween_property(body, "scale:x", 1.0, 0.13)
	tw.tween_callback(func(): busy = false)


func _hearts() -> void:
	for i in 3:
		var at := Vector2(randf_range(-170, 150), -sprite.texture.get_height() * _k() * randf_range(1.0, 1.12))
		get_tree().create_timer(i * 0.12).timeout.connect(func(): _float_text("♥", Color("ff7a9a"), at, 60))


func _float_text(text: String, color: Color, at: Vector2, size: int) -> void:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.position = body.position + at
	add_child(l)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(l, "position:y", l.position.y - 120, 1.4)
	tw.tween_property(l, "position:x", l.position.x + randf_range(-20, 30), 1.4)
	tw.tween_property(l, "modulate:a", 0.0, 1.4).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(l.queue_free)


func _unhandled_input(event: InputEvent) -> void:
	if demo:
		return
	if event is InputEventScreenTouch or event is InputEventMouseButton:
		if event.pressed:
			press = event.position
		elif press != Vector2.INF:
			var move: Vector2 = event.position - press
			press = Vector2.INF
			if absf(move.x) > 60:
				turn()
			elif move.length() < 20:
				hop()


func _play_demo() -> void:
	seed(7)
	var steps := [[0.8, "hop"], [2.2, "hop"], [3.6, "hop"], [5.0, "hop"], [10.6, "turn"], [12.2, "turn"],
		[13.2, "tilt"], [14.6, "blink"], [16.0, "quit"]]
	blink_at = 99.0
	for s in steps:
		get_tree().create_timer(s[0]).timeout.connect(_demo_step.bind(s[1]))


func _demo_step(what: String) -> void:
	match what:
		"blink": _blink()
		"hop": hop()
		"tilt": _head_tilt()
		"turn": turn()
		"sleep": idle = IDLE_SLEEP
		"quit": get_tree().quit()
