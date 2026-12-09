class_name FilmFinish
## Attaches a post-process quad (shared/film_finish.gdshader) to the camera: vignette, grain and slight aberration.
## Usage: FilmFinish.attach(camera)

static func attach(camera: Camera3D, grain := 0.035, vignette := 0.32) -> MeshInstance3D:
	var quad := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2(1, 1)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shared/film_finish.gdshader")
	mat.set_shader_parameter("grain", grain)
	mat.set_shader_parameter("vignette", vignette)
	mat.render_priority = 126 # 127 is reserved for transparents that must stay on top (smoke): the screen copy happens before them
	mesh.material = mat
	quad.mesh = mesh
	quad.extra_cull_margin = 16384.0 # never culled (the vertex shader ignores the transform)
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	camera.add_child(quad)
	return quad
