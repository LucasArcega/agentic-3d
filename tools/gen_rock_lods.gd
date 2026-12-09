extends SceneTree
## Gera versões simplificadas das pedras do Poly Haven (o glTF tem ~16,5 mil triângulos por pedra).
## Uso: godot_console --headless --path . --script tools/gen_rock_lods.gd
## Saída: assets/generated/rocks_mid.res (~2 mil tris/pedra, pedras grandes na web)
##        assets/generated/rocks_low.res (~400 tris/pedra, pedrinhas espalhadas)

const SRC := "res://assets/models/rock_moss_set_01/rock_moss_set_01_1k.gltf"

func _init() -> void:
	var src: Node = load(SRC).instantiate()
	var meshes: Array[Mesh] = []
	for mi in src.find_children("*", "MeshInstance3D", true, false):
		meshes.append((mi as MeshInstance3D).mesh)
	for level in [["mid", 2000], ["low", 400]]:
		var out := MeshLibraryLite.new()
		for m in meshes:
			out.meshes.append(_simplify(m, level[1]))
		ResourceSaver.save(out, "res://assets/generated/rocks_%s.res" % level[0])
		print("rocks_%s: %d malhas" % [level[0], out.meshes.size()])
	src.free()
	quit()

func _simplify(m: Mesh, target_tris: int) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in m.get_surface_count():
		var st := SurfaceTool.new()
		st.create_from(m, s)
		st.index()
		var arr := st.commit_to_arrays()
		var full: int = arr[Mesh.ARRAY_INDEX].size() / 3
		var idx: PackedInt32Array = st.generate_lod(0.5, target_tris * 3) if full > target_tris else arr[Mesh.ARRAY_INDEX]
		arr[Mesh.ARRAY_INDEX] = idx
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		out.surface_set_material(s, m.surface_get_material(s))
		print("  %d -> %d tris" % [full, idx.size() / 3])
	return out
