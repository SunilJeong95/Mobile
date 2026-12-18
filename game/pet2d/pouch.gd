extends Control
## The block pouch at the bottom of the screen: what the blocks will become, and one icon with "have / need"
## per kind of block. Block icons are AI pictures in blocks/<kind>.png.

var item := {}
var preview: Texture2D
var have := {}
var icons := {}
var worn := false                  # the item is made and on the pet
const ICON := 64.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func setup(data: Dictionary, picture: Texture2D) -> void:
	item = data
	preview = picture
	for kind: String in item.need:
		icons[kind] = load("res://pet2d/blocks/%s.png" % kind)


func add(kind: String) -> void:
	have[kind] = have.get(kind, 0) + 1
	queue_redraw()


func take(kind: String) -> void:
	have[kind] = maxi(have.get(kind, 0) - 1, 0)
	queue_redraw()


func full() -> bool:
	for kind: String in item.need:
		if have.get(kind, 0) < item.need[kind]:
			return false
	return true


## Screen position of a kind's icon, where collected blocks fly to.
func icon_position(kind: String) -> Vector2:
	var i: int = item.need.keys().find(kind)
	return global_position + Vector2(250 + i * 190, size.y / 2.0)


func _draw() -> void:
	draw_style_box(_panel(), Rect2(Vector2(24, 0), Vector2(size.x - 48, size.y)))
	# what it will become: dim until finished
	var h := size.y - 30
	var w := h * preview.get_width() / preview.get_height()
	draw_texture_rect(preview, Rect2(Vector2(48, 15), Vector2(w, h)), false, Color(1, 1, 1, 1.0 if full() or worn else 0.35))
	var font := ThemeDB.fallback_font
	if worn:
		draw_string(font, Vector2(70 + w, size.y / 2.0 + 13), "%s 착용 중" % item.name, HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color("5a4636"))
		return
	for kind: String in item.need:
		var at := icon_position(kind) - global_position
		draw_texture_rect(icons[kind], Rect2(at - Vector2.ONE * ICON / 2, Vector2.ONE * ICON), false)
		draw_string(font, at + Vector2(42, 12), "%d / %d" % [have.get(kind, 0), item.need[kind]], HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color("5a4636"))


func _panel() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(1, 1, 1, 0.6)
	s.set_corner_radius_all(28)
	return s
