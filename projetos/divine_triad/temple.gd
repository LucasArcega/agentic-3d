extends SceneBase
## Divine Triad: ruined Egyptian temple in the desert at noon (three sandstone colossi, terrace, processional avenue).
## Plan: modelos/divine_triad_temple.plano.md/.json. Sky, sun and haze come from res://shared/outdoor_desert_noon.tscn.
## Every Sculta model is placed at the origin (its coordinates are already global, Z-up -> Y-up by the glb export).
## Realism level 4: desktop only (Forward+), see .claude/rules/realismo-nivel-4.md.
## Drag = orbit | wheel = zoom

const DIR := "res://projetos/divine_triad/"
const MODELS := ["terrace", "central_pedestal", "anubis_jackal", "osiris_bust", "horus_colossus", "isis_colossus",
	"avenue", "rocks", "sand_drifts"]
## Colossus bodies from tools/blender_figure.py (MPFB human, posed to the plan joints): gerado/<name>.glb
const BODIES := ["horus_body", "isis_body", "horus_head", "osiris_body", "osiris_head", "boulders"]  # "debris" (gerado/debris.glb): reviewers read it as repeated dice (final23, final24)
## Fit of the side colossi to the reference silhouettes (realism_mode match, tools/validate.py overlay): body + Sculta
## accessories move and scale together about the figure's foot on the terrace, so wig, collar and head stay fitted
## (scaling only the MPFB body pierced them). [pivot, scale, offset, optional lean [k, y_fixed]: x += k * (y - y_fixed),
## the reference's Isis has her hips ~0.9 m right of her head]; at ~88 m one metre is ~19.5 px of the 1448 px shot.
const HORUS_FIT := [Vector3(-24.0, 4.62, -7.0), Vector3(1.06, 1.05, 1.06), Vector3(1.6, 0.0, 0.0)]
const ISIS_FIT := [Vector3(24.3, 4.62, -5.0), Vector3(1.08, 1.025, 1.08), Vector3(-3.25, 0.0, 0.0), [-0.025, 40.0]]
## Osiris bust: about the top slab of the pedestal (Sculta (0, 10, 20))
const OSIRIS_FIT := [Vector3(0.0, 20.0, -10.0), Vector3(1.055, 1.055, 1.055), Vector3(-0.25, 0.0, 0.0)]
const FIT := {"horus_body": HORUS_FIT, "horus_head": HORUS_FIT, "horus_colossus": HORUS_FIT,
	"isis_body": ISIS_FIT, "isis_colossus": ISIS_FIT, "osiris_body": OSIRIS_FIT, "osiris_head": OSIRIS_FIT,
	"osiris_bust": OSIRIS_FIT}
## Sand foot per model, on its sandstone surfaces: [base height where the piece meets the ground (m), band height,
## amount]. Colossi and pedestal stand on the terrace; the avenue stelae show their plinth with only a little sand
## (the library default, 1.5 m from the origin, painted their lower half as dune and read as buried)
const FOOT_BASE := {"horus_colossus": [4.62, 1.6, 0.6], "isis_colossus": [4.62, 1.6, 0.6],
	"central_pedestal": [3.8, 1.6, 0.6], "avenue": [0.1, 0.35, 0.5]}
## Per-model multiplier on the library tint, measured against the reference (realism_mode match): the pedestal reads
## darker and browner than the colossi there (CIELAB L* 47 vs 57)
const TINT_MUL := {"central_pedestal": Color(0.74, 0.71, 0.73)}

var terrain := TerrainData.load_file(DIR + "gerado/terrain.bin")

func _build() -> void:
	film_finish = false # FilmFinish fringes read as a bug on the statue edges (level-4 review)
	_build_terrain()
	_place_models()
	_blown_dust()

	# reference framing (tools/plan_check.py): ~85 m in front of the terrace, eye ~5.6 m above the sand
	focus = Vector3(-0.49, 13.33, -2.26)
	yaw = 0.0104
	pitch = -0.0914
	dist = 85.0
	cam.fov = 35.09
	dist_limits = Vector2(10.0, 400.0)
	pitch_limits = Vector2(-0.3, 0.9)

func _build_terrain() -> void:
	var mesh := MeshInstance3D.new()
	mesh.name = "Dunes"
	mesh.mesh = terrain.build_mesh()
	mesh.material_override = MaterialLibrary.get_material("sand")
	add_child(mesh)

