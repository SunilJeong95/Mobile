extends Node2D
## A pet drawn as one AI picture, brought to life by squash, stretch, tilt and face swaps.
## Tap: hop with a happy face and hearts, and a handful of blocks drops into the pouch. Swipe sideways: turn around.
## Leave it alone: it falls asleep. When the pouch holds every block an item needs, the blocks fly up and stack
## into the item on the pet, which then wears it.
## godot --path game pet2d/pet2d.tscn [-- --pet=dog] [-- --item=beanie] [-- --demo]   (--demo plays a fixed sequence, then quits)

const IDLE_SLEEP := 9.0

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
var item: BlockItem
var anchors := {}
var pouch := preload("res://pet2d/pouch.gd").new()
var built := false
const REWARD := 0.26              # share of each kind one tap gives


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--pet="): pet = arg.trim_prefix("--pet=")
		if arg == "--demo": demo = true
	var item_name := "beanie"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--item="): item_name = arg.trim_prefix("--item=")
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
	anchors = JSON.parse_string(FileAccess.get_file_as_string("res://pet2d/%s/anchors.json" % pet))
	item = BlockItem.open("res://pet2d/items/%s.txt" % item_name)
	item.block = anchors.block
	sprite.add_child(item)
	_place_item()
	var ui := CanvasLayer.new()
	add_child(ui)
	pouch.item = item
	pouch.position = Vector2(0, size.y - 170)
	pouch.size = Vector2(size.x, 110)
	ui.add_child(pouch)
	if demo:
		_play_demo()


func _place_item() -> void:
	var a: Array = anchors["head_back" if facing_back else "head_front"]
	item.position = sprite.offset + Vector2(a[0], a[1])


## A tap's reward: some blocks of every kind the item still needs pop out of the pet and fly into the pouch.
func _collect() -> void:
	if built:
		return
	var need := item.need()
	var from := body.position + Vector2(0, -sprite.texture.get_height() * _k() * 0.45)
	var n := 0
	for k: String in need:
		var add := mini(ceili(need[k] * REWARD), need[k] - pouch.have.get(k, 0))
		if add <= 0:
			continue
		for i in 6:
			var fly := _flyer(item.colours[k], 30.0, from + Vector2(randf_range(-60, 60), randf_range(-40, 40)))
			var tw := create_tween()
			tw.tween_interval(0.05 * n)
			tw.tween_property(fly, "position", from + Vector2(randf_range(-150, 150), randf_range(-200, -120)), 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
			tw.tween_property(fly, "position", pouch.icon_position(k), 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			tw.tween_callback(fly.queue_free)
			if i == 5:
				tw.tween_callback(func():
					pouch.have[k] = pouch.have.get(k, 0) + add
					pouch.queue_redraw()
					_check_complete())
			n += 1


func _flyer(c: Color, size: float, at: Vector2) -> Node2D:
	var f := Node2D.new()
	f.position = at
	f.draw.connect(func(): BlockItem.draw_block(f, Vector2.ZERO, size, c))
	add_child(f)
	return f


func _check_complete() -> void:
	if built:
		return
	var need := item.need()
	for k: String in need:
		if pouch.have.get(k, 0) < need[k]:
			return
	built = true
	var title := Label.new()
	title.text = "%s 완성!" % item.title
	title.add_theme_font_size_override("font_size", 52)
	title.add_theme_color_override("font_color", Color("c2414a"))
	title.position = Vector2(get_viewport_rect().size.x / 2 - 190, 150)
	add_child(title)
	var tw := create_tween()
	tw.tween_interval(1.4)
	tw.tween_property(title, "modulate:a", 0.0, 0.4)
	tw.tween_callback(title.queue_free)
	get_tree().create_timer(0.8).timeout.connect(_assemble)


## Blocks leave the pouch one by one and stack into the item, bottom row first.
func _assemble() -> void:
	busy = true
	var order := item.slots()
	var size := item.block * _k()
	var tw := create_tween().set_parallel(true)
	for i in order.size():
		var s: Vector2i = order[i]
		var k := BlockItem.kind(item.letter(s))
		var fly := _flyer(item.colour(s), size, pouch.icon_position(k))
		fly.visible = false
		var at := 0.012 * i
		tw.tween_callback(func(): fly.visible = true).set_delay(at)
		tw.tween_property(fly, "position", item.to_global(item.slot_position(s)), 0.38).set_delay(at).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		tw.tween_callback(func():
			item.shown[s] = true
			item.queue_redraw()
			fly.queue_free()
			pouch.have[k] -= 1
			pouch.queue_redraw()).set_delay(at + 0.38)
	tw.chain().tween_callback(func():
		busy = false
		hop())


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
	sprite.texture = faces[name]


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
		_place_item()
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
	var steps := [[0.8, "hop"], [2.2, "hop"], [3.6, "hop"], [5.0, "hop"], [11.6, "turn"], [13.2, "turn"],
		[14.2, "tilt"], [15.6, "blink"], [17.0, "quit"]]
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
