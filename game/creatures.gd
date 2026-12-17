extends Node3D
## Contact sheet of generated creatures.
## godot --path game --resolution 1800x1400 creatures.tscn -- --out=FILE.png [--seed=1] [--species=bear] [--shadow]
## --shadow draws flat black shapes: species must be recognisable from these alone.

const COLUMNS := 6
const ROWS := 4


func _ready() -> void:
	var out := ""
	var first := 1
	var only := ""
	var shadow := "--shadow" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="): out = arg.trim_prefix("--out=")
		if arg.begins_with("--seed="): first = int(arg.trim_prefix("--seed="))
		if arg.begins_with("--species="): only = arg.trim_prefix("--species=")
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	_stage()
	var material := ShaderMaterial.new()
	material.shader = load("res://voxel/voxel.gdshader")
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color("2b1b14")
	for i in COLUMNS * ROWS:
		# Two of each species unless one is asked for.
		var creature := Creature.new(first + i, only if only else Creature.SPECIES[i % Creature.SPECIES.size()])
		var node := MeshInstance3D.new()
		node.mesh = creature.build()
		node.material_override = black if shadow else material
		var box := node.mesh.get_aabb()
		node.position = Vector3((i % COLUMNS - (COLUMNS - 1) / 2.0) * 58.0, ((ROWS - 1) / 2.0 - i / COLUMNS) * 70.0 - box.get_center().y, 0)
		node.rotation.y = -0.5
		add_child(node)
		print(first + i, " ", creature.species, " ", creature.pattern, " ", creature.eyes, " ", creature.hat, " ", creature.item)
	if out:
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out)
		get_tree().quit()


func _stage() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("faf4ea")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("fff6f0")
	env.ambient_light_energy = 0.7
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -28, 0)
	sun.light_energy = 0.75
	add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = ROWS * 70.0
	camera.position = Vector3(0, 50, 300)
	camera.far = 900.0
	add_child(camera)
	camera.look_at(Vector3.ZERO)
