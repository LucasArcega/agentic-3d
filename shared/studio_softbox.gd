extends Node3D
## Photo studio preset for interiors and furniture: one large softbox up and to the left of the camera, a weak fill on
## the right, a concrete floor. On Forward+ the softboxes are real area lights (soft contact shadows) with SDFGI
## bounce; elsewhere directional lights stand in for them. Subject at the origin, camera on +z.

@export var key_position := Vector3(-2.3, 4.0, 1.5)
@export var key_target := Vector3(0.0, 0.5, -0.1)
@export var key_size := Vector2(2.4, 1.8)
@export var key_energy := 9.0
@export var key_color := Color(1.0, 0.975, 0.945)
@export var fill_position := Vector3(3.4, 2.4, 3.6)
@export var fill_size := Vector2(2.0, 2.0)
@export var fill_energy := 2.8
@export var fill_color := Color(0.95, 0.97, 1.0)
@export var bounce := true

var forward_plus := RenderingServer.get_current_rendering_method() == "forward_plus"

func _ready() -> void:
	_softbox("Key", key_position, key_size, key_energy, key_color, true)
	_softbox("Fill", fill_position, fill_size, fill_energy, fill_color, false)
	if forward_plus and bounce:
		var env := ($WorldEnvironment as WorldEnvironment).environment
		env.sdfgi_enabled = true
		env.sdfgi_min_cell_size = 0.05
		env.sdfgi_energy = 0.45 # full bounce tints dark upholstery with the colour of the rug
		env.sdfgi_cascades = 4
		env.sdfgi_use_occlusion = true

func _softbox(label: String, pos: Vector3, size: Vector2, energy: float, color: Color, shadow: bool) -> void:
	var light: Light3D
	if forward_plus:
		var area := AreaLight3D.new()
		area.area_size = size
		area.area_range = 14.0
		area.light_energy = energy
		light = area
	else:
		light = DirectionalLight3D.new()
		light.light_energy = energy * 0.12
	light.name = label
	light.light_color = color
	light.shadow_enabled = shadow
	add_child(light)
	light.look_at_from_position(pos, key_target)
