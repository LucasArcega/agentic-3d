class_name ArchDetail
## Pós-processo de construções vindas do Sculta, aplicado ao instanciar o .glb (antes de MaterialLibrary.apply):
##  - Imperfeição: subdivide as superfícies de alvenaria/telhado e ondula os vértices com ruído 3D em mundo
##    (paredes deixam de ser perfeitamente planas; telhados "cedem"). O deslocamento depende só da posição,
##    então peças vizinhas continuam encaixadas. Normais suavizadas dentro de cada face, quinas continuam vivas.
##  - Janelas: nos materiais "janela"/"janela_escura" gera UV por vidro (0..1 na face) e um id por janela (UV2),
##    usados pelo shader de interior falso. Devolve as janelas acesas (centro + direção para fora) para luzes.
##  - Escorridos: nas paredes ("reboco", "pedra") grava COLOR.r = 1 - escorrido abaixo de cada janela (o shader
##    triplanar_relevo escurece com estrias verticais, uniform drip_amount).
## Uso: var acesas := ArchDetail.process(no_do_castelo)

## Multiplica o tamanho máximo da aresta (2 = ~1/4 dos triângulos). A web usa 2.
static var edge_scale := 1.0

const WOBBLE := {
	# material: [amplitude (m), frequência (1/m), tamanho máximo da aresta (m)]
	"pedra": [0.045, 0.35, 0.6],
	"reboco": [0.035, 0.35, 0.6],
	"cantaria": [0.02, 0.35, 0.6],
	"telha": [0.08, 0.16, 0.7],
	"rocha": [0.12, 0.2, 1.0],
}
const WINDOW_MATS := ["janela", "janela_escura"]
const DRIP_MATS := ["reboco", "pedra"]
const DRIP_LEN := 3.2 # metros abaixo do peitoril

static func process(root: Node3D) -> Array:
	var noise := FastNoiseLite.new()
	noise.seed = 17
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.fractal_octaves = 2
	var lit: Array = []
	var all_windows: Array = []
	var center := root.global_position
	var nodes := root.find_children("*", "MeshInstance3D", true, false)
	# janelas primeiro (as paredes precisam delas para os escorridos)
	for pass_windows in [true, false]:
		for node in nodes:
			var mi := node as MeshInstance3D
			var src := mi.mesh
			if src == null:
				continue
			var names: Array[String] = []
			for s in src.get_surface_count():
				var m := src.surface_get_material(s)
				names.append(m.resource_name.to_lower() if m else "")
			var is_win := names.any(func(n): return n in WINDOW_MATS)
			if is_win != pass_windows:
				continue
			var out := ArrayMesh.new()
			for s in src.get_surface_count():
				var arrays := src.surface_get_arrays(s)
				var mat := src.surface_get_material(s)
				var name := names[s]
				if WOBBLE.has(name):
					arrays = _wobble(arrays, mi.global_transform, noise, WOBBLE[name], all_windows if name in DRIP_MATS else [])
				elif name in WINDOW_MATS:
					var found: Array = []
					arrays = _window_uvs(arrays, mi.global_transform, center, found)
					all_windows.append_array(found)
					if name == "janela":
						lit.append_array(found)
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				out.surface_set_material(out.get_surface_count() - 1, mat)
			mi.mesh = out
	return lit

static func _expand(arrays: Array) -> Array:
	# triângulos soltos: [posições, normais]
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var idx = arrays[Mesh.ARRAY_INDEX]
	if idx == null or (idx as PackedInt32Array).is_empty():
		return [v, n]
	var pv := PackedVector3Array(); var pn := PackedVector3Array()
	for i in idx:
		pv.append(v[i]); pn.append(n[i])
	return [pv, pn]

static func _disp(p: Vector3, noise: FastNoiseLite, amp: float, freq: float) -> Vector3:
	var q := p * freq / noise.frequency
	return Vector3(noise.get_noise_3dv(q), noise.get_noise_3dv(q + Vector3(31.4, 7.7, 2.9)), noise.get_noise_3dv(q + Vector3(-5.1, 19.3, 41.7))) * amp

