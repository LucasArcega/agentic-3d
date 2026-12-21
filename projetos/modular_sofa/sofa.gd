extends SceneBase
## Modular corduroy sofa with ottoman in a photo studio: pleated blue curtain, patchwork shag rug (realism level 4,
## desktop only). Light and floor come from res://shared/studio_softbox.tscn; models from tools/blender_soft_goods.py.
## Drag = orbit | wheel = zoom

const DIR := "res://projetos/modular_sofa/gerado/"
const MODELS := ["sofa_base", "sofa_arms", "sofa_back", "ottoman", "sofa_frame", "curtain"]
const TILE := 0.25 # rug tile side (rug_tile size in the spec)
const RUG_ORIGIN := Vector2(-2.25, -0.17) # world xz of the rug's far left corner
const RUG_TILES := Vector2i(18, 12)

func _build() -> void:
	film_finish = false # own settings: at 7 mm ribs the default aberration reads as coloured moire
	var finish := FilmFinish.attach(cam, 0.018, 0.12)
	((finish.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("aberration", 0.0)
	focus = Vector3(0, 0.717, 0)
	dist = 3.686
	pitch = 0.1214
	yaw = 0.0
	cam.fov = 39.69
	cam.near = 0.05
	cam.far = 40.0
	dist_limits = Vector2(1.2, 4.2)
	pitch_limits = Vector2(0.02, 0.9)
	for m in MODELS:
		var node: Node3D = load(DIR + m + ".glb").instantiate()
		add_child(node)
		MaterialLibrary.apply(node)
	_build_rug()

func _build_rug() -> void:
	var mat := load("res://shared/materials/rug_pile.tres").duplicate() as ShaderMaterial
	mat.set_shader_parameter("patch_map", load(DIR + "rug_map.png"))
	mat.set_shader_parameter("map_origin", RUG_ORIGIN)
	mat.set_shader_parameter("map_size", Vector2(RUG_TILES) * TILE)
	var tufts: Array[Mesh] = []
	var src: Node = load(DIR + "rug.glb").instantiate()
	for mi in src.find_children("*", "MeshInstance3D", true, false):
		tufts.append((mi as MeshInstance3D).mesh)
	src.free()
	var backing := PlaneMesh.new()
	backing.size = Vector2(TILE, TILE)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for j in RUG_TILES.y:
		for i in RUG_TILES.x:
			if i >= 13 and j < 2: # the far edge steps in on the right, as in the reference
				continue
			var at := Vector3(RUG_ORIGIN.x + (i + 0.5) * TILE, 0.004, RUG_ORIGIN.y + (j + 0.5) * TILE)
			_rug_piece(backing, mat, at, 0.0)
			_rug_piece(tufts[rng.randi() % tufts.size()], mat, at, rng.randi() % 4 * PI / 2.0)

func _rug_piece(mesh: Mesh, mat: Material, at: Vector3, turn: float) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = at
	mi.rotation.y = turn
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # roots are darkened in the shader
	add_child(mi)
