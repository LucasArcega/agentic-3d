extends Node3D
## Cena de teste: flanges geradas pelo Sculta caindo com física num chão.
## Luz, céu e chão vêm de res://shared/studio.tscn (instanciado em main.tscn).
## Espaço = soltar mais flanges | R = reiniciar | arraste o mouse = girar a câmera

const FLANGE := preload("res://projetos/teste_flange/modelos/flange.glb")
const FLANGE_SIZE := Vector3(4.0, 0.4, 2.0) # glb do Sculta já vem em Y-up

var cam_pivot := Node3D.new()
var cam := Camera3D.new()
var auto_rotate := true

func _ready() -> void:
	randomize()
	_setup_camera()
	for i in 6:
		spawn_flange(Vector3(randf_range(-2, 2), 4.0 + i * 2.0, randf_range(-2, 2)))

func _setup_camera() -> void:
	add_child(cam_pivot)
	cam_pivot.add_child(cam)
	cam.position = Vector3(0, 7, 14)
	cam.look_at_from_position(cam.position, Vector3(0, 0.5, 0))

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

func _process(delta: float) -> void:
	if auto_rotate:
		cam_pivot.rotate_y(delta * 0.15)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		auto_rotate = false
		cam_pivot.rotate_y(-event.relative.x * 0.005)
	elif event is InputEventKey and event.pressed:
		if event.keycode == KEY_SPACE:
			spawn_flange(Vector3(randf_range(-2, 2), 10, randf_range(-2, 2)))
		elif event.keycode == KEY_R:
			get_tree().reload_current_scene()
