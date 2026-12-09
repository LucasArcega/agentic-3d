class_name FilmFinish
## Prende um quad de pós-processo (shared/film_finish.gdshader) à câmera: vinheta, grão e aberração leve.
## Uso: FilmFinish.attach(camera)

static func attach(camera: Camera3D, grain := 0.035, vignette := 0.32) -> MeshInstance3D:
	var quad := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2(1, 1)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shared/film_finish.gdshader")
	mat.set_shader_parameter("grain", grain)
	mat.set_shader_parameter("vignette", vignette)
	mat.render_priority = 126 # 127 fica para transparentes que precisam ficar por cima (fumaça): a cópia da tela é anterior a eles
	mesh.material = mat
	quad.mesh = mesh
	quad.extra_cull_margin = 16384.0 # nunca é descartado (o vértice ignora a transformação)
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	camera.add_child(quad)
	return quad
