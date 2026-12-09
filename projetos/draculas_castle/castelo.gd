extends Node3D
## Cenário externo: castelo no alto de um morro ao entardecer, iluminado por holofotes,
## cercado por floresta de pinheiros. Céu/névoa/lua vêm de res://shared/outdoor_dusk_purple.tscn.
## Arraste o mouse = girar a câmera | rodinha = zoom

const CASTELO := preload("res://projetos/draculas_castle/modelos/castelo.glb")
const ROCKS := preload("res://assets/models/rock_moss_set_01/rock_moss_set_01_1k.gltf")
# Perfil web (Compatibility, muitas vezes GPU integrada): menos árvores/vegetação, sem sombras de luzes
# pontuais, relevo com menos passos e resolução 3D reduzida. O desktop fica com tudo.
var WEB := RenderingServer.get_current_rendering_method() == "gl_compatibility"
var TREE_COUNT := 550 if WEB else 2200

# relevo com erosão gerado por tools/gen_terrain.py
const DIR := "res://projetos/draculas_castle/"
var terrain := TerrainData.load_file(DIR + "gerado/terrain.bin")
var PLATEAU := terrain.plateau
var TERRAIN_SIZE := terrain.size
var top_y := terrain.top_y
var castle_box := AABB()
var path_img: Image # trilha (gerado/terrain_path.png): nada de árvore, pedra ou mato em cima
var flames: Array[OmniLight3D] = []
var candles: Array[OmniLight3D] = []
var rng := RandomNumberGenerator.new()

var cam := Camera3D.new()
var yaw := 0.35
var pitch := 0.1
var dist := 72.0
var focus := Vector3.ZERO
var dragging := false

# --- Cinemática: tomada única de 60 s = um ciclo da trilha (C reinicia; clique/rodinha assume o controle) ---
# Uma trajetória contínua (Catmull-Rom em mundo: posição da câmera e ponto olhado), sem cortes:
# aproximação do vale ao portão → grua pela torre até o sol atrás das ameias → sobe acima dos telhados e
# varre o horizonte do pôr do sol → recua até a silhueta enquanto anoitece. O sol fica na direção yaw ≈ 0,66.
# Chaves (t em segundos reais):
#  órbita: [t, yaw, pitch, distância, foco relativo ao topo do morro, fov]
#  olhar:  [t, câmera relativa ao topo, giro a partir da direção do sol, inclinação, fov] (olha para longe)
const CINE_KEYS := [
	[0.0, -0.3, 0.24, 150.0, Vector3(0, 6, 0), 50.0],
	[6.0, -0.05, 0.20, 115.0, Vector3(2, 6, 0), 46.0],
	[12.0, 0.30, 0.11, 58.0, Vector3(4, 7, 2), 42.0],
	[17.0, 0.52, 0.05, 26.0, Vector3(9, 4.5, 5), 38.0],
	[22.0, 0.66, 0.02, 12.5, Vector3(13.5, 2.6, 5.5), 34.0], # portão com os lampiões
	[28.0, 0.72, -0.06, 30.0, Vector3(6, 12, 2), 38.0], # grua pela torre
	[34.0, 0.66, -0.12, 52.0, Vector3(3, 26, 0), 36.0], # sol atrás das ameias
	[40.0, Vector3(34, 30, 30), 0.75, -0.02, 30.0], # na altura das torres, olhando as serras
	[46.0, Vector3(30, 32, 26), -0.45, -0.03, 30.0], # varre o horizonte, passa pelas torres e pelo sol
	[52.0, 0.80, 0.06, 80.0, Vector3(4, 13, 0), 34.0], # recua até a silhueta
	[60.0, 0.76, 0.07, 110.0, Vector3(4, 14, 0), 32.0], # noite
]
const CINE_DUSK := Vector2(44.0, 60.0) # anoitecer (preset set_dusk) entre esses segundos
var cine_keys: Array = [] # [t, câmera, alvo, fov] em mundo
var cine_on := true
var cine_t := 0.0 # segundos reais desde o início do ciclo
var cine_speed := 1.0
var dof_base := -1.0
@onready var sky_preset := $OutdoorDuskPurple