func _place_models() -> void:
	ArchDetail.edge_scale = 1.0
	var paths := []
	for m in MODELS:
		paths.append(DIR + "modelos/%s.glb" % m)
	for m in BODIES:
		paths.append(DIR + "gerado/%s.glb" % m)
	for path: String in paths:
		var m := path.get_file().get_basename()
		if not ResourceLoader.exists(path): # models arrive one by one while the plan is being built
			continue
		var node := (load(path) as PackedScene).instantiate() as Node3D
		node.name = m
		add_child(node)
		# far mesas (800-1400 m, 100 m faces): no edge wobble, or ArchDetail splits them into >1 M triangles
		var far := [] # [mesh, its parent]
		for mi in node.find_children("mesas*", "MeshInstance3D", true, false) + \
				node.find_children("ridges*", "MeshInstance3D", true, false):
			far.append([mi, mi.get_parent()])
			mi.get_parent().remove_child(mi)
		ArchDetail.process(node)
		if FIT.has(m):
			var pv: Vector3 = FIT[m][0]
			var b := Basis.from_scale(FIT[m][1])
			node.transform = Transform3D(b, pv - b * pv + FIT[m][2])
			if FIT[m].size() > 3:
				var k: float = FIT[m][3][0]
				var lean := Transform3D(Basis(Vector3.RIGHT, Vector3(k, 1.0, 0.0), Vector3.BACK), Vector3(-k * FIT[m][3][1], 0, 0))
				node.transform = lean * node.transform
		for f in far:
			(f[1] as Node).add_child(f[0])
		MaterialLibrary.apply(node)
		if FOOT_BASE.has(m):
			_foot_base(node, FOOT_BASE[m], TINT_MUL.get(m, Color.WHITE))
	_distant_mesas()

## Far mesas (rocks.glb part "mesas", 800-1400 m away): the library rock_desert repeats every ~8 m, which turns
## 100 m faces into a visible grid; a coarser copy of the same library material keeps them reading as geology.
func _distant_mesas() -> void:
	var rocks := get_node_or_null("rocks")
	if rocks == null:
		return
	for mi in rocks.find_children("ridges*", "MeshInstance3D", true, false) + \
			rocks.find_children("mesas*", "MeshInstance3D", true, false):
		var m := (MaterialLibrary.get_material("rock_desert") as ShaderMaterial).duplicate() as ShaderMaterial
		m.set_shader_parameter("tex_scale", 0.012)
		m.set_shader_parameter("relief_depth", 0.0)
		# warm layered sandstone, like the reference's far crests (not grey cut-outs)
		m.set_shader_parameter("tint", Color(1.25, 0.95, 0.6))
		m.set_shader_parameter("strata_amount", 0.5)
		m.set_shader_parameter("strata_spacing", 4.0)
		(mi as MeshInstance3D).material_override = m


## Blown dust at Horus's feet, drifting off the left terrace end (as in the reference). FogVolume: Forward+ only.
func _blown_dust() -> void:
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		return
	var mat := FogMaterial.new()
	mat.density = 0.08
	mat.albedo = Color(0.95, 0.8, 0.6)
	mat.height_falloff = 0.6
	mat.edge_fade = 0.6
	# backlit from the far side the dust read as a dark floating smear: sunlit sand dust glows a little on its own
	mat.emission = Color(0.55, 0.42, 0.28)
	var fv := FogVolume.new()
	fv.name = "BlownDust"
	fv.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
	fv.size = Vector3(40.0, 10.0, 28.0)
	fv.material = mat
	fv.position = Vector3(-28.0, 2.0, 0.0)
	add_child(fv)


## Per-node copies of the library sandstone materials with the sand foot set per model (FOOT_BASE).
func _foot_base(node: Node, foot: Array, tint_mul: Color) -> void:
	var done := {}
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for i in m.mesh.get_surface_count():
			var src := m.get_active_material(i) as ShaderMaterial
			if src == null or not src.resource_path.get_file().begins_with("sandstone"):
				continue
			if not done.has(src):
				var c := src.duplicate() as ShaderMaterial
				c.set_shader_parameter("foot_sand_base", foot[0])
				c.set_shader_parameter("foot_sand_height", foot[1])
				c.set_shader_parameter("foot_sand_amount", foot[2])
				c.set_shader_parameter("foot_sand_color", Color(0.9, 0.62, 0.34)) # paler than the dune: dust, not a red band
				var t: Variant = c.get_shader_parameter("tint")
				if t is Color:
					c.set_shader_parameter("tint", (t as Color) * tint_mul)
				done[src] = c
			m.set_surface_override_material(i, done[src])