## Escorrido (0..1) num ponto de parede: abaixo do peitoril de alguma janela da mesma face.
static func _drip(w: Vector3, wins: Array) -> float:
	var best := 0.0
	for win in wins:
		var c: Vector3 = win[0]; var od: Vector3 = win[1]; var sz: Vector3 = win[2]
		var rel := w - c
		var depth := rel.dot(od) # parede fica ~0,9 m à frente do vidro
		if depth < 0.4 or depth > 1.6:
			continue
		var across := Vector3(od.z, 0, -od.x)
		var half := maxf(sz.x, sz.z) * 0.5 + 0.2
		var lat := absf(rel.dot(across))
		if lat > half + 0.3:
			continue
		var dy := (c.y - sz.y * 0.5) - w.y
		if dy < -0.05 or dy > DRIP_LEN:
			continue
		var v := (1.0 - dy / DRIP_LEN) * (1.0 - smoothstep(half - 0.2, half + 0.3, lat))
		best = maxf(best, v)
	return best

static func _wobble(arrays: Array, xf: Transform3D, noise: FastNoiseLite, cfg: Array, wins: Array = []) -> Array:
	var amp: float = cfg[0]; var freq: float = cfg[1]; var seg: float = cfg[2] * edge_scale
	var tri := _expand(arrays)
	var pv: PackedVector3Array = tri[0]; var pn: PackedVector3Array = tri[1]
	var inv := xf.affine_inverse()
	var verts := PackedVector3Array(); var keys: Array[Vector4i] = []
	var cols := PackedColorArray()
	for t in range(0, pv.size(), 3):
		var a := pv[t]; var b := pv[t + 1]; var c := pv[t + 2]
		var face_n := (pn[t] + pn[t + 1] + pn[t + 2]).normalized()
		# janelas candidatas a escorrer nesta face (mesma direção, perto)
		var cand: Array = []
		if not wins.is_empty():
			var wn := (xf.basis * face_n).normalized()
			if absf(wn.y) < 0.5:
				var wa := xf * a; var tb := AABB(wa, Vector3.ZERO).expand(xf * b).expand(xf * c).grow(1.8)
				for win in wins:
					if (win[1] as Vector3).dot(wn) > 0.6 and tb.has_point(win[0]):
						cand.append(win)
		var longest := maxf(a.distance_to(b), maxf(b.distance_to(c), c.distance_to(a)))
		var k := clampi(int(ceil(longest / seg)), 1, 40)
		# grade baricêntrica k x k
		var grid: Array[Vector3] = []
		var gdrip: Array[float] = []
		for i in k + 1:
			for j in k + 1 - i:
				var p := a + (b - a) * (float(i) / k) + (c - a) * (float(j) / k)
				var w := xf * p
				grid.append(inv * (w + _disp(w, noise, amp, freq)))
				gdrip.append(_drip(w, cand) if not cand.is_empty() else 0.0)
		var nkey := Vector3i((face_n * 4.0).round())
		var row := func(i: int) -> int: return i * (k + 1) - (i * (i - 1)) / 2
		for i in k:
			for j in k - i:
				var p0: int = row.call(i) + j
				var p1: int = row.call(i + 1) + j
				var p2: int = p0 + 1
				for q in [p0, p1, p2]:
					verts.append(grid[q])
					cols.append(Color(1.0 - gdrip[q], 1, 1, 1))
				if j < k - i - 1:
					var p3: int = p1 + 1
					for q in [p2, p1, p3]:
						verts.append(grid[q])
						cols.append(Color(1.0 - gdrip[q], 1, 1, 1))
		for q in range(verts.size() - keys.size()):
			keys.append(Vector4i(0, 0, 0, nkey.x * 100 + nkey.y * 10 + nkey.z))
	# normais: soma das faces por (posição, face original) -> suave dentro da face, quina viva entre faces
	var acc := {}
	var fnorm := PackedVector3Array(); fnorm.resize(verts.size())
	for t in range(0, verts.size(), 3):
		var fn := (verts[t + 2] - verts[t]).cross(verts[t + 1] - verts[t])
		for q in 3:
			var p := verts[t + q]
			var key := Vector4i(roundi(p.x * 500), roundi(p.y * 500), roundi(p.z * 500), keys[t + q].w)
			keys[t + q] = key
			acc[key] = acc.get(key, Vector3.ZERO) + fn
	# orientação: mantém o lado da normal original do Sculta
	var norms := PackedVector3Array(); norms.resize(verts.size())
	for i in verts.size():
		norms[i] = (acc[keys[i]] as Vector3).normalized()
	var ref := _expand(arrays)[1] as PackedVector3Array
	if not ref.is_empty() and not norms.is_empty() and norms[0].dot(ref[0]) < 0.0:
		for i in norms.size():
			norms[i] = -norms[i]
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = verts
	out[Mesh.ARRAY_NORMAL] = norms
	if not wins.is_empty():
		out[Mesh.ARRAY_COLOR] = cols
	return out