func _ready() -> void:
	rng.seed = 7
	if WEB:
		# scaling_3d_scale não tem efeito no Compatibility: reduz a resolução da janela inteira (70%)
		get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
		get_window().size_changed.connect(_web_resolution)
		_web_resolution()
		(MaterialLibrary.get_material("terreno") as ShaderMaterial).set_shader_parameter("lite", true)
		for m in ["pedra", "reboco", "telha", "rocha", "cantaria", "madeira", "metal"]:
			(MaterialLibrary.get_material(m) as ShaderMaterial).set_shader_parameter("relief_steps", 6)
	_build_terrain()
	_place_castle()
	_build_castle_life()
	_build_forest()
	_build_rocks()
	_build_ground_cover()
	_build_village_lights()
	_build_floodlights()
	focus = Vector3(3, top_y + 8, 0)
	add_child(cam)
	cam.fov = 45
	FilmFinish.attach(cam)
	_bake_gi()
	_start_music()
	# enquadramento por linha de comando (prints): -- --cam=yaw,pitch,dist[,fx,fy,fz relativo ao topo]
	# -- --cine-t=segundos congela a cinemática nesse instante (prints de teste)
	var args: Array[String] = []
	args.append_array(OS.get_cmdline_user_args())
	if OS.has_feature("web"): # na web: index.html?t=14 congela a cinemática (medições)
		var t = JavaScriptBridge.eval("new URLSearchParams(location.search).get('t') || ''")
		if t is String and t != "":
			args.append("--cine-t=" + t)
		var fps = JavaScriptBridge.eval("new URLSearchParams(location.search).get('fps') || ''")
		if fps is String and fps != "": # ?fps=0 tira o limite (diagnóstico)
			Engine.max_fps = fps.to_int()
	for arg in args:
		if arg.begins_with("--cam="):
			var v := arg.trim_prefix("--cam=").split_floats(",")
			yaw = v[0]; pitch = v[1]; dist = v[2]
			if v.size() >= 6:
				focus = Vector3(v[3], top_y + v[4], v[5])
			cine_on = false
		elif arg.begins_with("--cine-t="):
			cine_t = arg.trim_prefix("--cine-t=").to_float()
			cine_speed = 0.0
	if cine_on:
		_cine_apply()
	else:
		_update_camera()

# --- Relevo -------------------------------------------------------------------

func height(x: float, z: float) -> float:
	return terrain.height(x, z)

## Intensidade da trilha (0..1) no ponto do mundo.
func on_path(x: float, z: float) -> float:
	var u := clampi(int((x / TERRAIN_SIZE + 0.5) * path_img.get_width()), 0, path_img.get_width() - 1)
	var v := clampi(int((z / TERRAIN_SIZE + 0.5) * path_img.get_height()), 0, path_img.get_height() - 1)
	return path_img.get_pixel(u, v).r

func _build_terrain() -> void:
	var mesh := MeshInstance3D.new()
	mesh.mesh = terrain.build_mesh(2 if WEB else 1)
	var tm := MaterialLibrary.get_material("terreno") as ShaderMaterial
	tm.set_shader_parameter("flow_map", load(DIR + "gerado/terrain_flow.png")) # escoamento deste relevo
	var path_tex: Texture2D = load(DIR + "gerado/terrain_path.png")
	tm.set_shader_parameter("path_map", path_tex)
	path_img = path_tex.get_image()
	if path_img.is_compressed():
		path_img.decompress()
	mesh.material_override = tm
	add_child(mesh)

# --- Castelo --------------------------------------------------------------------

func _place_castle() -> void:
	var c := CASTELO.instantiate()
	c.position = Vector3(0, top_y, 0)
	add_child(c)
	# imperfeição nas paredes/telhados + UV das janelas (interior falso); devolve as janelas acesas
	ArchDetail.edge_scale = 2.0 if WEB else 1.0
	var lit_windows := ArchDetail.process(c)
	MaterialLibrary.apply(c) # mat("pedra"/"telha"/"janela") do Sculta -> materiais de shared/materials
	# luz das janelas vazando para fora: peitoril, parede e (no térreo) o chão ganham poças de luz quente.
	# Web: só as 4 mais baixas (as que iluminam o chão), sem sombra.
	var ws := lit_windows.duplicate()
	ws.sort_custom(func(a, b): return (a[0] as Vector3).y < (b[0] as Vector3).y)
	if WEB:
		ws = ws.slice(0, 4)
	for i in ws.size():
		var w: Array = ws[i]
		var low := (w[0] as Vector3).y < top_y + 5.0
		var lamp := OmniLight3D.new()
		lamp.light_color = Color(1.0, 0.6, 0.3)
		lamp.light_energy = 1.1 if low else 0.8
		lamp.omni_range = 6.0 if low else 3.6
		lamp.omni_attenuation = 1.4
		lamp.position = (w[0] as Vector3) + (w[1] as Vector3) * (1.3 if low else 1.6) - Vector3(0, 0.2, 0)
		add_child(lamp)
		if i % 3 == 1: # algumas tremulam como vela/lareira por trás do vidro
			candles.append(lamp)
	for mi in c.find_children("*", "MeshInstance3D", true, false):
		var box: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		castle_box = box if castle_box.size == Vector3.ZERO else castle_box.merge(box)
	castle_box = castle_box.grow(1.0)
	_castle_ao(c)

