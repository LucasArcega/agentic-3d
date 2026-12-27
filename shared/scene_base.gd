class_name SceneBase
extends Node3D
## Base class for project scenes: everything every scene repeats, so a new scene only builds its content.
##
## Subclasses override the hooks (never _ready/_process/_unhandled_input):
##   _build()                    build the scene content (terrain, models, lights...)
##   _cine_build() -> Array      cinematic keys [[t, cam_pos, target, fov], ...] in world space (empty = none)
##   _on_cine_frame(pos, target) per-frame extras while the cinematic plays (sky, depth of field...)
##   _tick(dt)                   per-frame logic (flickering lights...)
##   _on_key(keycode) -> bool    extra keys; return true when handled
##
## Command line (after `--`), also read by the `Screenshot` autoload (--shot, --bench, --tris, --no):
##   --cam=yaw,pitch,dist[,fx,fy,fz]  fixed orbit framing; focus relative to `cam_origin`
##   --fov=deg                        vertical field of view (default 45; tools/plan_check.py prints the reference one)
##   --ortho=metres                   orthographic camera with this vertical extent (turnaround sheets). Godot drops
##                                    cast shadows and SSAO in orthographic views: prefer --tele
##   --tele=metres[,fov]              near-orthographic telephoto (fov 5 deg) with this vertical extent at the focus;
##                                    overrides the --cam distance and keeps shadows and SSAO (turnaround sheets).
##                                    To match a sheet use fov 1 to 1.5: at fov 5 a face 3 m in front grows 1.6%
##   --clay                           untextured surfaces (MaterialLibrary.clay): form stages of a reference match
##   --cine-t=seconds                 freeze the cinematic at this time
##   --bake-gi                        recompute cached GI/AO (see `bake_requested()`)
##   --mute                           start without music (M toggles it)
## Web URL: index.html?t=22 (= --cine-t), ?fps=0 (no frame cap), ?no=... (see screenshot.gd).
## Keys: C restarts the cinematic (and the music), M toggles music, drag = orbit, wheel = zoom.

## Web profile (Compatibility, usually an integrated GPU). Scenes cut cost under `if WEB`.
var WEB := RenderingServer.get_current_rendering_method() == "gl_compatibility"
## Window resolution on the web (scaling_3d_scale has no effect in Compatibility). 1.0 = off.
var web_resolution := 0.7
## Grain/vignette pass (`FilmFinish`).
var film_finish := true

# --- orbit camera
var cam := Camera3D.new()
var yaw := 0.35
var pitch := 0.1
var dist := 72.0
var focus := Vector3.ZERO
var cam_origin := Vector3.ZERO ## --cam= focus is relative to this point
var dist_limits := Vector2(8.0, 220.0)
var pitch_limits := Vector2(-0.6, 0.9)
var auto_orbit := 0.0 ## rad/s while the user has not touched the camera
var dragging := false

# --- cinematic (one continuous take, Catmull-Rom through the keys; loops)
var cine_keys: Array = []
var cine_on := true
var cine_t := 0.0
var cine_speed := 1.0
var handheld := true ## slight hand-held sway

# --- music
var music_path := ""
var music_db := -6.0
var music := AudioStreamPlayer.new()

var args: Array[String] = []
var _fps_t := 0.0

func _build() -> void:
	pass

func _cine_build() -> Array:
	return []

func _on_cine_frame(_pos: Vector3, _target: Vector3) -> void:
	pass

func _tick(_dt: float) -> void:
	pass

func _on_key(_keycode: Key) -> bool:
	return false

func _ready() -> void:
	_read_args()
	add_child(cam)
	cam.fov = 45
	_build()
	if "--clay" in args: # form phase of a reference match: no texture detail
		MaterialLibrary.clay(self)
	if WEB and web_resolution < 1.0: # after _build: the scene may change web_resolution
		var w := get_window()
		w.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		w.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
		w.size_changed.connect(_apply_web_resolution)
		_apply_web_resolution()
	if film_finish:
		FilmFinish.attach(cam)
	_start_music()
	for arg in args:
		if arg.begins_with("--cam="):
			var v := arg.trim_prefix("--cam=").split_floats(",")
			yaw = v[0]; pitch = v[1]; dist = v[2]
			if v.size() >= 6:
				focus = cam_origin + Vector3(v[3], v[4], v[5])
			cine_on = false
			auto_orbit = 0.0
		elif arg.begins_with("--fov="):
			cam.fov = arg.trim_prefix("--fov=").to_float()
		elif arg.begins_with("--ortho="): # orthographic, vertical extent in metres (turnaround sheets)
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = arg.trim_prefix("--ortho=").to_float()
		elif arg.begins_with("--cine-t="):
			cine_t = arg.trim_prefix("--cine-t=").to_float()
			cine_speed = 0.0
	for arg in args:
		if arg.begins_with("--tele="): # after --cam: it sets the distance
			var tv := arg.trim_prefix("--tele=").split_floats(",")
			cam.fov = tv[1] if tv.size() > 1 else 5.0
			dist = tv[0] / (2.0 * tan(deg_to_rad(cam.fov * 0.5)))
			for n in find_children("*", "DirectionalLight3D", true, false): # shadows still reach the subject from afar
				var sun := n as DirectionalLight3D
				sun.directional_shadow_max_distance = maxf(sun.directional_shadow_max_distance, dist + 25.0)
				if tv.size() > 1: # the subject sits at the far end of the range, where the default fade erases its shadow
					sun.directional_shadow_fade_start = 1.0
			cam.near = maxf(dist - 25.0, 0.05)
			cam.far = dist + 25.0
	cine_keys = _cine_build()
	if cine_keys.is_empty():
		cine_on = false
	if cine_on:
		_cine_apply()
	else:
		update_camera()

