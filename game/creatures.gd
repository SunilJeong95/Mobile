extends Node3D
## Contact sheet of generated creatures.
## godot --path game --resolution 1800x1400 creatures.tscn -- --out=FILE.png [--seed=1] [--species=dog,frog] [--grid=6x4] [--hybrid] [--back] [--shadow]
## --edge=0.03 sets how dark the lines between cubes are (default 0.07).
## --yaw=0 turns every creature to that angle in radians (0 = facing the camera).
## --round=2 lights model cubes as if the surface were smooth.
## --same-height shows every model at the same height, to compare models made with different cube counts.
## --models=cat,dog shows the creatures made entirely by the image-to-3D model instead.
## --hybrid uses bodies shaped by an image-to-3D model where there is one.
## --shadow draws flat black shapes: species must be recognisable from these alone.

var _columns := 6
var _rows := 4


func _ready() -> void:
	var out := ""
	var first := 1
	var only := ""
	var models := PackedStringArray()
	var round := 0
	var hybrid := "--hybrid" in OS.get_cmdline_user_args()
	var shadow := "--shadow" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="): out = arg.trim_prefix("--out=")
		if arg.begins_with("--seed="): first = int(arg.trim_prefix("--seed="))
		if arg.begins_with("--grid="):
			_columns = int(arg.trim_prefix("--grid=").get_slice("x", 0))
			_rows = int(arg.get_slice("x", 1))
		if arg.begins_with("--round="): round = int(arg.trim_prefix("--round="))
		if arg.begins_with("--models="): models = arg.trim_prefix("--models=").split(",")
		if arg.begins_with("--species="): only = arg.trim_prefix("--species=")
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	_stage()
	var material := ShaderMaterial.new()
	material.shader = load("res://voxel/voxel.gdshader")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--edge="): material.set_shader_parameter("edge", float(arg.trim_prefix("--edge=")))
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color("2b1b14")
	for i in models.size():
		_place(ModelCreature.new(models[i]).build(round), i, black if shadow else material, 64.0 if "--same-height" in OS.get_cmdline_user_args() else 0.0)
	for i in 0 if models else _columns * _rows:
		# Two of each species unless one is asked for.
		var wanted := only.split(",") if only else PackedStringArray(Creature.SPECIES)
		var kind := wanted[i / _columns % wanted.size()] if wanted.size() > 1 and only else wanted[i % wanted.size()]
		var creature: Creature = HybridCreature.new(first + i, kind) if hybrid and HybridCreature.has_base(kind) else Creature.new(first + i, kind)
		_place(creature.build(), i, black if shadow else material)
		print(first + i, " ", creature.species, " ", creature.pattern, " ", creature.eyes, " ", creature.hat, " ", creature.item)
	if out:
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out)
		get_tree().quit()


## `height` > 0 scales the mesh to that many units tall, so models of finer cubes show at the same size.
func _place(mesh: ArrayMesh, i: int, material: Material, height := 0.0) -> void:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	var box := mesh.get_aabb()
	if height > 0.0:
		node.scale = Vector3.ONE * height / box.size.y
		box = Transform3D(Basis.from_scale(node.scale), Vector3.ZERO) * box
	node.position = Vector3((i % _columns - (_columns - 1) / 2.0) * 58.0, ((_rows - 1) / 2.0 - i / _columns) * 70.0 - box.get_center().y, 0)
	node.rotation.y = 2.6 if "--back" in OS.get_cmdline_user_args() else -0.5
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--yaw="): node.rotation.y = float(arg.trim_prefix("--yaw="))
	add_child(node)
	if material is ShaderMaterial:
		add_child(_ground_shadow(node.position, box))


func _stage() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("faf4ea")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("fff6f0")
	env.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -28, 0)
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.45
	sun.shadow_blur = 2.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 700.0
	add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = _rows * 70.0
	camera.position = Vector3(0, 50, 300)
	camera.far = 900.0
	add_child(camera)
	camera.look_at(Vector3.ZERO)


## A soft dark patch under the feet, so the creature stands on something.
func _ground_shadow(at: Vector3, box: AABB) -> MeshInstance3D:
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(0.35, 0.22, 0.12, 0.55), Color(0.35, 0.22, 0.12, 0.28), Color(0.35, 0.22, 0.12, 0.0)])
	fade.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	var texture := GradientTexture2D.new()
	texture.gradient = fade
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_texture = texture
	var plane := PlaneMesh.new()
	plane.size = Vector2(50, 46)
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.material_override = material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at + Vector3(2, box.position.y - 0.3, 0)
	return node
