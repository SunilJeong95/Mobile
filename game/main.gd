extends Node3D
## Voxel character test: drag to turn the pet, tap to make it hop.
## `-- --shots=DIR` saves still views and quits; `-- --demo` plays a fixed turntable for recording.

var pet: MosBaby
var _pivot := Node3D.new()
var _dragged := 0.0
var _demo := false
var _clock := 0.0


func _ready() -> void:
	_build_stage()
	add_child(_pivot)
	pet = MosBaby.new()
	_pivot.add_child(pet)
	_pivot.rotation.y = -0.35
	for arg in OS.get_cmdline_user_args():
		if arg == "--demo":
			_demo = true
		elif arg.begins_with("--shots="):
			_save_shots(arg.trim_prefix("--shots="))


func _process(delta: float) -> void:
	_clock += delta
	if _demo:
		_pivot.rotation.y = -0.35 + TAU * smoothstep(3.0, 7.5, _clock)
		if (_clock > 1.2 and _clock - delta <= 1.2) or (_clock > 7.8 and _clock - delta <= 7.8):
			pet.hop()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_dragged = 0.0
		elif _dragged < 12.0:
			pet.hop()
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_dragged += event.relative.length()
		_pivot.rotation.y += event.relative.x * 0.01


func _build_stage() -> void:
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
	sun.light_color = Color("fffaf2")
	sun.light_energy = 0.75
	sun.shadow_enabled = true
	sun.shadow_blur = 4.0
	sun.shadow_opacity = 0.8
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 260.0
	add_child(sun)

	var floor_mesh := CylinderMesh.new()
	floor_mesh.top_radius = 34.0
	floor_mesh.bottom_radius = 34.0
	floor_mesh.height = 3.0
	floor_mesh.radial_segments = 96
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("eadfcf")
	mat.roughness = 1.0
	var ground := MeshInstance3D.new()
	ground.mesh = floor_mesh
	ground.material_override = mat
	ground.position.y = -1.5
	add_child(ground)

	var camera := Camera3D.new()
	camera.fov = 24.0
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.far = 400.0
	add_child(camera)
	camera.look_at_from_position(Vector3(0, 32, 160), Vector3(0, 22, 0))


func _save_shots(dir: String) -> void:
	for view: Array in [["front", 0.0], ["three_quarter", -0.6], ["side", -PI / 2], ["back", PI]]:
		_pivot.rotation.y = view[1]
		await _shoot(dir.path_join(view[0] + ".png"))
	_pivot.rotation.y = -0.35
	pet.hop()
	while pet.hop_time < 0.3:
		await get_tree().process_frame
	await _shoot(dir.path_join("hop.png"))
	print("triangles: ", pet.triangle_count())
	get_tree().quit()


func _shoot(path: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
