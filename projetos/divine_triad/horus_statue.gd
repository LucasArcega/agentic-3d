extends SceneBase
## Horus statue on its pedestal, alone, as on the four 4K views in 360/horus/ (the standard references).
## Turnaround scene: the camera stays in front (orthographic, like the sheet) and the statue turns (--turn=deg), so
## the sheet light (shared/studio_sheet.tscn, upper left) is the same in every view. Match by numbers against the four
## views: validate.horus_statue.json, references cut by tools/views_to_refs.py (modelos/horus_statue.views.json).
## Model at the origin: Sculta (0, 0, 0) = centre of the pedestal bottom, front = -y.
## --turn=deg turns the statue; --clay renders it untextured (form phase); --relief loads
## gerado/<part>_relief.glb (tools/project_relief.py) instead of the plain parts.
## Drag = orbit | wheel = zoom

const DIR := "res://projetos/divine_triad/"
## Sculta pedestal and accessories, MPFB body (tools/blender_figure.py), falcon head (tools/blender_sculpt.py)
const AI_MESH := "gerado/horus_statue_ai_fit.glb"
const PARTS := ["modelos/horus_statue_pedestal.glb", "modelos/horus_statue.glb", "gerado/horus_statue_body.glb", "gerado/horus_statue_head.glb"]

## Multiplier on the library sandstone tint per part, from the linear colour ratio reference / render over the figure
## pixels (tools/match_color.py, damped with exponent 0.5: the rendered colour moves ~quadratically with the tint): the sheet's stone is ochre, paler than the temple's
const TINT_MUL := {"horus_statue_pedestal": Color(0.914, 0.867, 2.130), "default": Color(0.825, 0.773, 1.855)}

## Shader parameters zeroed by --clay (texture detail of shared/materials/triplanar_relevo.gdshader)
const CLAY_OFF := ["albedo_contrast", "normal_strength", "relief_depth", "variation", "strata_amount", "dust_amount",
	"grime_amount", "edge_wear", "spall_amount", "crack_amount", "strata_patchiness", "peel_amount", "drip_amount"]

var statue := Node3D.new()

func _build() -> void:
	film_finish = false # a model sheet has no grain or vignette
	statue.name = "Statue"
	add_child(statue)
	ArchDetail.edge_scale = 0.5
	# --ai: the whole statue as one AI-generated base mesh (tools/ai_mesh.py + tools/blender_fit_mesh.py, see
	# gerado/ORIGEM.md) instead of the modelled parts
	# --ai=<name> picks gerado/<name>_fit.glb (another base mesh)
	var ai_mesh := AI_MESH
	var use_ai := "--ai" in args
	for arg in args:
		if arg.begins_with("--ai="):
			ai_mesh = "gerado/%s_fit.glb" % arg.trim_prefix("--ai=")
			use_ai = true
	var parts: Array = [ai_mesh] if use_ai else PARTS
	for p: String in parts:
		if not ResourceLoader.exists(DIR + p): # parts arrive one by one while modelling
			continue
		# --paint with a baked colour texture (tools/project_relief.py "texture": gerado/<name>_paint.glb): the .glb
		# brings its own material, the same authorised exception as the vertex-colour paint below
		var textured := DIR + p.replace("_fit.glb", "_paint.glb")
		if use_ai and "--paint" in args and textured != DIR + p and ResourceLoader.exists(textured):
			var tex_node := (load(textured) as PackedScene).instantiate() as Node3D
			tex_node.name = p.get_file().get_basename()
			statue.add_child(tex_node)
			continue
		# carved variant from tools/project_relief.py (modelos/horus_statue.project.json), only with --relief: on the
		# r15 forms it does not raise the line score yet (sessoes/2026-12-11-fluxo-por-etapas.md)
		var relief := DIR + "gerado/%s_relief.glb" % p.get_file().get_basename()
		var carved := ResourceLoader.exists(relief) and "--relief" in args
		var source := relief if carved else DIR + p
		# Reproducible local studies, without swapping the published head between captures.
		if p == "gerado/horus_statue_head.glb" and OS.has_feature("editor"):
			for arg in args:
				if arg.begins_with("--face-step="):
					var step := int(arg.trim_prefix("--face-step="))
					source = "res://build/horus_steps/head_%d.glb" % step
					if step < 1 or step > 5 or not ResourceLoader.exists(source):
						push_error("Missing head study: " + source)
						return
					carved = false
		var node := (load(source) as PackedScene).instantiate() as Node3D
		node.name = p.get_file().get_basename()
		statue.add_child(node)
		if not carved and not use_ai: # the carved mesh is already dense; ArchDetail would wobble the carving
			ArchDetail.process(node)
		if "--paint" in args and carved:
			# colour projected from the sheet views (vertex colour, tools/project_relief.py "color": true): the one
			# surface outside MaterialLibrary, an authorised exception for the AI base mesh (gerado/ORIGEM.md)
			var painted := StandardMaterial3D.new()
			painted.vertex_color_use_as_albedo = true
			painted.roughness = 0.9
			for mi in node.find_children("*", "MeshInstance3D", true, false):
				(mi as MeshInstance3D).material_override = painted
			continue
		MaterialLibrary.apply(node)
		_sheet_material(node, TINT_MUL.get(node.name, TINT_MUL["default"]))
	for arg in args:
		if arg.begins_with("--turn="):
			statue.rotation.y = deg_to_rad(arg.trim_prefix("--turn=").to_float())
	focus = Vector3(0.0, 7.8875, 0.0)
	yaw = 0.0
	pitch = 0.06
	dist = 60.0
	dist_limits = Vector2(8.0, 120.0)
	auto_orbit = 0.0

## Per-part copies of the library sandstone: no sand foot (the library paints a dune-coloured foot 1.5 m above the
## origin; a statue on a sheet has none) and the sheet's colour (TINT_MUL). With --clay (form phase of the match) the
## surface keeps only its mean colour: no grain, cracks, strata, dust or wear, so SSIM compares form, not texture.
func _sheet_material(node: Node, tint_mul: Color) -> void:
	var clay := "--clay" in args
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
				if clay:
					for k in CLAY_OFF:
						c.set_shader_parameter(k, 0.0)
				var t: Variant = c.get_shader_parameter("tint")
				if t is Color:
					c.set_shader_parameter("tint", (t as Color) * tint_mul)
				done[src] = c
			m.set_surface_override_material(i, done[src])
