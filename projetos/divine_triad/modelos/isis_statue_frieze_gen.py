"""Pedestal frieze of the Isis statue: frame, seated hounds, lotuses, sprigs, ankh and the corner cartouches.

Outlines traced on the front view (360/isis/, crop of z 0-2.1 at 190.5 px/m); the side faces are 8% wider. Hound,
lotus, leaves and cartouches come from the right view, the sharpest one; leaves grow on the right face, a vine on the back. Writes modelos/isis_statue_frieze_<face>.relief.json and runs tools/relief_panel.py.
Run: python projetos/divine_triad/modelos/isis_statue_frieze_gen.py  -> gerado/isis_statue_frieze_<face>_relief.glb
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HX, HY, DEPTH, ZC, H = 2.50, 2.70, 0.13, 1.09, 1.38


def px(points):
    """Crop pixels -> panel metres (u from the centre, v from ZC)."""
    return [[round((x * 0.84 - 420) / 160, 3), round(2.1 - (y - 610) / 190.5 - ZC, 3)] for x, y in points]


def poly(points, h, rnd, base=0.0, mirror=True):
    return {"shape": "poly", "points": px(points), "h": h, "round": rnd, "base": base, "mirror": mirror}


def line(points, width, h, mirror=True):
    return {"shape": "line", "points": px(points), "width": width, "h": h, "mirror": mirror}


def pr(points):
    """Pixels of the right view crop (180, 2310)-(600, 2582) at 4x -> panel metres, back to the width of the front face."""
    return [[round((x / 4 - 420) / 160 / 1.083, 3), round((272 - y / 4) / 160 - ZC + 0.03, 3)] for x, y in points]


def rp(points, h, rnd, base=0.0, smooth=True):
    return {"shape": "poly", "points": pr(points), "h": h, "round": rnd, "base": base, "mirror": True, "smooth": smooth}


def rl(points, width, h):
    return {"shape": "line", "points": pr(points), "width": width, "h": h, "mirror": True}


def lotus(cx, stem, w=180):
    out = [rl([(cx, 360), (cx, stem)], 0.055, 0.5)]
    n = 9
    for i in range(n):                              # fan of petals with a groove between them
        a, b = (2 * i + 0.16) / n - 1, (2 * i + 1.84) / n - 1
        m = (a + b) / 2
        out.append(rp([(cx + .27 * w * a, 280), (cx + .55 * w * a, 200), (cx + w * a, 84 + 80 * a * a),
                       (cx + w * m, 74 + 80 * m * m), (cx + w * b, 84 + 80 * b * b), (cx + .55 * w * b, 200),
                       (cx + .27 * w * b, 280)], 0.70, 0.030, 0, False))
    out.append(rp([(cx + x * .92, y) for x, y in (
        (-62, 272), (62, 272), (62, 296), (42, 322), (28, 350), (28, 374), (-28, 374), (-28, 350), (-42, 322), (-62, 296))],
        0.82, 0.05, 0, False))
    return out


HOUND = [
    rp([(885, 170), (850, 250), (830, 310), (770, 375), (690, 425), (610, 480), (550, 550), (527, 630), (535, 695), (560, 738),
        (700, 738), (760, 680), (820, 615), (880, 575), (915, 640), (950, 700), (985, 738), (1130, 738), (1120, 705), (1062, 688),
        (1040, 640), (1012, 560), (1000, 520), (1025, 470), (1020, 390), (995, 330), (995, 280), (940, 270)], 0.72, 0.15),  # trunk
    rp([(905, 190), (940, 145), (990, 140), (1040, 165), (1090, 200), (1152, 228), (1150, 255), (1125, 275), (1060, 270),
        (1010, 285), (960, 285), (920, 255)], 0.60, 0.07, 0.35),                                          # head
    rp([(880, 48), (865, 110), (880, 168), (925, 175), (937, 130), (905, 75)], 0.5, 0.035, 0.38),        # ears
    rp([(975, 50), (942, 120), (947, 142), (993, 142), (990, 90)], 0.4, 0.035, 0.3),
    rp([(600, 560), (650, 520), (710, 515), (755, 550), (760, 610), (730, 660), (670, 700), (590, 725), (560, 690), (565, 620)],
       0.40, 0.08, 0.62),                                                                                  # thigh
    rp([(640, 738), (655, 706), (740, 692), (820, 695), (860, 712), (864, 738)], 0.45, 0.035, 0.40),      # hind paw
    rp([(870, 500), (930, 515), (965, 550), (975, 640), (1000, 695), (1060, 712), (1066, 738), (985, 738), (950, 700), (910, 630),
        (875, 560)], 0.40, 0.045, 0.55),                                                                   # foreleg
    rl([(832, 312), (890, 360), (960, 392), (1018, 388)], 0.028, 1.02),                                   # collar
    rl([(975, 190), (998, 183), (1022, 192)], 0.022, 1.08),                                               # eye
]
TAIL = [line([(186, 898), (164, 890), (158, 872), (163, 855)], 0.055, 0.6)]
TAIL_LEAF = [rl([(545, 705), (500, 732), (450, 715), (430, 650), (430, 570)], 0.05, 0.6),
             rp([(370, 330), (430, 370), (480, 430), (488, 490), (460, 550), (435, 590), (410, 560), (365, 530), (350, 480),
                 (365, 420)], 0.62, 0.06),
             rl([(376, 350), (420, 450), (432, 580)], 0.022, 0.85)]
LEAVES = [rp([(1100, 380), (1180, 400), (1240, 460), (1255, 530), (1235, 572), (1190, 550), (1115, 520), (1120, 440)], 0.62, 0.05),
          rl([(1112, 395), (1185, 470), (1235, 565)], 0.022, 0.85), rl([(1235, 560), (1265, 630), (1272, 742)], 0.045, 0.5),
          rp([(1450, 455), (1467, 482), (1505, 530), (1440, 555), (1385, 588), (1365, 550), (1385, 480)], 0.62, 0.045),
          rl([(1448, 470), (1420, 520), (1385, 580)], 0.022, 0.85), rl([(1385, 580), (1355, 640), (1348, 742)], 0.045, 0.5)]
SPRIG = [line([(400, 902), a, b], 0.03, 0.4) for a, b in (
    ((388, 850), (346, 808)), ((384, 865), (350, 838)), ((394, 840), (366, 790)), ((410, 850), (436, 800)),
    ((414, 862), (440, 822)), ((412, 872), (442, 850)))]
SPRIG += [poly([(x + dx, y + dy), (x + 5, y + 1), (x - dx, y - dy), (x - 5, y - 1)], 0.6, 0.03)      # buds
          for x, y, dx, dy in ((350, 808, 10, 12), (354, 838, 13, 8), (368, 792, 7, 14), (434, 802, -9, 14),
                               (437, 824, -11, 11), (440, 851, -13, 6))]


def cartouche(x, vine):
    """Arched frame with an ankh staff; vine: leaves up the staff (back face) instead of strokes."""
    def at(pts):
        return [[round(x + (a - 165) / 640, 3), round((272 - b / 4) / 160 - ZC + 0.03, 3)] for a, b in pts]

    def ln(pts, w, h=0.92):
        return {"shape": "line", "points": at(pts), "width": w, "h": h}
    top = at([(165, 185)])[0]
    out = [{"shape": "rect", "at": [x, round(top[1] - 0.435, 3)], "size": [0.39, 0.87], "h": 0.42},
           {"shape": "disc", "at": top, "r": 0.195, "h": 0.42},
           ln([(62, 735), (62, 460), (62, 190), (85, 125), (165, 85), (245, 125), (268, 190), (268, 460), (268, 735)], 0.045),
           ln([(62, 730), (165, 730), (268, 730)], 0.045),
           ln([(165, 235), (138, 180), (150, 135), (165, 124), (180, 135), (192, 180), (165, 235)], 0.032),
           ln([(98, 238), (165, 238), (232, 238)], 0.036), ln([(165, 238), (165, 450), (165, 690)], 0.036),
           ln([(112, 690), (165, 684), (218, 690)], 0.036)]
    for y in (300, 390, 480, 570):
        for sd in (-1, 1):
            if vine:
                out.append({"shape": "poly", "h": 0.92, "round": 0.03, "base": 0, "points": at(
                    [(165 + sd * a, y + b) for a, b in ((6, 45), (18, 8), (52, -22), (62, -10), (46, 28))])})
            else:
                out.append(ln([(165, y + 45), (165 + sd * 38, y + 22), (165 + sd * 62, y - 12)], 0.028))
    return out


def face(width, name):
    k = width / (2 * HX)
    shapes = [{"shape": "rect", "at": [0, 0], "size": [width + 1, H + 1], "h": 1.0},
              {"shape": "rect", "at": [0, 0.03], "size": [3.86 * k, 1.13], "h": 0.0}]
    for sd in (-1, 1):
        shapes += cartouche(sd * 2.16 * k, name == "back")
    figures = lotus(1310, 742) + lotus(567, 560, 165) + HOUND + (TAIL_LEAF if name in ("right", "left") else TAIL)
    figures += LEAVES if name == "right" else SPRIG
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
            "size": [width, H], "at": at, "yaw": yaw, "depth": DEPTH, "offset": 0.0, "skirt": -1.5 * DEPTH, "cell": 0.0125,
            "max_tris": 95000, "soft": 0.5, "shapes": face(width, name)}
    path = ROOT / ("projetos/divine_triad/modelos/isis_statue_frieze_%s.relief.json" % name)
    path.write_text(json.dumps(spec), encoding="utf-8")
    return subprocess.run([sys.executable, str(ROOT / "tools/relief_panel.py"), str(path)], check=True,
                          capture_output=True, text=True).stdout


FACES = [("front", 2 * HX, [0, -(HY - DEPTH), ZC], 0), ("back", 2 * HX, [0, HY - DEPTH, ZC], 180),
         ("right", 2 * HY, [HX - DEPTH, 0, ZC], 90), ("left", 2 * HY, [-(HX - DEPTH), 0, ZC], -90)]
with ThreadPoolExecutor(4) as ex:
    for line_ in ex.map(lambda a: build(*a), FACES):
        print(line_, end="")
