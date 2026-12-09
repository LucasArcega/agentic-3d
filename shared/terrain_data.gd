class_name TerrainData
## Relevo gerado por tools/gen_terrain.py (assets/generated/terrain.bin): grade de alturas com erosão.
## height(x, z) amostra com interpolação; build_mesh() gera a malha indexada com normais suaves.

var n := 0
var size := 0.0
var top_y := 0.0
var plateau := 0.0
var cell := 0.0
var h := PackedFloat32Array()

## path: o terrain.bin do projeto (ex.: res://projetos/<nome>/gerado/terrain.bin)
static func load_file(path: String) -> TerrainData:
	var t := TerrainData.new()
	var data := FileAccess.get_file_as_bytes(path).to_float32_array()
	t.n = int(data[0]); t.size = data[1]; t.top_y = data[2]; t.plateau = data[3]
	t.h = data.slice(4)
	t.cell = t.size / (t.n - 1)
	return t

func height(x: float, z: float) -> float:
	var u := clampf((x + size * 0.5) / cell, 0.0, n - 1.001)
	var v := clampf((z + size * 0.5) / cell, 0.0, n - 1.001)
	var i := int(u); var j := int(v)
	var fu := u - i; var fv := v - j
	var k := j * n + i
	var a := lerpf(h[k], h[k + 1], fu)
	var b := lerpf(h[k + n], h[k + n + 1], fu)
	return lerpf(a, b, fv)

## step = 2 usa um ponto a cada dois (1/4 dos triângulos; usado na web).
func build_mesh(step := 1) -> ArrayMesh:
	var m := (n - 1) / step + 1
	var c := cell * step
	var verts := PackedVector3Array(); verts.resize(m * m)
	var norms := PackedVector3Array(); norms.resize(m * m)
	var half := size * 0.5
	for j in m:
		for i in m:
			var k := j * step * n + i * step
			var q := j * m + i
			verts[q] = Vector3(-half + i * c, h[k], -half + j * c)
			var hl := h[k - step] if i > 0 else h[k]
			var hr := h[k + step] if i < m - 1 else h[k]
			var hd := h[k - step * n] if j > 0 else h[k]
			var hu := h[k + step * n] if j < m - 1 else h[k]
			norms[q] = Vector3(hl - hr, 2.0 * c, hd - hu).normalized()
	var idx := PackedInt32Array(); idx.resize((m - 1) * (m - 1) * 6)
	var p := 0
	for j in m - 1:
		for i in m - 1:
			var k := j * m + i
			idx[p] = k; idx[p + 1] = k + 1; idx[p + 2] = k + m + 1
			idx[p + 3] = k; idx[p + 4] = k + m + 1; idx[p + 5] = k + m
			p += 6
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return mesh
