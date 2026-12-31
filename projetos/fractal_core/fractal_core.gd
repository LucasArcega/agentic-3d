extends SceneBase
## "Fractal Core - Post Mortem" album cover as an explorable space (realism level 4, desktop only).
## From the start position the layers line up as the cover; moving away pulls them apart. Light comes from
## res://shared/void_cold.tscn; models from modelos/fractal_core_gen.py (same camera numbers there).
## Drag = orbit | wheel = zoom | WASD + Q/E = fly | 1 = cover | 2 = core | 3 = side

const DIR := "res://projetos/fractal_core/gerado/"
const MODELS := ["core", "mantles", "blades", "shards"] # lettering.glb stays out of the scene (user decision)
const COVER_FOCUS := Vector3(-0.05, -0.25, 0.0)
const COVER_DIST := 27.475
const VIEWS := { # yaw, pitch, dist, focus
	KEY_1: [0.0, 0.0, COVER_DIST, COVER_FOCUS],
	KEY_2: [0.0, 0.05, 11.0, Vector3(0, 0, -1)],
	KEY_3: [1.05, 0.12, 22.0, Vector3(0, 0, -2)],
}
const ARMS := 26 # spiral rows of spheres
const PER_ARM := 38
const MOUTH := Vector2(-0.42, -0.2) # the rows wind around the mist, not around the light point
const FLY_SPEED := 7.0

var spheres := MultiMesh.new()
var flow := 0.0
var still := false
var sheets: Array[ShaderMaterial] = []