# Oclusão em volume do castelo (cantos, beirais, contato com o chão): cache em gerado/, recalculado com --bake-gi
const AO_CACHE := "res://projetos/draculas_castle/gerado/castelo_ao.res"
const AO_VOXEL := 0.5
const AO_MATS := ["reboco", "pedra", "cantaria", "telha", "rocha", "madeira"]

func _castle_ao(c: Node3D) -> void:
	var tex: ImageTexture3D
	if ResourceLoader.exists(AO_CACHE) and not "--bake-gi" in OS.get_cmdline_user_args():
		tex = load(AO_CACHE)
	else:
		var box := castle_box
		box.position.y = top_y - 1.0
		box.size.y = castle_box.end.y - box.position.y
		tex = await AOVolume.bake(self, c.find_children("*", "MeshInstance3D", true, false), box, AO_VOXEL, height)
		tex.set_meta("box", box)
		ResourceSaver.save(tex, AO_CACHE)
		print("AOVolume salvo em ", AO_CACHE)
	AOVolume.apply(AO_MATS, tex, tex.get_meta("box"), AO_VOXEL)

# --- Detalhes de vida: bandeira, lampiões com chama, hera nas torres ------------------------
# Coordenadas do Sculta (x, y, z) viram Godot (x, topo + z, -y).

func _build_castle_life() -> void:
	# bandeira no mastro do mirante do donjon (Sculta (-5, -1), topo do mastro em z = 28.6)
	var flag := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(2.2, 1.3)
	pm.orientation = PlaneMesh.FACE_Z
	pm.subdivide_width = 28
	pm.subdivide_depth = 10
	var fm := ShaderMaterial.new()
	fm.shader = preload("res://shared/materials/bandeira.gdshader")
	pm.material = fm
	flag.mesh = pm
	flag.position = Vector3(-5 + 1.14, top_y + 27.75, 1)
	add_child(flag)
	# lampiões ao lado do portão: luz quente com sombra e chama tremulando (_process)
	for x in [11.95, 15.05]:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.58, 0.24)
		l.light_energy = 1.6
		l.omni_range = 7.0
		l.shadow_enabled = not WEB
		l.shadow_bias = 0.12
		l.shadow_normal_bias = 2.0
		l.light_volumetric_fog_energy = 1.5
		l.position = Vector3(x, top_y + 3.1, 6.05)
		add_child(l)
		flames.append(l)
	# fumaça saindo de duas chaminés (Sculta (5,4; 0,8) e (11,2; 5,4), topo da capa)
	_chimney_smoke(Vector3(5.4, top_y + 18.2, -0.8))
	_chimney_smoke(Vector3(11.2, top_y + 14.0, -5.4))
	# hera subindo pelas torres redondas (a da frente pula a faixa das janelas)
	_ivy_on_tower(Vector3(7, top_y, 4), 2.4, 3.0, 2.6, 2200, 0.22, 6.0, 13.0)
	_ivy_on_tower(Vector3(-9, top_y, -4), 1.6, 2.05, 2.0, 900, -1.0, 4.0, 9.0)

