class_name AOVolume
## Volumetric ambient occlusion (3D texture) for buildings: inner corners, roof and ground joints, eaves.
## Computed with (physics) rays on a world-space grid; saved to a file and read by the triplanar_relevo shader
## (uniforms ao_volume / ao_origin / ao_size / ao_strength). Works in both renderers.
##   R = fraction of open sky/surroundings (0 = enclosed, ~0.5 = flush with a flat wall, 1 = in the open)
##   G = shelter from above (eave, sill, balcony just above): 1 = covered very close
## Usage (bake, ~20-40 s):  var tex := await AOVolume.bake(parent_node, meshes, aabb, 0.5, ground_height)
##      ResourceSaver.save(tex, path);  AOVolume.apply(["reboco", ...], tex, aabb)

const RAY_LEN := 3.0
const UP_LEN := 3.0

static func _dirs() -> Array[Vector3]:
	# 14 directions: 6 axes + 8 diagonals (full sphere; a wall alongside counts as "half enclosed")
	var d: Array[Vector3] = [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.FORWARD, Vector3.BACK]
	for sx in [-1, 1]:
		for sy in [-1, 1]:
			for sz in [-1, 1]:
				d.append(Vector3(sx, sy, sz).normalized())
	return d

static func bake(parent: Node3D, meshes: Array, box: AABB, voxel: float, ground: Callable = Callable()) -> ImageTexture3D:
	var faces := PackedVector3Array()
	for mi in meshes:
		var m := mi as MeshInstance3D
		var f := m.mesh.get_faces()
		var xf := m.global_transform
		for i in f.size():
			f[i] = xf * f[i]
		faces.append_array(f)
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	parent.add_child(body)
	await parent.get_tree().physics_frame
	await parent.get_tree().physics_frame
	var space := body.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.new()
	q.hit_back_faces = true
	var dirs := _dirs()
	var nx := int(ceil(box.size.x / voxel)) + 1
	var ny := int(ceil(box.size.y / voxel)) + 1
	var nz := int(ceil(box.size.z / voxel)) + 1
	var t0 := Time.get_ticks_msec()
	var open := PackedFloat32Array(); open.resize(nx * ny * nz)
	var shelter := PackedFloat32Array(); shelter.resize(nx * ny * nz)
	var inside := PackedByteArray(); inside.resize(nx * ny * nz)
	for k in nz:
		for j in ny:
			for i in nx:
				var p := box.position + Vector3(i, j, k) * voxel
				var idx := (k * ny + j) * nx + i
				var free := 0.0
				var back := 0
				for d in dirs:
					q.from = p
					q.to = p + d * RAY_LEN
					var hit := space.intersect_ray(q)
					var dist := RAY_LEN
					if not hit.is_empty():
						dist = p.distance_to(hit.position)
						if (hit.normal as Vector3).dot(d) > 0.0:
							back += 1
					if ground.is_valid():
						# ground: cuts the ray where it enters the terrain (4 samples)
						for s in [0.25, 0.5, 0.75, 1.0]:
							var pp: Vector3 = p + d * dist * s
							if pp.y < ground.call(pp.x, pp.z):
								dist = dist * s
								break
					free += dist / RAY_LEN
				open[idx] = free / dirs.size()
				inside[idx] = 1 if back > dirs.size() / 2 or (ground.is_valid() and p.y < ground.call(p.x, p.z)) else 0
				q.from = p
				q.to = p + Vector3.UP * UP_LEN
				var up := space.intersect_ray(q)
				shelter[idx] = 0.0 if up.is_empty() else 1.0 - p.distance_to(up.position) / UP_LEN
	body.queue_free()
	# points inside walls/ground: inherit the mean of outside neighbors (avoids light bleeding in interpolation)
	for _pass in 3:
		var fixed := open.duplicate()
		for k in nz:
			for j in ny:
				for i in nx:
					var idx := (k * ny + j) * nx + i
					if inside[idx] == 0:
						continue
					var s := 0.0; var c := 0
					for o in [Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]:
						var a: int = i + o.x; var b: int = j + o.y; var e: int = k + o.z
						if a < 0 or b < 0 or e < 0 or a >= nx or b >= ny or e >= nz:
							continue
						var n := (e * ny + b) * nx + a
						if inside[n] == 0:
							s += open[n]; c += 1
					if c > 0:
						fixed[idx] = s / c
						inside[idx] = 2
		open = fixed
		for idx in inside.size():
			if inside[idx] == 2:
				inside[idx] = 0
	var slices: Array[Image] = []
	for k in nz:
		var data := PackedByteArray(); data.resize(nx * ny * 2)
		for j in ny:
			for i in nx:
				var idx := (k * ny + j) * nx + i
				var o := (j * nx + i) * 2
				data[o] = int(clampf(open[idx], 0.0, 1.0) * 255.0)
				data[o + 1] = int(clampf(shelter[idx], 0.0, 1.0) * 255.0)
		slices.append(Image.create_from_data(nx, ny, false, Image.FORMAT_RG8, data))
	var tex := ImageTexture3D.new()
	tex.create(Image.FORMAT_RG8, nx, ny, nz, false, slices)
	print("AOVolume: %dx%dx%d in %.1f s" % [nx, ny, nz, (Time.get_ticks_msec() - t0) / 1000.0])
	return tex

## Binds the volume to the library materials. box = the same AABB used for the bake; the covered size is the grid's.
static func apply(material_names: Array, tex: ImageTexture3D, box: AABB, voxel: float, strength := 1.0) -> void:
	var size := Vector3(tex.get_width() - 1, tex.get_height() - 1, tex.get_depth() - 1) * voxel
	# UVW of texel i: (i + 0.5) / n -> origin and size adjusted to the center of the first/last texel
	var n := Vector3(tex.get_width(), tex.get_height(), tex.get_depth())
	var full := size * n / (n - Vector3.ONE)
	var origin := box.position - (full - size) * 0.5
	for name in material_names:
		var m := MaterialLibrary.get_material(name) as ShaderMaterial
		if m == null:
			continue
		m.set_shader_parameter("ao_volume", tex)
		m.set_shader_parameter("ao_origin", origin)
		m.set_shader_parameter("ao_size", full)
		m.set_shader_parameter("ao_strength", strength)