func _build() -> void:
	film_finish = false
	focus = COVER_FOCUS
	dist = COVER_DIST
	yaw = 0.0
	pitch = 0.0
	cam.fov = 40.0
	cam.near = 0.05
	cam.far = 200.0
	dist_limits = Vector2(0.5, 60.0)
	pitch_limits = Vector2(-1.4, 1.4)
	for a in args:
		still = still or a.begins_with("--shot=")
	var light_of := {"glass_shard": "veil.png", "veil_back": "veil_far.png"}
	for sheet: String in light_of: # the light the sheets carry belongs to this project, not to the library
		var glass := MaterialLibrary.get_material(sheet) as ShaderMaterial
		glass.set_shader_parameter("image", load(DIR + light_of[sheet]))
		sheets.append(glass) # an unreferenced resource leaves the cache and apply() would load a blank one
	for m in MODELS:
		var node: Node3D = load(DIR + m + ".glb").instantiate()
		node.name = m
		add_child(node)
		MaterialLibrary.apply(node)
		if m in ["blades", "shards"]: # glass would stamp hard shadows on the core
			for mi in node.find_children("*", "MeshInstance3D", true, false):
				(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for horn in ["brow_left", "brow_right"]: # the cover has no shadow of the horns across the wings
		(find_child(horn, true, false) as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_build_core_light()
	for a in args: # --only=core,mantles isolates pieces in the form stages
		if a.begins_with("--only="):
			var keep := a.trim_prefix("--only=").split(",")
			for m in MODELS:
				(get_node(m) as Node3D).visible = m in keep
			if not "spheres" in keep:
				return
	_build_spheres()

## The light everything converges to: a lamp in the mouth of the tunnel grazes the lobes and caps, a small warm one
## deep inside lights the tips, and both show in the haze.
func _build_core_light() -> void:
	_lamp(Vector3(0, 0, 1.4), Color(1.0, 0.96, 0.92), 3.0, 9.0, true)
	if "--clay" in args: # form stages are measured without glow
		return
	_lamp(Vector3(0, 0, -2.2), Color(1.0, 0.9, 0.84), 1.0, 4.0, false)
	_glow("light_flare", _at_cover(Vector2(-0.02, 0.02), -2.6), 1.5)
	_glow("light_mist", _at_cover(MOUTH, -3.0), 1.1)
	if WEB:
		return
	var haze := FogVolume.new()
	haze.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
	haze.size = Vector3(11, 8, 9)
	haze.position = Vector3(0, 0, 0.5)
	var fog := FogMaterial.new()
	fog.density = 0.008
	fog.albedo = Color(0.8, 0.86, 0.92)
	fog.edge_fade = 0.8
	haze.material = fog
	add_child(haze)

func _lamp(at: Vector3, tone: Color, energy: float, reach: float, shadow: bool) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = at
	lamp.light_color = tone
	lamp.light_energy = energy
	lamp.shadow_enabled = shadow
	lamp.shadow_bias = 0.05
	lamp.shadow_normal_bias = 1.5
	lamp.light_size = 0.3
	lamp.omni_range = reach
	lamp.omni_attenuation = 1.4
	add_child(lamp)

func _glow(material: String, at: Vector3, size: float) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	quad.material = MaterialLibrary.get_material(material)
	var node := MeshInstance3D.new()
	node.name = material
	node.mesh = quad
	node.position = at
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)

## Point at depth z that the cover camera sees at `p` of the z = 0 plane (same unprojection as the generator).
func _at_cover(p: Vector2, z: float) -> Vector3:
	var eye := Vector3(-0.05, -0.25, COVER_DIST)
	return eye + (Vector3(p.x, p.y, 0.0) - eye) * ((eye.z - z) / eye.z)

func _build_spheres() -> void:
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 24
	ball.rings = 12
	ball.material = MaterialLibrary.get_material("bead")
	spheres.transform_format = MultiMesh.TRANSFORM_3D
	spheres.use_colors = true
	spheres.mesh = ball
	spheres.instance_count = ARMS * PER_ARM
	var node := MultiMeshInstance3D.new()
	node.name = "spheres"
	node.multimesh = spheres
	node.custom_aabb = AABB(Vector3(-14, -14, -16), Vector3(28, 28, 24))
	add_child(node)
	_place_spheres()

## Self-similar rows: one step along the arm multiplies radius and size, so sliding by a whole step loops for ever.
func _place_spheres() -> void:
	for a in ARMS:
		for i in PER_ARM:
			var s := i + 1.0 - flow
			var r := 0.13 * pow(1.125, s)
			var ang := TAU * a / ARMS + s * 0.07
			var mouth := MOUTH * exp(-r / 0.7)
			var p := Vector2(cos(ang) * r * 1.12, sin(ang) * r * 0.92) + mouth
			var z := -11.0 * exp(-r / 0.95) + 0.9 - 0.12 * r + 1.5 * exp(-pow(r / 3.4, 4.0)) # clear of the wings
			var size := 0.021 * pow(r, 0.85) + 0.004
			var fade := clampf(minf(s, PER_ARM - s) * 0.7, 0.001, 1.0)
			var k := (COVER_DIST - z) / COVER_DIST
			var dim := lerpf(1.0, 0.3, smoothstep(3.0, 9.0, r)) # the rows sink into the dark
			var i_all := a * PER_ARM + i
			spheres.set_instance_transform(i_all, Transform3D(Basis.from_scale(Vector3.ONE * size * k * 1.55 * fade), _at_cover(p, z)))
			spheres.set_instance_color(i_all, Color(dim, dim, dim, 0.9 * exp(-r / 1.1)))

func _tick(dt: float) -> void:
	if spheres.instance_count > 0 and not still:
		flow = fposmod(flow + dt * 0.25, 1.0)
		_place_spheres()
	var move := Vector3(
		float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)),
		float(Input.is_key_pressed(KEY_E)) - float(Input.is_key_pressed(KEY_Q)),
		float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	if move != Vector3.ZERO and not still:
		focus += cam.basis * move.normalized() * FLY_SPEED * dt
		update_camera()

func _on_key(keycode: Key) -> bool:
	if not VIEWS.has(keycode):
		return false
	var v: Array = VIEWS[keycode]
	var turn := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	turn.tween_property(self, "yaw", v[0], 1.6)
	turn.tween_property(self, "pitch", v[1], 1.6)
	turn.tween_property(self, "dist", v[2], 1.6)
	turn.tween_property(self, "focus", v[3], 1.6)
	turn.tween_method(func(_t: float) -> void: update_camera(), 0.0, 1.0, 1.6)
	return true