func _chimney_smoke(pos: Vector3) -> void:
	var tex := GradientTexture2D.new() # mancha redonda e macia (sem arquivo)
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(0.5, 0.0)
	tex.width = 64
	tex.height = 64
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.55))
	tex.gradient = g
	var m := StandardMaterial3D.new()
	# transparente desenhado DEPOIS do quadro do FilmFinish (que copia a tela antes da passada transparente
	# e a cobre inteira): sem a prioridade alta a fumaça some
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.render_priority = 127
	m.albedo_texture = tex
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
	m.disable_receive_shadows = true
	var q := QuadMesh.new()
	q.size = Vector2(1.5, 1.5)
	q.material = m
	var p := CPUParticles3D.new()
	p.mesh = q
	p.amount = 36
	p.lifetime = 10.0
	p.preprocess = 10.0
	p.local_coords = false
	p.direction = Vector3.UP
	p.spread = 12.0
	p.initial_velocity_min = 0.5
	p.initial_velocity_max = 0.8
	p.gravity = Vector3(0.22, 0.05, 0.12) # vento leve
	p.damping_min = 0.05
	p.damping_max = 0.1
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.angular_velocity_min = -12.0
	p.angular_velocity_max = 12.0
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.5))
	sc.add_point(Vector2(1, 4.0))
	p.scale_amount_curve = sc
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.5, 0.48, 0.46, 0.0))
	ramp.set_color(1, Color(0.42, 0.42, 0.44, 0.0))
	ramp.add_point(0.08, Color(0.62, 0.6, 0.58, 0.55))
	ramp.add_point(0.6, Color(0.55, 0.55, 0.58, 0.25))
	p.color_ramp = ramp
	p.position = pos
	add_child(p)
	p.restart() # criado por código: sem isso não começa a emitir

func _ivy_on_tower(c: Vector3, r: float, r_base: float, batter_h: float, count: int, skip_window: float, h_min: float, h_max: float) -> void:
	var leaf := QuadMesh.new()
	leaf.size = Vector2(1, 1)
	leaf.material = MaterialLibrary.get_material("hera")
	var n := FastNoiseLite.new()
	n.seed = int(c.x * 13.0)
	n.frequency = 0.6
	var xforms: Array[Transform3D] = []
	var cols: Array[Color] = []
	var tries := 0
	while xforms.size() < count and tries < count * 6:
		tries += 1
		var a := rng.randf() * TAU
		var out := Vector3(cos(a), 0, sin(a))
		# janelas da torre ficam na direção +z (frente)
		if skip_window > 0.0 and out.dot(Vector3(0, 0, 1)) > cos(skip_window):
			continue
		var top := lerpf(h_min, h_max, n.get_noise_1d(a * 3.0) * 0.5 + 0.5)
		var h := pow(rng.randf(), 1.6) * top # mais denso embaixo
		var rr := lerpf(r_base, r, clampf(h / batter_h, 0.0, 1.0)) + 0.09
		var p := c + out * rr + Vector3(0, h, 0)
		var s := rng.randf_range(0.55, 0.95) * lerpf(1.0, 0.6, h / top)
		var up := Vector3.UP.rotated(out, rng.randf_range(-0.6, 0.6))
		var b := Basis(out.cross(up).normalized(), up, out).scaled(Vector3(s, s, s))
		xforms.append(Transform3D(b, p))
		var v := rng.randf_range(0.55, 1.0)
		# textura da hera é escura: clareia por instância (menos na web, que não tem exposição automática)
		var boost := 1.0 if RenderingServer.get_current_rendering_method() == "gl_compatibility" else 2.6
		cols.append(Color(v * 0.9, v, v * 0.8) * boost)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = leaf
	mm.instance_count = xforms.size()
	for k in xforms.size():
		mm.set_instance_transform(k, xforms[k])
		mm.set_instance_color(k, cols[k])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	add_child(mmi)

var _fps_t := 0.0

const WEB_RES := 0.7
func _web_resolution() -> void:
	get_window().content_scale_size = Vector2i(Vector2(get_window().size) * WEB_RES)

func _process(dt: float) -> void:
	if OS.has_feature("web"):
		_fps_t += dt
		if _fps_t > 1.0: # FPS visível no console do navegador: window.godotFps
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
	var t := Time.get_ticks_msec() * 0.001
	for k in flames.size():
		var f := sin(t * 11.0 + k * 3.1) * 0.5 + sin(t * 23.0 + k) * 0.3 + sin(t * 4.3 + k * 7.0) * 0.2
		flames[k].light_energy = 1.6 * (1.0 + 0.18 * f)
	for k in candles.size():
		var f := sin(t * 7.0 + k * 2.3) * 0.5 + sin(t * 17.0 + k * 5.0) * 0.3 + sin(t * 2.1 + k) * 0.2
		candles[k].light_energy = 1.0 * (1.0 + 0.22 * f)