static func _window_uvs(arrays: Array, xf: Transform3D, center: Vector3, lit: Array) -> Array:
	var tri := _expand(arrays)
	var pv: PackedVector3Array = tri[0]; var pn: PackedVector3Array = tri[1]
	# agrupa triângulos por vidro (caixas separadas): união por posições compartilhadas
	var parent := {}
	var find := func(x: Vector3i) -> Vector3i:
		var r := x
		while parent[r] != r:
			r = parent[r]
		return r
	var keyof := func(p: Vector3) -> Vector3i: return Vector3i((p * 1000.0).round())
	for p in pv:
		var kp: Vector3i = keyof.call(p)
		if not parent.has(kp):
			parent[kp] = kp
	for t in range(0, pv.size(), 3):
		var r0: Vector3i = find.call(keyof.call(pv[t]))
		for q in [1, 2]:
			var rq: Vector3i = find.call(keyof.call(pv[t + q]))
			if rq != r0:
				parent[rq] = r0
	var boxes := {}
	for p in pv:
		var r: Vector3i = find.call(keyof.call(p))
		var w := xf * p
		boxes[r] = AABB(w, Vector3.ZERO) if not boxes.has(r) else (boxes[r] as AABB).expand(w)
	var ids := {}
	for r in boxes:
		ids[r] = ids.size()
	var uv := PackedVector2Array(); uv.resize(pv.size())
	var uv2 := PackedVector2Array(); uv2.resize(pv.size())
	for i in pv.size():
		var r: Vector3i = find.call(keyof.call(pv[i]))
		var bb: AABB = boxes[r]
		var w := xf * pv[i]
		# eixo fino = normal do vidro; o outro horizontal é a largura
		var across := bb.size.x if bb.size.x > bb.size.z else bb.size.z
		var u := (w.x - bb.position.x) / maxf(bb.size.x, 0.001) if bb.size.x > bb.size.z else (w.z - bb.position.z) / maxf(bb.size.z, 0.001)
		var v := (w.y - bb.position.y) / maxf(bb.size.y, 0.001)
		uv[i] = Vector2(u, 1.0 - v)
		uv2[i] = Vector2(float(ids[r]), across)
	for r in boxes:
		var bb: AABB = boxes[r]
		var c := bb.get_center()
		var axis := Vector3(1, 0, 0) if bb.size.x < bb.size.z else Vector3(0, 0, 1)
		var out_dir := axis * signf((c - center).dot(axis))
		lit.append([c, out_dir, bb.size])
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = pv
	out[Mesh.ARRAY_NORMAL] = pn
	out[Mesh.ARRAY_TEX_UV] = uv
	out[Mesh.ARRAY_TEX_UV2] = uv2
	return out
