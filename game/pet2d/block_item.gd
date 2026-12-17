class_name BlockItem
extends Node2D
## A wearable item stacked from blocks the same size as the blocks in the pet's picture.
## Item files (items/*.txt): `key=value` lines, then one row of characters per block row, top first; '.' is empty.
## A letter's colour is its own `X=rrggbb` line; upper and lower case of one letter are the same kind of block.
## The node's origin is the bottom centre of the item.

var title := ""
var rows: PackedStringArray = []
var colours := {}
var block := 13.2
var shown := {}                   # Vector2i -> true once that block has been put in place


static func open(path: String) -> BlockItem:
	var item := BlockItem.new()
	for line in FileAccess.get_file_as_string(path).split("\n"):
		if line.begins_with("#") or line.strip_edges() == "":
			continue
		if "=" in line:
			var kv := line.split("=", true, 1)
			if kv[0] == "name":
				item.title = kv[1]
			else:
				item.colours[kv[0]] = Color(kv[1])
		else:
			item.rows.append(line)
	return item


static func kind(c: String) -> String:
	return c.to_upper()


## Blocks needed per kind, e.g. {"R": 103, "W": 62}.
func need() -> Dictionary:
	var n := {}
	for s in slots():
		var k := kind(letter(s))
		n[k] = n.get(k, 0) + 1
	return n


func letter(s: Vector2i) -> String:
	return rows[s.y][s.x]


func colour(s: Vector2i) -> Color:
	return colours[letter(s)]


## Every block position, bottom row first and outward from the middle, the order they are stacked in.
func slots() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var mid := rows[0].length() / 2.0
	for y in range(rows.size() - 1, -1, -1):
		var row: Array[Vector2i] = []
		for x in rows[y].length():
			if rows[y][x] != ".":
				row.append(Vector2i(x, y))
		row.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return absf(a.x + 0.5 - mid) < absf(b.x + 0.5 - mid))
		out.append_array(row)
	return out


## Centre of a block, in this node's space.
func slot_position(s: Vector2i) -> Vector2:
	return Vector2((s.x + 0.5) * block - rows[0].length() * block / 2.0, (s.y + 0.5) * block - rows.size() * block)


func _draw() -> void:
	for s: Vector2i in shown:
		draw_block(self, slot_position(s), block, colour(s))


## One block with a light top-left and a darker bottom-right edge, like the blocks in the pictures.
static func draw_block(ci: CanvasItem, centre: Vector2, size: float, c: Color) -> void:
	var r := Rect2(centre - Vector2.ONE * size / 2.0, Vector2.ONE * size)
	var e := maxf(size * 0.14, 1.0)
	ci.draw_rect(r, c)
	ci.draw_rect(Rect2(r.position, Vector2(size, e)), c.lightened(0.22))
	ci.draw_rect(Rect2(r.position, Vector2(e, size)), c.lightened(0.12))
	ci.draw_rect(Rect2(r.position + Vector2(0, size - e), Vector2(size, e)), c.darkened(0.22))
	ci.draw_rect(Rect2(r.position + Vector2(size - e, 0), Vector2(e, size)), c.darkened(0.14))
	ci.draw_rect(r, c.darkened(0.45), false, maxf(size * 0.05, 1.0))