# --- Floresta (MultiMesh: tronco texturizado + copa de galhos em cartões, PineBuilder) ------

func _build_forest() -> void:
	var core_mat := StandardMaterial3D.new()
	core_mat.albedo_color = Color(0.05, 0.1, 0.06)
	core_mat.vertex_color_use_as_albedo = true
	core_mat.roughness = 1.0
	var foliage := PineBuilder.build(42, 13.0, 9 if WEB else 15, core_mat) # web: menos verticilos = menos sobreposição de cartões
	foliage.surface_set_material(0, MaterialLibrary.get_material("folhagem"))
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.08
	trunk.bottom_radius = 0.4
	trunk.height = 11.0
	trunk.radial_segments = 6
	trunk.material = MaterialLibrary.get_material("casca")

	var transforms: Array[Transform3D] = []
	var colors: Array[Color] = []
	while transforms.size() < TREE_COUNT:
		var r := rng.randf_range(PLATEAU + 4.0, TERRAIN_SIZE * 0.47)
		var a := rng.randf() * TAU
		var x := cos(a) * r
		var z := sin(a) * r
		# árvores menores e mais esparsas junto do castelo
		var near := 1.0 - smoothstep(PLATEAU + 4.0, 60.0, r)
		if rng.randf() < near * 0.55:
			continue
		var s := rng.randf_range(0.7, 1.5) * (1.0 - near * 0.4)
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.9, 1.3), s))
		transforms.append(Transform3D(basis, Vector3(x, height(x, z) - 0.3, z)))
		# tom por árvore (multiplica a textura do galho): varia brilho e puxa para oliva ou azulado
		var v := rng.randf_range(0.55, 1.0) * (0.55 if WEB else 1.0) # web: sem auto-sombra, escurece o tom
		colors.append(Color(v * rng.randf_range(0.85, 1.05), v, v * rng.randf_range(0.8, 1.0)))
	# tira as árvores de cima da trilha (depois do sorteio: as demais continuam no mesmo lugar)
	for k in range(transforms.size() - 1, -1, -1):
		var o := transforms[k].origin
		var hit := false
		for d in [Vector2.ZERO, Vector2(3.5, 0), Vector2(-3.5, 0), Vector2(0, 3.5), Vector2(0, -3.5), Vector2(2.5, 2.5), Vector2(-2.5, -2.5), Vector2(2.5, -2.5), Vector2(-2.5, 2.5)]:
			hit = hit or on_path(o.x + d.x, o.z + d.y) > 0.02
		if hit:
			transforms.remove_at(k)
			colors.remove_at(k)

	for part in [[trunk, 5.5, false], [foliage, 0.0, true]]: # web: árvores sem sombra (passe de sombra pesado)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = part[2]
		mm.mesh = part[0]
		mm.instance_count = transforms.size()
		for k in transforms.size():
			var t: Transform3D = transforms[k]
			mm.set_instance_transform(k, t.translated_local(Vector3(0, part[1], 0)))
			if part[2]:
				mm.set_instance_color(k, colors[k])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		if WEB:
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)

# --- Rochas (Poly Haven rock_moss_set_01) formando a encosta sob o castelo -------------

