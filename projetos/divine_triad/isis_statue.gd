extends SceneBase
## Isis statue on its pedestal, alone, as on the four 4K views in 360/isis/ (the standard references).
## Turnaround scene like horus_statue.gd: the camera stays in front and the statue turns (--turn=deg), so the sheet
## light (shared/studio_sheet_soft.tscn) is the same in every view. Measured by validate.isis_statue.json.
## Model at the origin: Sculta (0, 0, 0) = centre of the pedestal bottom, front = -y. --clay = form phase.

const DIR := "res://projetos/divine_triad/"
const PARTS := ["gerado/isis_statue_pedestal_worn.glb", "gerado/isis_statue_body.glb", "gerado/isis_statue_dress.glb",
	"gerado/isis_statue_headdress.glb"]

## Colour of the sheet: multiplies the library tint (same correction as horus_statue.gd).
const TINT_MUL := Color(0.790, 0.690, 1.120)
## Clay keeps the tint of the harder sheet light, so the line F1 stays comparable between rounds.
const TINT_MUL_CLAY := Color(1.10, 0.93, 1.60)

var statue := Node3D.new()

func _build() -> void:
	# clay measures carved lines: the harder sheet light draws them (the soft one hides them)
	add_child((load("res://shared/studio_sheet%s.tscn" % ("" if "--clay" in args else "_soft")) as PackedScene).instantiate())
	film_finish = false # a model sheet has no grain or vignette
	statue.name = "Statue"
	add_child(statue)
	for p: String in PARTS:
		var node := (load(DIR + p) as PackedScene).instantiate() as Node3D
		node.name = p.get_file().get_basename()
		statue.add_child(node)
		MaterialLibrary.apply(node)
		_statue_stone(node)
	for arg in args:
		if arg.begins_with("--turn="):
			statue.rotation.y = deg_to_rad(arg.trim_prefix("--turn=").to_float())
	focus = Vector3(0.0, 7.8875, 0.0)
	yaw = 0.0
	pitch = 0.06
	dist = 60.0
	dist_limits = Vector2(8.0, 120.0)
	auto_orbit = 0.0

## Library sandstone set for a statue on a sheet: round shapes keep their own normals (mesh_normal) and there is no
## dune-coloured foot 1.5 m above the origin.
func _statue_stone(node: Node) -> void:
	var done := {}
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for i in m.mesh.get_surface_count():
			var src := m.get_active_material(i) as ShaderMaterial
			if src == null or not src.resource_path.get_file().begins_with("sandstone"):
				continue
			if not done.has(src):
				var c := src.duplicate() as ShaderMaterial
				c.set_shader_parameter("foot_sand_amount", 0.0)
				c.set_shader_parameter("mesh_normal", 1.0)
				c.set_shader_parameter("spall_amount", 0.0) # its blocky patches read as stains on the face
				# settled dust paler and less red than the dune's: with the desert colour the tops of the braids clip
				c.set_shader_parameter("dust_color", Color(0.83, 0.67, 0.45))
				c.set_shader_parameter("edge_wear", 0.4)
				var t := src.get_shader_parameter("tint") as Color
				var mul := TINT_MUL_CLAY if "--clay" in args else TINT_MUL
				c.set_shader_parameter("tint", Color(t.r * mul.r, t.g * mul.g, t.b * mul.b))
				done[src] = c
			m.set_surface_override_material(i, done[src])
