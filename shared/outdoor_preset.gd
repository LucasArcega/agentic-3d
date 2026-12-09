extends Node3D
## Outdoor presets: adds the valley mist (FogVolume) only where the renderer supports it.
## The web renderer (Compatibility) has no FogVolume; there the Environment's height fog plays that role.

@export var valley_mist := true
@export var mist_size := Vector3(440, 26, 440)
@export var mist_center_y := 2.0
@export var mist_density := 0.012
@export var mist_albedo := Color(0.42, 0.4, 0.58)

## Animatable nightfall (timelapse): set_dusk(0) = preset as is; 1 = night with stars and a faint moon.
## The sun sinks on the same azimuth down to sun_night_pitch (below the horizon); sky and ambient darken together.
@export var sun_night_pitch := 0.12
@export var sun_set_color := Color(1.0, 0.42, 0.18)
@export var ambient_night := 0.12
@export var moon_energy := 0.12

var _sun: DirectionalLight3D
var _moon: DirectionalLight3D
var _env: Environment
var _sky: ShaderMaterial
var _base := {}
var dusk := 0.0

func set_dusk(t: float) -> void:
	t = clampf(t, 0.0, 1.0)
	if _sun == null or is_equal_approx(t, dusk):
		return
	dusk = t
	var r: Vector3 = _base.sun_rot
	# sun: reaches the horizon at ~60% of the time, reddens and fades out
	_sun.rotation = Vector3(lerpf(r.x, sun_night_pitch, t), r.y, r.z)
	var fade := 1.0 - smoothstep(0.35, 0.62, t)
	_sun.light_energy = _base.sun_energy * fade
	_sun.light_color = (_base.sun_color as Color).lerp(sun_set_color, smoothstep(0.0, 0.5, t))
	_sun.shadow_enabled = _base.sun_shadow and fade > 0.01
	_moon.light_energy = moon_energy * smoothstep(0.5, 1.0, t)
	_moon.visible = _moon.light_energy > 0.001
	_env.ambient_light_energy = lerpf(_base.ambient, ambient_night, smoothstep(0.1, 0.9, t))
	_env.fog_light_color = (_base.fog_color as Color).lerp(Color(0.05, 0.04, 0.1), smoothstep(0.2, 0.9, t))
	if _sky:
		_sky.set_shader_parameter("night", smoothstep(0.3, 1.0, t))

func _setup_dusk() -> void:
	_sun = get_node_or_null("Sun")
	var we := find_children("*", "WorldEnvironment", true, false)
	if _sun == null or we.is_empty():
		return
	_env = (we[0] as WorldEnvironment).environment.duplicate() # the scene can animate without touching the .tres
	(we[0] as WorldEnvironment).environment = _env
	if _env.sky and _env.sky.sky_material is ShaderMaterial:
		_env.sky = _env.sky.duplicate()
		_sky = (_env.sky.sky_material as ShaderMaterial).duplicate()
		_env.sky.sky_material = _sky
	_base = {sun_rot = _sun.rotation, sun_energy = _sun.light_energy, sun_color = _sun.light_color,
		sun_shadow = _sun.shadow_enabled, ambient = _env.ambient_light_energy, fog_color = _env.fog_light_color}
	# moon: faint bluish light, no shadow, high on the side opposite the sun (only shows at night)
	_moon = DirectionalLight3D.new()
	_moon.name = "Moon"
	_moon.rotation = Vector3(-0.9, _base.sun_rot.y + PI * 0.8, 0)
	_moon.light_color = Color(0.55, 0.65, 1.0)
	_moon.light_energy = 0.0
	_moon.visible = false
	_moon.shadow_enabled = false
	_moon.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(_moon)

func _ready() -> void:
	_setup_dusk()
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		# web: the animated sky stays in the background, but sky reflections (radiance) are computed only once
		var we := find_children("*", "WorldEnvironment", true, false)
		if we.size() > 0 and (we[0] as WorldEnvironment).environment.sky:
			var sky := (we[0] as WorldEnvironment).environment.sky
			sky.process_mode = Sky.PROCESS_MODE_QUALITY
			# sun shadow: 2 cascades and shorter range (each cascade redraws the scene)
			for l in find_children("*", "DirectionalLight3D", true, false):
				(l as DirectionalLight3D).directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
				(l as DirectionalLight3D).directional_shadow_max_distance = 220.0
			if sky.sky_material is ShaderMaterial:
				(sky.sky_material as ShaderMaterial).set_shader_parameter("cloud_octaves", 3)
		return
	if not valley_mist:
		return
	var mat := FogMaterial.new()
	mat.density = mist_density
	mat.albedo = mist_albedo
	mat.height_falloff = 0.15
	mat.edge_fade = 0.3
	var fv := FogVolume.new()
	fv.name = "ValleyMist"
	fv.size = mist_size
	fv.material = mat
	fv.position.y = mist_center_y
	add_child(fv)