func _build_rocks() -> void:
	var src := ROCKS.instantiate()
	var meshes: Array[Mesh] = []
	for mi in src.find_children("*", "MeshInstance3D", true, false):
		meshes.append((mi as MeshInstance3D).mesh)
	src.free()
	if meshes.is_empty():
		return
	# versões simplificadas (tools/gen_rock_lods.gd): o original tem até 16,5 mil triângulos por pedra
	var mid: Array[Mesh] = (load("res://assets/generated/rocks_mid.res") as MeshLibraryLite).meshes
	var low: Array[Mesh] = (load("res://assets/generated/rocks_low.res") as MeshLibraryLite).meshes
	var big := mid if WEB else meshes
	for k in 46:
		var a := rng.randf() * TAU
		var r := rng.randf_range(PLATEAU - 2.0, PLATEAU + 7.0)
		var x := cos(a) * r
		var z := sin(a) * r
		var rock := MeshInstance3D.new()
		rock.mesh = big[rng.randi() % big.size()]
		var sc := rng.randf_range(1.8, 4.2)
		rock.scale = Vector3(sc, sc * rng.randf_range(0.8, 1.6), sc)
		rock.rotation = Vector3(rng.randf_range(-0.3, 0.3), rng.randf() * TAU, rng.randf_range(-0.3, 0.3))
		rock.position = Vector3(x, height(x, z) - sc * 0.35, z)
		if on_path(x, z) > 0.02:
			rock.free()
			continue
		add_child(rock)
	# pedras pequenas espalhadas pela encosta e pela floresta (meio enterradas)
	for k in 220:
		var a := rng.randf() * TAU
		var r := rng.randf_range(PLATEAU + 2.0, 150.0)
		var x := cos(a) * r
		var z := sin(a) * r
		var rock := MeshInstance3D.new()
		rock.mesh = low[rng.randi() % low.size()]
		var sc := rng.randf_range(0.25, 1.1)
		rock.scale = Vector3(sc, sc * rng.randf_range(0.6, 1.2), sc)
		rock.rotation = Vector3(rng.randf_range(-0.4, 0.4), rng.randf() * TAU, rng.randf_range(-0.4, 0.4))
		rock.position = Vector3(x, height(x, z) - sc * 0.3, z)
		rock.visibility_range_end = 140.0
		if on_path(x, z) > 0.02:
			rock.free()
			continue
		add_child(rock)

# --- Vegetação rasteira: capim, samambaias e pedrinhas, em blocos com distância de corte ----

func _slope_ok(x: float, z: float, limit: float) -> bool:
	var e := 0.8
	var n := Vector3(height(x - e, z) - height(x + e, z), 2.0 * e, height(x, z - e) - height(x, z + e)).normalized()
	return n.y > limit

func _build_ground_cover() -> void:
	var grass := GroundCover.grass_mesh()
	grass.surface_set_material(0, MaterialLibrary.get_material("grama"))
	var fern := GroundCover.fern_mesh()
	fern.surface_set_material(0, MaterialLibrary.get_material("samambaia"))
	var chunk := 32.0
	var reach := 90.0 if WEB else 170.0
	var cx := -reach
	while cx < reach:
		var cz := -reach
		while cz < reach:
			var center := Vector2(cx + chunk * 0.5, cz + chunk * 0.5)
			if center.length() < reach:
				# mais denso perto do morro (onde a câmera chega perto)
				var dens := lerpf(1.0, 0.35, smoothstep(40.0, reach, center.length())) * (0.3 if WEB else 1.0)
				_cover_chunk(grass, cx, cz, chunk, int(900 * dens), 0.62, [0.7, 1.4], true)
				_cover_chunk(fern, cx, cz, chunk, int(110 * dens), 0.75, [0.6, 1.3], false)
			cz += chunk
		cx += chunk

func _cover_chunk(mesh: Mesh, x0: float, z0: float, size: float, count: int, slope_limit: float, scale_range: Array, is_grass: bool) -> void:
	var xforms: Array[Transform3D] = []
	var cols: Array[Color] = []
	for k in count:
		var x := x0 + rng.randf() * size
		var z := z0 + rng.randf() * size
		var y := height(x, z)
		if castle_box.has_point(Vector3(x, castle_box.get_center().y, z)):
			continue
		if not _slope_ok(x, z, slope_limit):
			continue
		if on_path(x, z) > (0.45 if is_grass else 0.15): # capim só na borda da trilha
			continue
		var s := rng.randf_range(scale_range[0], scale_range[1])
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.3), s))
		xforms.append(Transform3D(b, Vector3(x, y - 0.05, z)))
		var v := rng.randf_range(0.6, 1.0)
		if is_grass:
			# capim: do verde ao palha
			var dry := rng.randf() * 0.5
			cols.append(Color(v * (0.85 + dry), v * (0.95 + dry * 0.2), v * 0.75))
		else:
			cols.append(Color(v * 0.8, v, v * 0.75))
	if xforms.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for k in xforms.size():
		mm.set_instance_transform(k, xforms[k])
		mm.set_instance_color(k, cols[k])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = 120.0 if is_grass else 160.0
	mmi.visibility_range_end_margin = 25.0
	mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	add_child(mmi)

# --- Luzes de vilarejo ao longe --------------------------------------------------

