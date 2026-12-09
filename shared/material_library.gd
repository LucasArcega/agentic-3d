class_name MaterialLibrary
## Replaces the materials of an imported model (e.g. a Sculta .glb) with the textured materials
## in res://shared/materials/ of the same name. In Sculta: mat("pedra", ...) -> pedra.tres.
## Materials without a match (e.g. "luz", emissive) stay as they came from the model.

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
