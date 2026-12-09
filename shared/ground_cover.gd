class_name GroundCover
## Malhas da vegetação rasteira em cartões (texturas de tools/gen_ground_cover.py, material "grama"/"samambaia"
## da biblioteca, shader folhagem). Pensadas para MultiMesh com cor por instância.

## Tufo de capim: 3 cartões verticais cruzados.
static func grass_mesh(width := 1.0, height := 0.75) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 3:
		var a := PI * k / 3.0
		var side := Vector3(cos(a), 0, sin(a)) * width * 0.5
		_quad(st, -side, side, side + Vector3(0, height, 0), -side + Vector3(0, height, 0))
	return st.commit()

## Samambaia: folhas em arco saindo do centro (cada folha = 2 segmentos, subindo e depois caindo).
static func fern_mesh(fronds := 7, length := 1.2, seed_value := 9) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in fronds:
		var a := TAU * f / fronds + rng.randf_range(-0.3, 0.3)
		var dir := Vector3(cos(a), 0, sin(a))
		var side := dir.cross(Vector3.UP).normalized()
		var l := length * rng.randf_range(0.75, 1.1)
		var w := l * 0.42
		var p0 := Vector3.ZERO
		var p1 := dir * l * 0.45 + Vector3(0, l * 0.5, 0)
		var p2 := dir * l * 0.95 + Vector3(0, l * 0.25, 0)
		# meio da folha (UV 0.5) no ponto alto do arco
		_strip(st, [p0, p1, p2], [1.0, 0.5, 0.0], side * w * 0.5)
	return st.commit()

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	var verts := [a, b, c, d]
	var uvs := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	for idx in [0, 1, 2, 0, 2, 3]:
		st.set_normal(Vector3.UP)
		st.set_uv(uvs[idx])
		var s := 0.55 if idx < 2 else 1.0 # base mais escura (oclusão)
		st.set_color(Color(s, s, s))
		st.add_vertex(verts[idx])

static func _strip(st: SurfaceTool, pts: Array, vs: Array, hw: Vector3) -> void:
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var quad := [a - hw, a + hw, b + hw, b - hw]
		var uvs := [Vector2(0, vs[i]), Vector2(1, vs[i]), Vector2(1, vs[i + 1]), Vector2(0, vs[i + 1])]
		for idx in [0, 1, 2, 0, 2, 3]:
			st.set_normal(Vector3.UP)
			st.set_uv(uvs[idx])
			var s := 0.6 if (i == 0 and idx < 2) else 1.0
			st.set_color(Color(s, s, s))
			st.add_vertex(quad[idx])