func _build_village_lights() -> void:
	var bulb := SphereMesh.new()
	bulb.radius = 0.35
	bulb.height = 0.7
	bulb.radial_segments = 6
	bulb.rings = 3
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.75, 0.4)
	m.emission_enabled = true
	m.emission = Color(1.0, 0.7, 0.35)
	m.emission_energy_multiplier = 3.0
	bulb.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = bulb
	mm.instance_count = 90
	for k in 90:
		# aglomerado a oeste, no vale atrás do morro
		var x := rng.randf_range(-170, -90)
		var z := rng.randf_range(-120, -40)
		mm.set_instance_transform(k, Transform3D(Basis(), Vector3(x, height(x, z) + 1.0, z)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	add_child(mmi)

# --- Holofotes: luz quente vinda de baixo -----------------------------------------

func _build_floodlights() -> void:
	var targets := [
		[Vector3(-6, -2, 14), Vector3(-5, 12, 0)],
		[Vector3(6, -2, 15), Vector3(4, 8, 0)],
		[Vector3(16, -2, 10), Vector3(8, 9, -2)],
		[Vector3(-16, -2, 6), Vector3(-8, 10, 2)],
		[Vector3(22, -2, 15), Vector3(15, 3, 5)],
	]
	for t in targets:
		var spot := SpotLight3D.new()
		spot.light_color = Color(1.0, 0.58, 0.26)
		spot.light_energy = 8.0
		spot.spot_range = 45.0
		spot.spot_angle = 32.0
		spot.spot_attenuation = 0.6
		spot.shadow_enabled = not WEB # ameias, mísulas e beirais projetam sombra na parede
		spot.shadow_bias = 0.12
		spot.shadow_normal_bias = 2.0
		spot.shadow_blur = 1.5
		spot.light_volumetric_fog_energy = 2.5 # facho visível na névoa (só desktop)
		spot.light_size = 0.4
		add_child(spot)
		var from: Vector3 = t[0] + Vector3(0, top_y, 0)
		var to: Vector3 = t[1] + Vector3(0, top_y, 0)
		spot.look_at_from_position(from, to)
	# brilho da lanterna no topo da torre
	var lamp := OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.8, 0.5)
	lamp.light_energy = 3.0
	lamp.omni_range = 8.0
	lamp.shadow_enabled = not WEB
	lamp.position = Vector3(-5, top_y + 16, 5)
	add_child(lamp)

# --- Iluminação global calculada (VoxelGI) no castelo e no topo do morro: só desktop -------------
# Luz rebatida dos holofotes nas paredes/chão com muito mais precisão que o SDFGI sozinho.
# O Compatibility (web) não tem VoxelGI; lá fica a luz ambiente do preset.

const GI_CACHE := "res://projetos/draculas_castle/gerado/castelo_gi.res"

func _bake_gi() -> void:
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		return
	var gi := VoxelGI.new()
	gi.subdiv = VoxelGI.SUBDIV_256
	gi.size = Vector3(70, 40, 70)
	gi.position = Vector3(3, top_y + 12, 0)
	add_child(gi)
	# o cálculo leva ~20 s: fica salvo em GI_CACHE. Recalcule com -- --bake-gi quando o castelo/relevo mudar.
	if ResourceLoader.exists(GI_CACHE) and not "--bake-gi" in OS.get_cmdline_user_args():
		gi.data = load(GI_CACHE)
		return
	gi.bake()
	gi.data.energy = 1.2
	gi.data.propagation = 0.75
	ResourceSaver.save(gi.data, GI_CACHE)
	print("VoxelGI calculado e salvo em ", GI_CACHE)

# --- Câmera orbital e cinemática ---------------------------------------------------

static func _cr(p0, p1, p2, p3, t: float):
	# Catmull-Rom: curva suave passando por todas as chaves
	var t2 := t * t
	var t3 := t2 * t
	return 0.5 * ((2.0 * p1) + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (3.0 * p1 - p0 - 3.0 * p2 + p3) * t3)

func _cine_build() -> void:
	var sun := sky_preset.get_node("Sun") as Node3D
	var sz := sun.global_transform.basis.z # aponta para o sol
	var sun_yaw := atan2(sz.x, sz.z)
	var top := Vector3(0, top_y, 0)
	for k in CINE_KEYS:
		if k.size() == 6:
			var f: Vector3 = k[4] + top
			var off: Vector3 = Vector3(sin(k[1]) * cos(k[2]), sin(k[2]), cos(k[1]) * cos(k[2])) * k[3]
			cine_keys.append([k[0], f + off, f, k[5]])
		else:
			var c: Vector3 = k[1] + top
			var a: float = sun_yaw + k[2]
			cine_keys.append([k[0], c, c + Vector3(sin(a) * cos(k[3]), sin(k[3]), cos(a) * cos(k[3])) * 200.0, k[4]])

func _cine_apply() -> void:
	if cine_keys.is_empty():
		_cine_build()
	var keys := cine_keys
	var total: float = keys[-1][0]
	cine_t = fposmod(cine_t, total) # o ciclo recomeça junto com a trilha
	sky_preset.set_dusk(clampf((cine_t - CINE_DUSK.x) / (CINE_DUSK.y - CINE_DUSK.x), 0.0, 1.0))
	var i := 0
	while i < keys.size() - 2 and cine_t > keys[i + 1][0]:
		i += 1
	var k1: Array = keys[i]
	var k2: Array = keys[i + 1]
	var k0: Array = keys[maxi(i - 1, 0)]
	var k3: Array = keys[mini(i + 2, keys.size() - 1)]
	var f := clampf((cine_t - k1[0]) / (k2[0] - k1[0]), 0.0, 1.0)
	if i == 0:
		f = f * f * (2.0 - f) * 0.5 + f * 0.5 # partida suave do repouso
	var pos: Vector3 = _cr(k0[1], k1[1], k2[1], k3[1], f)
	var target: Vector3 = _cr(k0[2], k1[2], k2[2], k3[2], f)
	cam.fov = _cr(k0[3], k1[3], k2[3], k3[3], f)
	# estado orbital equivalente: clique/rodinha assume a câmera daqui sem salto
	var off := pos - target
	focus = target
	dist = off.length()
	yaw = atan2(off.x, off.z)
	pitch = asin(clampf(off.y / dist, -1.0, 1.0))
	var w := Time.get_ticks_msec() * 0.001 # leve balanço de câmera na mão
	cam.position = pos
	cam.look_at(target)
	cam.rotate_object_local(Vector3.UP, sin(w * 0.37) * 0.004)
	cam.rotate_object_local(Vector3.RIGHT, sin(w * 0.53 + 1.3) * 0.003)
	# foco do desfoque acompanha o assunto (perto do castelo; olhando o horizonte fica longe)
	var focus_dist := minf(dist, pos.distance_to(castle_box.get_center()) + 20.0)
	var attrs := cam.get_world_3d().camera_attributes as CameraAttributesPractical
	if attrs:
		if dof_base < 0.0:
			dof_base = attrs.dof_blur_amount
		attrs.dof_blur_amount = dof_base * (1.0 - sky_preset.dusk) # à noite o céu fica nítido (estrelas)
		attrs.dof_blur_far_distance = focus_dist + 45.0
		attrs.dof_blur_far_transition = maxf(focus_dist * 1.2, 30.0)


func _update_camera() -> void:
	var off := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * dist
	cam.position = focus + off
	cam.look_at(focus)

# --- Trilha sonora (ElevenLabs, ver audio/ORIGEM.md) -----------------------------
const MUSIC := "res://projetos/draculas_castle/audio/tema_gotico_v1.mp3"
const MUSIC_DB := -6.0
var music := AudioStreamPlayer.new()

func _start_music() -> void:
	var stream := load(MUSIC) as AudioStreamMP3
	stream.loop = true
	music.stream = stream
	music.volume_db = MUSIC_DB
	add_child(music)
	if not "--mute" in OS.get_cmdline_user_args():
		music.play() # na web o navegador só libera o som depois do primeiro clique/tecla

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_M:
		if music.playing or music.stream_paused:
			music.stream_paused = not music.stream_paused # M liga/desliga a música
		else:
			music.play() # aberto com --mute
		return
	if event is InputEventKey and event.pressed and event.keycode == KEY_C:
		cine_on = true
		cine_t = 0.0
		cine_speed = 1.0
		if music.playing and not music.stream_paused:
			music.play(0.0) # trilha recomeça junto (cortes caem nos mesmos compassos)
		return
	if event is InputEventMouseButton and event.pressed and cine_on:
		cine_on = false # o usuário assume a câmera de onde a cinemática estava
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = max(8.0, dist * 0.9)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = min(220.0, dist * 1.1)
		_update_camera()
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.005
		pitch = clamp(pitch - event.relative.y * 0.004, -0.6, 0.9)
		_update_camera()
