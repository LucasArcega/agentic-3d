"""Writes modular_sofa.soft.json (input of tools/blender_soft_goods.py), tag.png and build.json.

    python projetos/modular_sofa/modelos/make_spec.py

Sizes come from the camera fit over the reference (modular_sofa.plano.json); edit them here, never in the JSON.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
P = "projetos/modular_sofa/"
OUT = P + "gerado/"
SPEC = P + "modelos/modular_sofa.soft.json"
GEN = "tools/blender_soft_goods.py"
REF = P + "modelos/modular_sofa.ref.jpg"
TAG = P + "modelos/tag.png"
CAMERA = json.loads((HERE / "modular_sofa.plano.json").read_text(encoding="utf8"))["camera"]


def cushion(name, size, at, z0, corner, edge, bulge, seed, **extra):
    return dict(kind="cushion", name=name, size=size, at=at, z0=z0, corner=corner, edge=edge, bulge=bulge, seed=seed,
                step=0.006, **extra)


def leg(name, side, y):
    return dict(kind="tube", name=name, material="painted_steel", radius=0.0065, bend=0.03,
                points=[[side * 0.8, y, 0.213], [side * 1.012, y, 0.213], [side * 1.02, y, 0.5]])


ARM = dict(pucker=0.0022, wrinkle=0.005, squareness=3.9, inflate=0.026)
BACK = dict(wrinkle=0.005, squareness=5.5, inflate=0.01)
MODELS = {
    "sofa_base": [
        cushion("mattress_lower", [1.99, 0.76, 0.196], [0, -0.03], 0.02, 0.028, 0.014, [0.008, 0.002, 0.0, 0.01], 1, wrinkle=0.003),
        cushion("mattress_seat", [1.99, 0.76, 0.212], [0, -0.03], 0.213, 0.042, 0.022, [0.009, 0.01, 0.0, 0.012], 2, wrinkle=0.004),
        dict(kind="tag", name="tag", material="woven_tag", size=[0.06, 0.034], at=[-0.84, -0.41, 0.219], texture=TAG)],
    "sofa_arms": [
        cushion("arm_left", [0.325, 0.74, 0.29], [-0.853, -0.01], 0.435, 0.08, 0.045, [0, 0, 0, 0.016], 3, **ARM),
        cushion("arm_right", [0.325, 0.74, 0.29], [0.853, -0.01], 0.435, 0.08, 0.045, [0, 0, 0, 0.016], 4, **ARM)],
    "sofa_back": [
        cushion("back_left", [0.725, 0.25, 0.285], [-0.374, 0.215], 0.43, 0.06, 0.04, [0, 0, 0, 0.022], 5, **BACK),
        cushion("back_right", [0.725, 0.25, 0.285], [0.374, 0.215], 0.43, 0.06, 0.04, [0, 0, 0, 0.022], 6, **BACK)],
    "ottoman": [
        cushion("ottoman_lower", [0.95, 0.67, 0.196], [0.431, -0.755], 0.02, 0.028, 0.014, [0.008, 0.002, 0.0, 0.009], 7, wrinkle=0.003),
        cushion("ottoman_upper", [0.95, 0.67, 0.212], [0.431, -0.755], 0.213, 0.042, 0.022, [0.009, 0.01, 0.0, 0.01], 8, wrinkle=0.004)],
    "sofa_frame": [leg("leg_lf", -1, -0.31), leg("leg_lb", -1, 0.22), leg("leg_rf", 1, -0.31), leg("leg_rb", 1, 0.22)],
    "curtain": [dict(kind="curtain", name="curtain", material="curtain_fabric", x=[-6.0, 6.0], y=0.465, height=3.1, clearance=0.004,
                     slope=1.35, amplitude=0.095, profile=dict(image=REF, camera=CAMERA, rows=[60, 250, 450, 650, 850]))],
    "rug": [dict(kind="rug_tile", name="tuft", material="rug_pile", size=0.25, variants=4, spacing=0.0085,
                 length=0.036, radius=0.0027, curl=2.2, segments=4, sides=3)],
}


def target(model):
    inputs = [GEN, SPEC] + {"curtain": [REF], "sofa_base": [TAG]}.get(model, [])
    cmd = ["blender45", "--background", "--factory-startup", "--python-exit-code", "1", "--python", GEN, "--", SPEC, model]
    return dict(inputs=inputs, outputs=[OUT + model + ".glb"], commands=[cmd])


def tag_texture():
    """Woven blue label. The lettering of the reference is not legible; this is its closest reading."""
    im = Image.new("RGB", (512, 290), (4, 40, 135))
    d = ImageDraw.Draw(im)
    for y in range(0, 290, 4):
        d.line((0, y, 512, y), fill=(3, 33, 118))
    d.text((256, 140), "brflex", font=ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 135), fill=(232, 230, 222), anchor="mm")
    im.save(HERE / "tag.png")


def rug_map():
    """Patchwork of the rug, 1 px = 1 cm, seen from above with the far edge first (corners read off the reference)."""
    dark, light, pale = (140, 101, 74), (196, 147, 114), (224, 186, 156)
    x0, far = -2.25, 0.17
    patches = [  # x range, Sculta y range (far, near), colour; later ones cover earlier ones
        (-2.25, 2.25, far, -2.83, dark), (-2.25, -0.95, far, -0.04, light), (-0.96, -0.21, -0.04, -0.75, pale),
        (0.45, 2.25, far, -0.75, pale), (-0.55, -0.18, -0.75, -1.18, light), (-0.18, 0.9, -0.75, -1.16, pale),
        (0.9, 2.25, -0.75, -1.16, light), (-0.18, 0.2, -1.16, -1.75, light), (0.2, 2.25, -1.16, -1.9, pale),
        (-2.25, -1.3, -1.5, -2.1, light), (0.9, 1.7, -1.9, -2.4, light), (-0.6, 0.4, -2.2, -2.83, pale)]
    im = Image.new("RGB", (450, 300))
    d = ImageDraw.Draw(im)
    for a, b, y0, y1, c in patches:
        box = [(a - x0) * 100, (far - y0) * 100, (b - x0) * 100 - 1, (far - y1) * 100 - 1]
        d.rectangle([round(v) for v in box], fill=c)
    im.save(HERE.parent / "gerado" / "rug_map.png")


spec = dict(models={k: dict(output=OUT + k + ".glb", items=v) for k, v in MODELS.items()})
(HERE / "modular_sofa.soft.json").write_text(json.dumps(spec, indent=1), encoding="utf8")
build = dict(targets={k: target(k) for k in MODELS}, default=list(MODELS), godot=True)
(HERE.parent / "build.json").write_text(json.dumps(build, indent=2), encoding="utf8")
tag_texture()
rug_map()
