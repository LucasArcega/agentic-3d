"""Internal Blender worker for anatomy.py. Render camera-space normals without scene lighting."""
import bpy
from mathutils import Vector
import math
import sys
from pathlib import Path

out, size, *models = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for model in models:
    bpy.ops.import_scene.gltf(filepath=model)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.cycles.use_denoising = False
scene.cycles.device = "CPU"
scene.render.resolution_percentage = 100
scene.render.resolution_x = scene.render.resolution_y = int(size)
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Raw"
mat = bpy.data.materials.new("Review normals")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
geom = nodes.new("ShaderNodeNewGeometry")
transform = nodes.new("ShaderNodeVectorTransform")
transform.vector_type = "NORMAL"
transform.convert_from = "WORLD"
transform.convert_to = "CAMERA"
links.new(geom.outputs["Normal"], transform.inputs[0])
encode = nodes.new("ShaderNodeVectorMath")
encode.operation = "MULTIPLY_ADD"
encode.inputs[1].default_value = (0.5,) * 3
encode.inputs[2].default_value = (0.5,) * 3
links.new(transform.outputs[0], encode.inputs[0])
emission = nodes.new("ShaderNodeEmission")
links.new(encode.outputs[0], emission.inputs[0])
links.new(emission.outputs[0], nodes["Material Output"].inputs["Surface"])
points = []
for ob in list(scene.objects):
    if ob.type == "MESH":
        points.extend(ob.matrix_world @ Vector(v) for v in ob.bound_box)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    elif ob.type in ("LIGHT", "CAMERA"):
        ob.hide_render = True
lo, hi = [Vector([fn(v[i] for v in points) for i in range(3)]) for fn in (min, max)]
center = (lo + hi) / 2
span = hi - lo
scale = max(math.hypot(span.x, span.y), span.z) * 1.08
cam = bpy.data.cameras.new("Review")
cam.type = "ORTHO"
cam.ortho_scale = scale
cam.clip_start, cam.clip_end = scale / 100, scale * 10
scene.camera = bpy.data.objects.new("Review camera", cam)
scene.collection.objects.link(scene.camera)
for name, degrees in [("front", 0), ("profile", 90), ("three_quarter", 40), ("back", 180), ("opposite", -90)]:
    yaw = math.radians(degrees)
    delta = Vector((math.sin(yaw), -math.cos(yaw), 0)) * (3 * scale)
    scene.camera.location = center + delta
    scene.camera.rotation_euler = (-delta).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(Path(out) / (name + ".png"))
    bpy.ops.render.render(write_still=True)
