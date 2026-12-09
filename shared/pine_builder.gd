class_name PineBuilder
## Gera a malha de pinheiro: copa feita de "cartões" de galho (textura com transparência em
## res://shared/materials/folhagem.tres) em verticilos que descem e encurtam para o topo.
## Normais apontam para fora/para cima do volume da copa (sombreamento macio de árvore) e a cor
## do vértice escurece perto do tronco e embaixo (oclusão). Use com MultiMesh (use_colors = tom por árvore).

static func build(seed_value := 42, height := 13.0, whorls := 15, core_material: Material = null) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base_y := 2.0
	for k in whorls:
		var t := float(k) / float(whorls)            # 0 = base, 1 = topo
		var y := base_y + t * (height - base_y - 1.5)
		var length := lerpf(3.6, 0.9, pow(t, 0.8)) * rng.randf_range(0.9, 1.1)
		var cards := 8 if t < 0.6 else 6
		var turn := rng.randf() * TAU
		for c in cards:
			var a := turn + TAU * c / cards + rng.randf_range(-0.25, 0.25)
			var dir := Vector3(cos(a), 0, sin(a))
			var droop := length * rng.randf_range(0.35, 0.6) * (1.0 - t * 0.4)
			var base := Vector3(0, y, 0) + dir * 0.15
			var tip := Vector3(0, y - droop, 0) + dir * length
			var side := dir.cross(Vector3.UP).normalized()
			# leve torção para os cartões não ficarem todos no mesmo plano
			side = side.rotated(dir, rng.randf_range(-0.5, 0.5))
			var w := length * 0.85
			_card(st, base, tip, side, w, dir, 0.45 + 0.25 * t)
	# ponta: dois cartões verticais cruzados
	var top := Vector3(0, height - 2.2, 0)
	for a in [0.0, PI / 2.0]:
		var side := Vector3(cos(a), 0, sin(a))
		_card(st, top, top + Vector3(0, 2.6, 0), side, 1.3, Vector3.UP, 0.8)
	st.generate_tangents()
	var mesh := st.commit()
	# miolo: cone escuro dentro da copa, preenche os vãos entre galhos (silhueta densa de longe)
	var core := SurfaceTool.new()
	core.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segs := 8
	var y0 := base_y - 0.6
	var r0 := 2.2
	var apex := Vector3(0, height - 1.0, 0)
	for i in segs:
		var a0 := TAU * i / segs
		var a1 := TAU * (i + 1) / segs
		var p0 := Vector3(cos(a0) * r0, y0, sin(a0) * r0)
		var p1 := Vector3(cos(a1) * r0, y0, sin(a1) * r0)
		for p in [apex, p1, p0]:
			core.set_normal((Vector3(p.x, 0.6, p.z)).normalized())
			core.set_color(Color(0.35, 0.35, 0.35))
			core.add_vertex(p)
	core.commit(mesh)
	if core_material:
		mesh.surface_set_material(1, core_material)
	return mesh

static func _card(st: SurfaceTool, base: Vector3, tip: Vector3, side: Vector3, width: float, outward: Vector3, base_shade: float) -> void:
	var hw := side * width * 0.5
	var n := (outward * 0.6 + Vector3.UP * 0.8).normalized()
	var verts := [base - hw, base + hw, tip + hw, tip - hw]
	var uvs := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	var shades := [base_shade, base_shade, 1.0, 1.0]
	for idx in [0, 1, 2, 0, 2, 3]:
		st.set_normal(n)
		st.set_uv(uvs[idx])
		var s: float = shades[idx]
		st.set_color(Color(s, s, s))
		st.add_vertex(verts[idx])
