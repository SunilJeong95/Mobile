extends Control
## The block pouch at the bottom of the screen: one icon and "have / need" per kind of block.

var item: BlockItem
var have := {}
var icon := 40.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Screen position of a kind's icon, where collected blocks fly to.
func icon_position(k: String) -> Vector2:
	var keys := item.need().keys()
	var i := keys.find(k)
	var gap := 230.0
	var left := size.x / 2.0 - gap * (keys.size() - 1) / 2.0
	return global_position + Vector2(left + i * gap - 50.0, size.y / 2.0)


func _draw() -> void:
	draw_rect(Rect2(Vector2(24, 0), Vector2(size.x - 48, size.y)), Color(1, 1, 1, 0.55))
	var font := ThemeDB.fallback_font
	var need := item.need()
	for k: String in need:
		var at := icon_position(k) - global_position
		var c: Color = item.colours[k]
		BlockItem.draw_block(self, at, icon, c)
		var text := "%d / %d" % [have.get(k, 0), need[k]]
		draw_string(font, at + Vector2(34, 13), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color("5a4636"))
	draw_string(font, Vector2(48, 34), item.title, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("8a7464"))
