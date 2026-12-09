class_name AOVolume
## Oclusão de ambiente em volume (textura 3D) para construções: cantos internos, junção com telhado e chão, beirais.
## Cálculo por raios (física) numa grade em mundo; salvo em arquivo e lido pelo shader triplanar_relevo
## (uniforms ao_volume / ao_origin / ao_size / ao_strength). Funciona nos dois renderizadores.
##   R = fração do céu/entorno aberto (0 = fechado, ~0,5 = rente a uma parede lisa, 1 = no ar)
##   G = abrigo por cima (beiral, peitoril, sacada logo acima): 1 = coberto bem perto
## Uso (cálculo, ~20-40 s):  var tex := await AOVolume.bake(no_pai, malhas, aabb, 0.5, altura_do_chao)
##      ResourceSaver.save(tex, caminho);  AOVolume.apply(["reboco", ...], tex, aabb)

const RAY_LEN := 3.0
const UP_LEN := 3.0

static func _dirs() -> Array[Vector3]:
	# 14 direções: 6 eixos + 8 diagonais (esfera inteira; a parede ao lado conta como "meio fechado")
	var d: Array[Vector3] = [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.FORWARD, Vector3.BACK]
	for sx in [-1, 1]:
		for sy in [-1, 1]:
			for sz in [-1, 1]:
				d.append(Vector3(sx, sy, sz).normalized())
	return d

static func bake(parent: Node3D, meshes: Array, box: AABB, voxel: float, ground: Callable = Callable()) -> ImageTexture3D:
	var faces := PackedVector3Array()
	for mi in meshes:
		var m := mi as MeshInstance3D
		var f := m.mesh.get_faces()
		var xf := m.global_transform
		for i in f.size():
			f[i] = xf * f[i]
		faces.append_array(f)
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	parent.add_child(body)
	await parent.get_tree().physics_frame
	await parent.get_tree().physics_frame
	var space := body.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.new()
	q.hit_back_faces = true
	var dirs := _dirs()
	var nx := int(ceil(box.size.x / voxel)) + 1
	var ny := int(ceil(box.size.y / voxel)) + 1
	var nz := int(ceil(box.size.z / voxel)) + 1
	var t0 := Time.get_ticks_msec()
	var open := PackedFloat32Array(); open.resize(nx * ny * nz)
	var shelter := PackedFloat32Array(); shelter.resize(nx * ny * nz)
	var inside := PackedByteArray(); inside.resize(nx * ny * nz)
	for k in nz:
		for j in ny:
			for i in nx:
				var p := box.position + Vector3(i, j, k) * voxel
				var idx := (k * ny + j) * nx + i
				var free := 0.0
				var back := 0
				for d in dirs:
					q.from = p
					q.to = p + d * RAY_LEN
					var hit := space.intersect_ray(q)
					var dist := RAY_LEN
					if not hit.is_empty():
						dist = p.distance_to(hit.position)
						if (hit.normal as Vector3).dot(d) > 0.0:
							back += 1
					if ground.is_valid():
						# chão: corta o raio onde ele entra no relevo (4 amostras)
						for s in [0.25, 0.5, 0.75, 1.0]:
							var pp: Vector3 = p + d * dist * s
							if pp.y < ground.call(pp.x, pp.z):
								dist = dist * s
								break
					free += dist / RAY_LEN
				open[idx] = free / dirs.size()
				inside[idx] = 1 if back > dirs.size() / 2 or (ground.is_valid() and p.y < ground.call(p.x, p.z)) else 0
				q.from = p
				q.to = p + Vector3.UP * UP_LEN
				var up := space.intersect_ray(q)
				shelter[idx] = 0.0 if up.is_empty() else 1.0 - p.distance_to(up.position) / UP_LEN
	body.queue_free()
	# pontos dentro de paredes/chão: herdam a média dos vizinhos de fora (evita clarão na interpolação)
	for _pass in 3:
		var fixed := open.duplicate()
		for k in nz:
			for j in ny:
				for i in nx:
					var idx := (k * ny + j) * nx + i
					if inside[idx] == 0:
						continue
					var s := 0.0; var c := 0
					for o in [Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]:
						var a: int = i + o.x; var b: int = j + o.y; var e: int = k + o.z
						if a < 0 or b < 0 or e < 0 or a >= nx or b >= ny or e >= nz:
							continue
						var n := (e * ny + b) * nx + a
						if inside[n] == 0:
							s += open[n]; c += 1
					if c > 0:
						fixed[idx] = s / c
						inside[idx] = 2
		open = fixed
		for idx in inside.size():
			if inside[idx] == 2:
				inside[idx] = 0
	var slices: Array[Image] = []
	for k in nz:
		var data := PackedByteArray(); data.resize(nx * ny * 2)
		for j in ny:
			for i in nx:
				var idx := (k * ny + j) * nx + i
				var o := (j * nx + i) * 2
				data[o] = int(clampf(open[idx], 0.0, 1.0) * 255.0)
				data[o + 1] = int(clampf(shelter[idx], 0.0, 1.0) * 255.0)
		slices.append(Image.create_from_data(nx, ny, false, Image.FORMAT_RG8, data))
	var tex := ImageTexture3D.new()
	tex.create(Image.FORMAT_RG8, nx, ny, nz, false, slices)
	print("AOVolume: %dx%dx%d em %.1f s" % [nx, ny, nz, (Time.get_ticks_msec() - t0) / 1000.0])
	return tex

## Liga o volume aos materiais da biblioteca. box = a mesma AABB do cálculo; o tamanho coberto é o da grade.
static func apply(material_names: Array, tex: ImageTexture3D, box: AABB, voxel: float, strength := 1.0) -> void:
	var size := Vector3(tex.get_width() - 1, tex.get_height() - 1, tex.get_depth() - 1) * voxel
	# UVW do texel i: (i + 0.5) / n -> origem e tamanho ajustados para o centro do primeiro/último texel
	var n := Vector3(tex.get_width(), tex.get_height(), tex.get_depth())
	var full := size * n / (n - Vector3.ONE)
	var origin := box.position - (full - size) * 0.5
	for name in material_names:
		var m := MaterialLibrary.get_material(name) as ShaderMaterial
		if m == null:
			continue
		m.set_shader_parameter("ao_volume", tex)
		m.set_shader_parameter("ao_origin", origin)
		m.set_shader_parameter("ao_size", full)
		m.set_shader_parameter("ao_strength", strength)
