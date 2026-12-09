class_name MaterialLibrary
## Troca os materiais de um modelo importado (ex.: .glb do Sculta) pelos materiais texturizados
## de res://shared/materials/ com o mesmo nome. No Sculta: mat("pedra", ...) -> pedra.tres.
## Materiais sem correspondente (ex.: "luz", emissivo) ficam como vieram do modelo.

const DIR := "res://shared/materials/"

static func apply(root: Node) -> void:
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var src := mesh.surface_get_material(i)
			if src == null:
				continue
			var path := DIR + src.resource_name.to_lower() + ".tres"
			if ResourceLoader.exists(path):
				(mi as MeshInstance3D).set_surface_override_material(i, load(path))

static func get_material(name: String) -> Material:
	return load(DIR + name + ".tres")