func _read_args() -> void:
	args.append_array(OS.get_cmdline_user_args())
	if OS.has_feature("web"):
		var t = JavaScriptBridge.eval("new URLSearchParams(location.search).get('t') || ''")
		if t is String and t != "":
			args.append("--cine-t=" + t)
		var fps = JavaScriptBridge.eval("new URLSearchParams(location.search).get('fps') || ''")
		if fps is String and fps != "":
			Engine.max_fps = fps.to_int()

## True when this run should recompute cached data (`-- --bake-gi`) or the cache is missing.
func bake_requested(cache_path: String) -> bool:
	return "--bake-gi" in args or not ResourceLoader.exists(cache_path)

## VoxelGI (desktop only) loaded from `cache_path`, or baked and saved there with `-- --bake-gi`.
func voxel_gi(cache_path: String, size: Vector3, center: Vector3, energy := 1.2, propagation := 0.75) -> VoxelGI:
	if WEB:
		return null
	var gi := VoxelGI.new()
	gi.subdiv = VoxelGI.SUBDIV_256
	gi.size = size
	gi.position = center
	add_child(gi)
	if not bake_requested(cache_path):
		gi.data = load(cache_path)
		return gi
	gi.bake()
	gi.data.energy = energy
	gi.data.propagation = propagation
	ResourceSaver.save(gi.data, cache_path)
	print("VoxelGI baked and saved to ", cache_path)
	return gi

func _apply_web_resolution() -> void:
	get_window().content_scale_size = Vector2i(Vector2(get_window().size) * web_resolution)

func _process(dt: float) -> void:
	if OS.has_feature("web"):
		_fps_t += dt
		if _fps_t > 1.0: # visible in the browser console: window.godotFps / window.godotPerf
			_fps_t = 0.0
			JavaScriptBridge.eval("window.godotFps=%d;window.godotPerf='draws=%d prims=%d objs=%d proc=%.1fms'" % [
				Engine.get_frames_per_second(),
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
				Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
				Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	if cine_on:
		cine_t += dt * cine_speed
		_cine_apply()
	elif auto_orbit != 0.0:
		yaw += auto_orbit * dt
		update_camera()
	_tick(dt)

# --- camera --------------------------------------------------------------------------------

func update_camera() -> void:
	var off := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * dist
	cam.position = focus + off
	cam.look_at(focus)

static func catmull_rom(p0, p1, p2, p3, t: float):
	var t2 := t * t
	var t3 := t2 * t
	return 0.5 * ((2.0 * p1) + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (3.0 * p1 - p0 - 3.0 * p2 + p3) * t3)

## Total cinematic length in seconds (0 without keys).
func cine_length() -> float:
	return cine_keys[-1][0] if not cine_keys.is_empty() else 0.0

func _cine_apply() -> void:
	var keys := cine_keys
	cine_t = fposmod(cine_t, cine_length()) # loops together with the music
	var i := 0
	while i < keys.size() - 2 and cine_t > keys[i + 1][0]:
		i += 1
	var k1: Array = keys[i]
	var k2: Array = keys[i + 1]
	var k0: Array = keys[maxi(i - 1, 0)]
	var k3: Array = keys[mini(i + 2, keys.size() - 1)]
	var f := clampf((cine_t - k1[0]) / (k2[0] - k1[0]), 0.0, 1.0)
	if i == 0:
		f = f * f * (2.0 - f) * 0.5 + f * 0.5 # ease out of rest
	var pos: Vector3 = catmull_rom(k0[1], k1[1], k2[1], k3[1], f)
	var target: Vector3 = catmull_rom(k0[2], k1[2], k2[2], k3[2], f)
	cam.fov = catmull_rom(k0[3], k1[3], k2[3], k3[3], f)
	# equivalent orbit state: a click/wheel takes over from here without a jump
	var off := pos - target
	focus = target
	dist = off.length()
	yaw = atan2(off.x, off.z)
	pitch = asin(clampf(off.y / dist, -1.0, 1.0))
	cam.position = pos
	cam.look_at(target)
	if handheld:
		var w := Time.get_ticks_msec() * 0.001
		cam.rotate_object_local(Vector3.UP, sin(w * 0.37) * 0.004)
		cam.rotate_object_local(Vector3.RIGHT, sin(w * 0.53 + 1.3) * 0.003)
	_on_cine_frame(pos, target)

## Restart the cinematic from 0 (and the music, so cuts stay on the same bars).
func cine_restart() -> void:
	if cine_keys.is_empty():
		return
	cine_on = true
	cine_t = 0.0
	cine_speed = 1.0
	if music.playing and not music.stream_paused:
		music.play(0.0)

# --- music ---------------------------------------------------------------------------------

func _start_music() -> void:
	if music_path == "":
		return
	var stream := load(music_path) as AudioStreamMP3
	stream.loop = true
	music.stream = stream
	music.volume_db = music_db
	add_child(music)
	if not "--mute" in args:
		music.play() # on the web the browser only allows sound after the first click/key

func toggle_music() -> void:
	if music.stream == null:
		return
	if music.playing or music.stream_paused:
		music.stream_paused = not music.stream_paused
	else:
		music.play() # started with --mute

# --- input ---------------------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if _on_key(event.keycode):
			return
		if event.keycode == KEY_M:
			toggle_music()
			return
		if event.keycode == KEY_C:
			cine_restart()
			return
	if event is InputEventMouseButton and event.pressed:
		cine_on = false # the user takes the camera from where the cinematic was
		auto_orbit = 0.0
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(dist_limits.x, dist * 0.9)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(dist_limits.y, dist * 1.1)
		update_camera()
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.005
		pitch = clampf(pitch - event.relative.y * 0.004, pitch_limits.x, pitch_limits.y)
		update_camera()
