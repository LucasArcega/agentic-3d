extends SceneBase
## Test scene: Sculta-generated flanges falling with physics onto a floor.
## Light, sky and floor come from res://shared/studio.tscn (instanced in main.tscn).
## Space = drop more flanges | R = restart | drag = orbit (stops the auto rotation) | wheel = zoom

const FLANGE := preload("res://projetos/teste_flange/modelos/flange.glb")
const FLANGE_SIZE := Vector3(4.0, 0.4, 2.0) # Sculta glb is already Y-up

func _build() -> void:
	if args.any(func(a): return a.begins_with("--shot")):
		seed(7) # same drop on every validation shot
	else:
		randomize()
	film_finish = false
	web_resolution = 1.0
	focus = Vector3(0, 0.5, 0)
	dist = Vector3(0, 6.5, 14).length()
	pitch = atan2(6.5, 14.0)
	yaw = 0.0
	dist_limits = Vector2(4.0, 60.0)
	auto_orbit = 0.15
	for i in 6:
		spawn_flange(Vector3(randf_range(-2, 2), 4.0 + i * 2.0, randf_range(-2, 2)))

func spawn_flange(pos: Vector3) -> void:
	var body := RigidBody3D.new()
	body.mass = 2.0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = FLANGE_SIZE
	shape.shape = box
	body.add_child(shape)
	body.add_child(FLANGE.instantiate())
	body.position = pos
	body.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
	add_child(body)

func _on_key(keycode: Key) -> bool:
	if keycode == KEY_SPACE:
		spawn_flange(Vector3(randf_range(-2, 2), 10, randf_range(-2, 2)))
		return true
	if keycode == KEY_R:
		get_tree().reload_current_scene()
		return true
	return false
