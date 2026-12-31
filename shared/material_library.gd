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

## Shader parameters zeroed by clay(): the surface detail of the triplanar_relevo and fibre shaders
const CLAY_OFF := ["albedo_contrast", "normal_strength", "relief_depth", "variation", "strata_amount", "dust_amount",
	"grime_amount", "edge_wear", "spall_amount", "crack_amount", "strata_patchiness", "peel_amount", "drip_amount",
	"ripple_amount", "paint_amount", "strand_amount"]

## Form phase of a reference match (--clay, .claude/rules/staged-match.md): every shader surface under root keeps only
## its mean colour (no grain, cracks, strata, dust or wear), so silhouettes and line maps compare form, not texture.
## Works on per-surface copies; the library resources stay untouched.
static func clay(root: Node) -> void:
	var done := {}
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var src := m.get_active_material(i) as ShaderMaterial
			if src == null:
				continue
			if not done.has(src):
				var c := src.duplicate() as ShaderMaterial
				for k in CLAY_OFF:
					if c.get_shader_parameter(k) != null:
						c.set_shader_parameter(k, 0.0)
				done[src] = c
			m.set_surface_override_material(i, done[src])

static func get_material(name: String) -> Material:
	return load(DIR + name + ".tres")
