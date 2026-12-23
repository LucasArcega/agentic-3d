"""Pedestal frieze of the Isis statue: frame, seated hounds, lotuses, sprigs, ankh and the corner cartouches.

Outlines traced on the front view (360/isis/, crop of z 0-2.1 at 190.5 px/m); the four faces carry the same drawing on
the views, the side ones 8% wider. Writes modelos/isis_statue_frieze_<face>.relief.json and runs tools/relief_panel.py.
Run: python projetos/divine_triad/modelos/isis_statue_frieze_gen.py  -> gerado/isis_statue_frieze_<face>_relief.glb
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HX, HY, DEPTH, ZC, H = 2.40, 2.60, 0.13, 1.09, 1.38


def px(points):
    """Crop pixels -> panel metres (u from the centre, v from ZC)."""
    return [[round((x * 0.84 - 420) / 160, 3), round(2.1 - (y - 610) / 190.5 - ZC, 3)] for x, y in points]


def poly(points, h, rnd, base=0.0, mirror=True):
    return {"shape": "poly", "points": px(points), "h": h, "round": rnd, "base": base, "mirror": mirror}


def line(points, width, h, mirror=True):
    return {"shape": "line", "points": px(points), "width": width, "h": h, "mirror": mirror}


def lotus(x, w, top, stem):
    out = [line([(x, top + 80), (x, stem)], 0.055, 0.45)]
    n = 7
    for i in range(n):                              # fan of petals, the outer ones shorter
        a = (i - (n - 1) / 2) / ((n - 1) / 2)
        tx, ty = x + a * w / 2, top + 16 * a * a
        out.append(poly([(x + a * 5, top + 56), (x + a * w * .30 - 6, top + 26), (tx - 3, ty), (tx + 3, ty),
                         (x + a * w * .30 + 6, top + 28)], 0.55, 0.035))
    out.append(poly([(x - 21, top + 48), (x + 21, top + 48), (x + 13, top + 66), (x + 9, top + 84), (x - 9, top + 84),
                     (x - 13, top + 66)], 0.62, 0.06))
    return out


HOUND = [
    poly([(268, 742), (280, 760), (302, 763), (308, 785), (318, 815), (321, 850), (324, 880), (350, 889), (352, 901),
          (302, 902), (294, 872), (278, 845), (262, 872), (262, 902), (185, 902), (168, 880), (170, 848), (188, 815),
          (222, 788), (252, 764)], 0.72, 0.22),                                                     # trunk, foreleg
    poly([(268, 752), (270, 722), (280, 708), (302, 712), (318, 727), (337, 739), (333, 751), (310, 758), (302, 772),
          (285, 775)], 0.55, 0.12, 0.22),                                                                  # head
    poly([(275, 722), (276, 704), (282, 690), (291, 706), (293, 720)], 0.5, 0.05, 0.25),                 # ears
    poly([(300, 716), (303, 703), (309, 694), (315, 712), (314, 724)], 0.45, 0.05, 0.2),
    poly([(182, 880), (186, 845), (208, 826), (234, 834), (242, 860), (228, 886), (204, 896)], 0.5, 0.16, 0.45),  # thigh
    poly([(190, 902), (194, 888), (250, 886), (264, 895), (262, 902)], 0.45, 0.05, 0.35),                 # hind paw
    poly([(284, 800), (302, 806), (312, 840), (314, 884), (300, 884), (292, 845)], 0.4, 0.07, 0.5),        # foreleg
    line([(272, 758), (288, 768), (306, 764)], 0.035, 0.95),                                             # collar
    line([(186, 898), (164, 890), (158, 872), (163, 855)], 0.055, 0.6),                                   # tail
]
SPRIG = [line([(400, 902), a, b], 0.03, 0.4) for a, b in (
    ((388, 850), (346, 808)), ((384, 865), (350, 838)), ((394, 840), (366, 790)), ((410, 850), (436, 800)),
    ((414, 862), (440, 822)), ((412, 872), (442, 850)))]
SPRIG += [poly([(x + dx, y + dy), (x + 5, y + 1), (x - dx, y - dy), (x - 5, y - 1)], 0.6, 0.03)      # buds
          for x, y, dx, dy in ((350, 808, 10, 12), (354, 838, 13, 8), (368, 792, 7, 14), (434, 802, -9, 14),
                               (437, 824, -11, 11), (440, 851, -13, 6))]


def face(width):
    k = width / (2 * HX)
    shapes = [{"shape": "rect", "at": [0, 0], "size": [width + 1, H + 1], "h": 1.0},
              {"shape": "rect", "at": [0, 0.03], "size": [3.74 * k, 1.13], "h": 0.0}]
    for sd in (-1, 1):
        x = sd * 2.10 * k
        shapes += [{"shape": "rect", "at": [x, 0.03], "size": [0.31, 1.06], "h": 0.45},
                   {"shape": "rect", "at": [x, 0.03], "size": [0.23, 0.98], "h": 0.85, "border": 0.03},
                   {"shape": "ankh", "at": [x, 0.33], "height": 0.25, "h": 0.9},
                   {"shape": "rect", "at": [x, -0.10], "size": [0.03, 0.62], "h": 0.85}]
        shapes += [{"shape": "rect", "at": [x, v], "size": [s, 0.03], "h": 0.85}
                   for v, s in ((0.12, .11), (0.0, .15), (-0.12, .10), (-0.24, .15), (-0.38, .12))]
    figures = HOUND + SPRIG + lotus(403, 100, 700, 902) + lotus(200, 80, 700, 850)
    for f in figures:
        f = json.loads(json.dumps(f))
        f["points"] = [[round(u * k, 3), v] for u, v in f["points"]]
        shapes.append(f)
    # ankh: loop, crossbar and flared stem
    shapes.append(line([(507, 792), (482, 755), (478, 722), (492, 702), (510, 698), (528, 702), (542, 722), (538, 755),
                        (513, 792)], 0.085, 0.8, False))
    for pts in ([(451, 772), (500, 780), (520, 780), (561, 772), (561, 801), (520, 794), (500, 794), (451, 801)],
                [(502, 786), (518, 786), (526, 897), (486, 897)]):
        shapes.append(dict(poly(pts, 0.8, 0.04, 0, False), smooth=False))
    return shapes


def build(name, width, at, yaw):
    spec = {"out": "projetos/divine_triad/gerado/isis_statue_frieze_%s_relief" % name, "material": "sandstone",
            "size": [width, H], "at": at, "yaw": yaw, "depth": DEPTH, "offset": 0.0, "skirt": -1.5 * DEPTH, "cell": 0.017,
            "max_tris": 50000, "soft": 0.45, "shapes": face(width)}
    path = ROOT / ("projetos/divine_triad/modelos/isis_statue_frieze_%s.relief.json" % name)
    path.write_text(json.dumps(spec), encoding="utf-8")
    return subprocess.run([sys.executable, str(ROOT / "tools/relief_panel.py"), str(path)], check=True,
                          capture_output=True, text=True).stdout


FACES = [("front", 2 * HX, [0, -(HY - DEPTH), ZC], 0), ("back", 2 * HX, [0, HY - DEPTH, ZC], 180),
         ("right", 2 * HY, [HX - DEPTH, 0, ZC], 90), ("left", 2 * HY, [-(HX - DEPTH), 0, ZC], -90)]
with ThreadPoolExecutor(4) as ex:
    for line_ in ex.map(lambda a: build(*a), FACES):
        print(line_, end="")
