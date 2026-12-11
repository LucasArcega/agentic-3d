extends Node
## Autoload: rode qualquer cena com `-- --shot=caminho.png [--shot-delay=4]`
## para salvar um print e fechar. Usado para validar renderizações.
## `-- --no=sdfgi,voxelgi,...` desliga recursos para achar o que pesa (ver _apply_off).
## `-- --bench=10` mede desempenho: espera 5 s, mede N s e imprime FPS médio, 1% mais lento e tempo de GPU/CPU.

func _ready() -> void:
	var path := ""
	var delay := 4.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			path = a.trim_prefix("--shot=")
		elif a.begins_with("--shot-delay="):
			delay = a.trim_prefix("--shot-delay=").to_float()
	if "--tris" in OS.get_cmdline_user_args():
		_count_tris()
		return
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bench="):
			_bench(a.trim_prefix("--bench=").to_float())
			return
	if OS.has_feature("web"):
		# diagnóstico na web: index.html?no=sdfgi,trees,... desliga recursos (mesmas chaves de _apply_off)
		var q = JavaScriptBridge.eval("new URLSearchParams(location.search).get('no') || ''")
		if q is String and q != "":
			await get_tree().create_timer(1.0).timeout
			_apply_off(q.split(","))
	if path == "":
		return
	get_viewport().set_disable_input(true) # print determinístico: ignora mouse/teclado na janela
	await get_tree().create_timer(delay).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()

func _apply_off(list: PackedStringArray) -> void:
	var envs := get_tree().root.find_children("*", "WorldEnvironment", true, false)
	var env: Environment = (envs[0] as WorldEnvironment).environment if envs.size() > 0 else null
	for k in list:
		match k:
			"sdfgi": env.sdfgi_enabled = false
			"ssao": env.ssao_enabled = false
			"ssil": env.ssil_enabled = false
			"volfog": env.volumetric_fog_enabled = false
			"glow": env.glow_enabled = false
			"sky": env.sky.process_mode = Sky.PROCESS_MODE_AUTOMATIC
			"msaa": get_viewport().msaa_3d = Viewport.MSAA_DISABLED
			"taa": get_viewport().use_taa = false
			"dof":
				var a := (envs[0] as WorldEnvironment).camera_attributes as CameraAttributesPractical
				a.dof_blur_far_enabled = false
			"voxelgi":
				for n in get_tree().root.find_children("*", "VoxelGI", true, false): n.queue_free()
			"fogvol":
				for n in get_tree().root.find_children("*", "FogVolume", true, false): n.queue_free()
			"relief":
				for m in ["pedra", "telha", "rocha", "cantaria", "madeira", "metal", "sandstone", "sandstone_fine", "paving", "rock_desert", "sand"]:
					(load("res://shared/materials/%s.tres" % m) as ShaderMaterial).set_shader_parameter("relief_depth", 0.0)
			"grass":
				for n in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
					if n.visibility_range_end > 0.0: n.visible = false
			"trees":
				for n in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
					if n.visibility_range_end == 0.0: n.visible = false
			"shadows":
				for n in get_tree().root.find_children("*", "Light3D", true, false): n.shadow_enabled = false
			"omni":
				for n in get_tree().root.find_children("*", "OmniLight3D", true, false): n.visible = false
			"film":
				for n in get_tree().root.find_children("*", "MeshInstance3D", true, false):
					if n.get_parent() is Camera3D: n.visible = false
			"half": get_viewport().scaling_3d_scale = 0.5
			"scale60": get_viewport().scaling_3d_scale = 0.6
			"lowres", "lowres50":
				var w := get_window()
				w.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
				w.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
				w.content_scale_size = Vector2i(Vector2(w.size) * (0.5 if k == "lowres50" else 0.7))
			"treeshadow":
				for n in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
					n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"sun":
				for n in get_tree().root.find_children("*", "DirectionalLight3D", true, false): n.shadow_enabled = false
			"spots":
				for n in get_tree().root.find_children("*", "SpotLight3D", true, false): n.visible = false
			"terrainlod":
				pass

func _bench(seconds: float) -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--no="):
			await get_tree().process_frame
			_apply_off(a.trim_prefix("--no=").split(","))
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	await get_tree().create_timer(5.0).timeout
	var frames: Array[float] = []
	var gpu := 0.0
	var cpu := 0.0
	var t0 := Time.get_ticks_usec()
	var last := t0
	while Time.get_ticks_usec() - t0 < seconds * 1e6:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
	frames.sort()
	var n := frames.size()
	var avg := 0.0
	for f in frames:
		avg += f
	avg /= n
	var worst: float = frames[int(n * 0.99)]
	print("BENCH prims=%d draws=%d" % [Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("BENCH fps=%.1f  1%%lento=%.1f fps  frame=%.1f ms  gpu=%.1f ms  cpu_render=%.1f ms  gpu_device=%s" % [
		1000.0 / avg, 1000.0 / worst, avg, gpu / n, cpu / n, RenderingServer.get_video_adapter_name()])
	get_tree().quit()

## `-- --tris`: lista os maiores consumidores de triângulos (malhas x instâncias) e sai.
func _count_tris() -> void:
	await get_tree().create_timer(1.0).timeout
	var agg := {}
	var tot := 0
	for n in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var mesh: Mesh = null
		var inst := 1
		if n is MultiMeshInstance3D:
			mesh = n.multimesh.mesh
			inst = n.multimesh.instance_count
		elif n is MeshInstance3D:
			mesh = n.mesh
		if mesh == null:
			continue
		var t := 0
		for si in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(si)
			var idx = arr[Mesh.ARRAY_INDEX]
			t += (idx.size() if idx != null and idx.size() > 0 else arr[Mesh.ARRAY_VERTEX].size()) / 3
		var k := ("multimesh %d tris x inst" % t) if inst > 1 or n is MultiMeshInstance3D else str(n.name)
		agg[k] = agg.get(k, 0) + t * inst
		tot += t * inst
	var ks := agg.keys()
	ks.sort_custom(func(a, b): return agg[a] > agg[b])
	print("TRIS total=", tot)
	for k in ks.slice(0, 14):
		print("TRIS ", agg[k], "  ", k)
	get_tree().quit()
