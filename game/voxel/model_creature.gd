class_name ModelCreature
extends RefCounted
## A creature whose shape, face and colours all come from an image-to-3D model, stacked as cubes.
## The files in voxel/models/ are made by tools/voxel/make_model.py.

const DIR := "res://voxel/models/"

var grid := VoxelGrid.new()


func _init(name: String) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + name + ".json"))
	var size := Vector3i(int(data.size[0]), int(data.size[1]), int(data.size[2]))
	var cubes := Marshalls.base64_to_raw(data.cubes).decompress(size.x * size.y * size.z, FileAccess.COMPRESSION_DEFLATE)
	var palette: Array[Color] = [Color.BLACK, Color.BLACK]  # 0 is empty, 1 is a hidden inside cube
	for hex: String in data.palette:
		palette.append(Color(hex))
	var i := 0
	for x in size.x:
		for y in size.y:
			for z in size.z:
				if cubes[i] > 0:
					grid.cells[Vector3i(x - size.x / 2, y, z - size.z / 2)] = palette[cubes[i]]
				i += 1


func build(round := 0) -> ArrayMesh:
	return grid.build(false, round)
