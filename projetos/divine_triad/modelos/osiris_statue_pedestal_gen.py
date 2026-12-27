"""Osiris statue pedestal: battered naos of cruciform plan (a bay in front and behind, a wing on each side), cavetto cornice,
torus, twin slabs, stepped base with a papyrus frieze.

Run: python projetos/divine_triad/modelos/osiris_statue_pedestal_gen.py
Writes modelos/osiris_statue_pedestal.sculta        plain blocks: plinth, base cap, torus, slabs, core
       modelos/osiris_statue_<panel>.trace.json     carved walls -> tools/relief_trace.py -> build/assets/divine_triad/ (sheets)
       modelos/osiris_statue_pedestal.chips.json    broken edges -> tools/blender_chip_edges.py -> gerado/osiris_statue_pedestal_worn.glb
Sculta axes: Z up, front = -y, metres. Walls and cornice are the mean of the four 4K views (360/osiris/), which disagree by
up to 0.3 m; the *_VIEW tables say where each view shows the same edge. Outlines were read in pixels on crops at 228.2 px/m
(front, back: x0 = -2.7, z0 = 7.95; sides: x0 = -2.5; frieze: x0 = -3.8 or -3, z0 = 2).
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PPM = 228.2
VIEWS = {"front": ("Osiris_Frente", 3722, 0), "back": ("Osiris_Costas", 3722, 180),
         "left": ("Osiris_Perfil_Direito", 3720, -90), "right": ("Osiris_Perfil_Esquerdo", 3722, 90)}

# ---------------------------------------------------------------- walls: z -> half size
WING_X = [(1.53, 3.28), (1.85, 3.26), (1.86, 3.17), (2.2, 3.13), (3, 3.03), (4, 2.89), (5, 2.77), (6, 2.645), (6.6, 2.575), (6.95, 2.55),
          (7.1, 2.56), (7.25, 2.60), (7.4, 2.68), (7.5, 2.76), (7.62, 2.84)]
WING_Y = [(1.53, 1.86), (1.85, 1.85), (1.86, 1.78), (4, 1.70), (6.6, 1.62), (6.95, 1.61), (7.1, 1.62), (7.25, 1.66), (7.4, 1.74), (7.5, 1.80),
          (7.62, 1.86)]
BAY_X = [(1.53, 2.32), (1.85, 2.31), (1.86, 2.25), (3, 2.17), (4, 2.10), (5, 2.06), (6, 2.01), (6.6, 1.98), (6.95, 1.97), (7.1, 1.98), (7.25, 2.0),
         (7.4, 2.06), (7.5, 2.12), (7.62, 2.18)]
BAY_Y = [(1.53, 2.53), (1.85, 2.52), (1.86, 2.43), (2.2, 2.37), (3, 2.25), (4, 2.12), (5, 2.0), (6, 1.875), (6.6, 1.82), (6.95, 1.82), (7.1, 1.83),
         (7.25, 1.87), (7.4, 1.95), (7.5, 2.02), (7.62, 2.09)]
LEVELS = sorted({z for t in (WING_X, WING_Y, BAY_X, BAY_Y) for z, _ in t} | {6.3, 6.68, 6.86, 7.55})

# per view: levels (picture z -> model z), inner edge (bay on front and back, wing on the sides) and outer edge (silhouette)
LEVEL_VIEW = {"front": [(1.50, 1.53), (1.83, 1.85), (1.84, 1.86), (6.65, 6.68), (6.82, 6.86), (7.57, 7.62)],
              "back": [(1.57, 1.53), (1.855, 1.85), (1.865, 1.86), (6.75, 6.68), (6.93, 6.86), (7.69, 7.62)],
              "left": [(1.58, 1.53), (1.89, 1.85), (1.90, 1.86), (6.76, 6.68), (6.93, 6.86), (7.73, 7.62)],
              "right": [(1.47, 1.53), (1.79, 1.85), (1.80, 1.86), (6.53, 6.68), (6.71, 6.86), (7.43, 7.62)]}
INNER_VIEW = {"front": [(1.5, 2.16), (1.83, 2.16), (1.84, 2.09), (3, 2.05), (6.6, 1.98), (7.0, 1.98), (7.3, 2.02), (7.57, 2.14)],
              "back": [(1.56, 2.45), (1.855, 2.45), (1.865, 2.37), (4.9, 2.07), (6.65, 1.95), (7.1, 1.93), (7.4, 1.98), (7.69, 2.13)],
              "left": [(1.58, 1.76), (6.7, 1.75), (7.0, 1.72), (7.3, 1.75), (7.73, 1.95)],
              "right": [(1.47, 1.80), (1.8, 1.79), (6.5, 1.55), (6.9, 1.55), (7.2, 1.60), (7.43, 1.75)]}
OUTER_VIEW = {"front": [(1.5, 3.22), (1.83, 3.20), (1.84, 3.10), (2.2, 3.075), (3, 2.985), (4, 2.885), (5, 2.8), (6, 2.705), (6.6, 2.64), (6.9, 2.64),
                        (7.1, 2.65), (7.2, 2.68), (7.3, 2.72), (7.4, 2.8), (7.5, 2.88), (7.57, 2.93)],
              "back": [(1.56, 3.35), (1.855, 3.33), (1.865, 3.24), (2.2, 3.185), (3, 3.07), (4, 2.9), (5, 2.74), (6, 2.58), (6.7, 2.48), (7, 2.46),
                       (7.2, 2.465), (7.3, 2.485), (7.4, 2.515), (7.5, 2.565), (7.6, 2.65), (7.69, 2.74)],
              "left": [(1.58, 2.72), (1.89, 2.66), (1.90, 2.58), (2.2, 2.515), (3, 2.405), (4, 2.27), (5, 2.14), (6, 2.005), (6.7, 1.935), (7.0, 1.925),
                       (7.2, 1.935), (7.3, 1.955), (7.4, 1.985), (7.5, 2.03), (7.6, 2.10), (7.73, 2.19)],
              "right": [(1.47, 2.38), (1.79, 2.36), (1.80, 2.25), (2.2, 2.195), (3, 2.095), (4, 1.97), (5, 1.855), (6, 1.745), (6.4, 1.715), (6.9, 1.725),
                        (7.0, 1.735), (7.1, 1.77), (7.2, 1.81), (7.3, 1.875), (7.43, 1.98)]}


def at(table, z):
    return float(np.interp(z, *np.array(table).T))


def rows(view, side):
    """Rows of one wall. side 0 = the near wall between the inner edges, -1 / +1 = the wall set back beside it, left / right."""
    near, far = ((BAY_X, BAY_Y), WING_X) if view in ("front", "back") else ((WING_Y, WING_X), BAY_Y)
    back = WING_Y if view in ("front", "back") else BAY_X
    out = []
    for z in LEVELS:
        zv = float(np.interp(z, *np.array([(b, a) for a, b in LEVEL_VIEW[view]]).T))
        i, o, x, f = at(INNER_VIEW[view], zv), at(OUTER_VIEW[view], zv), at(near[0], z), at(far, z)
        u, m, d = {0: ((-i, i), (-x, x), at(near[1], z)), 1: ((i + .01, o - .02), (x, f), at(back, z)),
                   -1: ((-o + .02, -i - .01), (-f, -x), at(back, z))}[side]
        out.append([round(v, 4) for v in (zv, *u, z, *m, d)])
    return out


# ---------------------------------------------------------------- drawing helpers, pixels of a crop -> view metres
class Crop:
    def __init__(self, x0, z0):
        self.x0, self.z0 = x0, z0

    def m(self, pts):
        return [[round(x / PPM + self.x0, 4), round(self.z0 - y / PPM, 4)] for x, y in pts]

    def plane(self, h, *pts):
        return {"points": self.m(pts), "h": h}

    def body(self, h, rnd, *pts, snap=0.035, smooth=True, dx=0, flip=None, cut=False):
        pts = [((flip - x if flip else x) + dx, y) for x, y in pts]
        s = {"points": self.m(pts), "h": h, "round": rnd, "snap": snap, "smooth": smooth}
        return {**s, "cut": True} if cut else s

    def line(self, h, width, *pts, dx=0, smooth=True):
        return {"line": self.m([(x + dx, y) for x, y in pts]), "width": width, "h": h, "smooth": smooth}


F, S = Crop(-2.7, 7.95), Crop(-2.5, 7.95)          # front / back crop, side crop
NICHE, PANEL = -0.16, -0.05


def front():
    planes = [{**F.plane(NICHE, (374, 333), (862, 333), (866, 1467), (370, 1467)), "flush": 1.97},             # runs down through the socle
              F.plane(PANEL, (203, 325), (310, 325), (322, 1392), (184, 1392)), F.plane(PANEL, (915, 325), (1026, 325), (1058, 1392), (908, 1392)),
              F.plane(-0.03, (330, 300), (371, 300), (368, 1392), (326, 1392)), F.plane(-0.03, (866, 300), (902, 300), (906, 1392), (868, 1392)),
              F.plane(-0.12, (545, 98), (684, 98), (684, 256), (545, 256)), F.plane(-0.22, (571, 168), (664, 168), (664, 256), (571, 256))]
    masses = [F.line(0.05, 0.05, (492, 760), (494, 1465), smooth=False), F.line(0.05, 0.05, (745, 760), (748, 1465), smooth=False),
              # winged eye, upper
              F.body(0.06, 0.06, (498, 400), (555, 365), (615, 348), (680, 365), (738, 390), (690, 418), (615, 436), (555, 425)),
              F.body(0.05, 0.05, (392, 366), (440, 374), (495, 378), (512, 408), (545, 438), (607, 438), (570, 470), (530, 480), (480, 462), (430, 425)),
              F.body(0.05, 0.05, (842, 370), (790, 376), (738, 380), (728, 408), (690, 440), (652, 432), (662, 468), (700, 478), (755, 462), (808, 425)),
              F.line(0.045, 0.05, (618, 436), (618, 490)),
              # winged eye, lower, with its tail and the disc
              F.body(0.06, 0.06, (488, 614), (545, 588), (600, 574), (660, 584), (748, 610), (700, 640), (640, 656), (565, 645)),
              F.body(0.05, 0.04, (545, 590), (580, 562), (620, 552), (670, 562), (715, 588), (750, 600), (700, 606), (620, 580), (560, 592)),
              F.body(0.05, 0.05, (420, 522), (480, 524), (548, 526), (590, 548), (545, 582), (490, 594), (445, 565)),
              F.body(0.05, 0.05, (828, 522), (750, 524), (682, 530), (712, 572), (750, 596), (785, 565)),
              F.body(0.04, 0.06, (562, 542), (590, 520), (617, 515), (645, 520), (668, 545), (617, 554)),
              F.line(0.05, 0.06, (640, 658), (595, 695), (545, 715), (508, 706), (503, 684), (518, 680)), F.line(0.045, 0.045, (655, 658), (668, 700), (668, 742)),
              F.line(0.045, 0.045, (704, 650), (700, 680), (712, 708)),
              # lotus stems and flowers
              F.body(0.05, 0.05, (413, 662), (445, 645), (482, 690), (470, 725), (452, 738), (425, 705)), F.line(0.045, 0.05, (460, 735), (463, 845)),
              F.body(0.05, 0.05, (830, 662), (795, 640), (752, 690), (762, 725), (778, 738), (812, 705)), F.line(0.045, 0.05, (775, 735), (775, 845)),
              # winged ring
              F.body(0.05, 0.05, (502, 762), (530, 768), (562, 850), (612, 948), (560, 930), (530, 890), (508, 850)),
              F.body(0.05, 0.05, (735, 765), (710, 775), (675, 850), (624, 948), (680, 925), (710, 890), (735, 850)),
              F.body(0.08, 0.05, (618, 768), (580, 795), (566, 850), (590, 905), (618, 952), (648, 905), (668, 850), (656, 795)),
              F.body(0, 0, (618, 790), (595, 812), (588, 855), (618, 925), (646, 855), (640, 812), cut=True),
              F.body(0.03, 0.05, (618, 790), (595, 812), (588, 855), (618, 925), (646, 855), (640, 812)), F.line(0.06, 0.06, (598, 752), (618, 742), (640, 752)),
              # ankh
              F.body(0.10, 0.04, (618, 953), (580, 978), (567, 1030), (585, 1080), (602, 1112), (636, 1112), (652, 1080), (671, 1030), (658, 978)),
              F.body(0, 0, (618, 978), (595, 998), (588, 1035), (618, 1102), (649, 1035), (642, 998), cut=True),
              F.body(0.10, 0.035, (523, 1103), (600, 1114), (637, 1114), (713, 1103), (713, 1154), (632, 1140), (652, 1328), (587, 1328), (604, 1140), (523, 1152), smooth=False),
              # papyrus stand
              F.line(0.05, 0.04, (545, 1330), (545, 1465), smooth=False), F.line(0.05, 0.04, (692, 1330), (692, 1465), smooth=False),
              F.line(0.05, 0.05, (545, 1330), (692, 1330), smooth=False)]
    return planes, masses


def back():
    planes = [F.plane(NICHE, (430, 332), (500, 300), (740, 300), (804, 332), (818, 1388), (416, 1388)),
              F.plane(PANEL, (207, 302), (307, 302), (258, 1388), (112, 1388)), F.plane(PANEL, (321, 302), (416, 302), (400, 1388), (274, 1388)),
              F.plane(PANEL, (820, 302), (913, 302), (960, 1388), (834, 1388)), F.plane(PANEL, (932, 302), (1026, 302), (1100, 1388), (977, 1388)),
              F.plane(-0.12, (552, 66), (682, 66), (682, 230), (552, 230)), F.plane(-0.22, (571, 145), (664, 145), (664, 230), (571, 230))]
    masses = [F.body(0.08, 0.10, (455, 458), (478, 400), (535, 345), (617, 312), (700, 345), (755, 400), (778, 458), (725, 478), (690, 500), (672, 520),
                     (560, 520), (540, 495), (510, 478)),
              F.body(0.07, 0.10, (567, 555), (670, 555), (690, 1275), (547, 1275), smooth=False)]
    masses += [F.body(0.13, 0.03, (x0, y0), (x1, y0), (x1, y1), (x0, y1), smooth=False) for x0, y0, x1, y1 in
               ((493, 520, 743, 566), (487, 615, 750, 662), (484, 718, 752, 771))]
    masses += [F.body(0.12, 0.04, (541, 1275), (695, 1275), (710, 1310), (525, 1310), smooth=False),
               F.body(0.13, 0.04, (513, 1312), (722, 1312), (742, 1390), (495, 1390), smooth=False)]
    for dx in (0, 252):
        masses += [F.body(0.08, 0.03, (491, 838), (465, 852), (457, 880), (470, 912), (483, 936), (500, 936), (513, 912), (526, 880), (518, 852), dx=dx),
                   F.body(0, 0, (491, 856), (476, 872), (478, 896), (491, 922), (505, 896), (507, 872), dx=dx, cut=True),
                   F.body(0.08, 0.03, (440, 933), (482, 940), (500, 940), (545, 933), (545, 967), (500, 957), (508, 1044), (476, 1044), (482, 957), (440, 967),
                          dx=dx, smooth=False)]
    for dx in (0, 267):
        masses += [F.body(0.07, 0.05, (441, 1084), (484, 1070), (527, 1084), (503, 1115), (497, 1148), (471, 1148), (465, 1115), dx=dx),
                   F.line(0.05, 0.05, (484, 1145), (484, 1388), dx=dx), F.line(0.05, 0.07, (446, 1172), (458, 1260), (474, 1388), dx=dx),
                   F.line(0.05, 0.07, (522, 1172), (508, 1260), (494, 1388), dx=dx)]
    return planes, masses


def left():
    planes = [S.plane(NICHE, (374, 311), (768, 311), (768, 1342), (372, 1342)), S.plane(PANEL, (181, 303), (324, 303), (324, 1376), (178, 1376)),
              S.plane(PANEL, (812, 303), (957, 303), (958, 1376), (813, 1376))]
    masses = [S.body(0.045, 0.06, (400, 432), (425, 390), (465, 350), (515, 338), (570, 325), (625, 340), (685, 365), (733, 435), (690, 442), (640, 480),
                     (600, 532), (545, 532), (505, 490), (445, 478), (455, 445)),
              S.body(0.11, 0.12, (518, 543), (540, 531), (580, 531), (603, 548), (612, 590), (616, 604), (606, 634), (583, 640), (580, 662), (610, 672), (622, 700),
                     (625, 740), (614, 768), (600, 790), (640, 805), (672, 822), (712, 822), (712, 856), (660, 852), (610, 828), (594, 810), (594, 860), (606, 920),
                     (613, 1000), (618, 1080), (612, 1180), (628, 1258), (665, 1272), (700, 1292), (690, 1299), (610, 1299), (603, 1270), (597, 1180), (580, 1090),
                     (570, 1000), (548, 1060), (530, 1130), (520, 1230), (522, 1262), (560, 1278), (586, 1297), (488, 1299), (484, 1260), (490, 1180), (486, 1080),
                     (497, 985), (487, 940), (486, 900), (474, 840), (469, 760), (470, 700), (474, 660), (490, 610), (505, 570)),
              S.line(0.06, 0.038, (694, 600), (695, 900), (696, 1232)), S.line(0.06, 0.05, (675, 592), (675, 573), (690, 563), (706, 575), (710, 600)),
              S.body(0.09, 0.03, (387, 1300), (751, 1300), (751, 1332), (387, 1332), smooth=False)]
    return planes, masses


def right():
    planes = [S.plane(NICHE, (401, 368), (745, 368), (747, 1368), (396, 1368)), S.plane(PANEL, (232, 355), (344, 355), (334, 1398), (182, 1398)),
              S.plane(PANEL, (801, 355), (914, 355), (976, 1398), (809, 1398))]
    masses = [S.body(0.045, 0.06, (437, 522), (440, 470), (470, 425), (520, 398), (575, 388), (630, 398), (680, 425), (708, 470), (710, 522), (670, 530), (625, 555),
                     (606, 575), (545, 575), (528, 550), (480, 528)),
              S.body(0.11, 0.12, (537, 582), (560, 572), (610, 575), (635, 605), (648, 660), (654, 705), (640, 712), (662, 735), (668, 790), (663, 860), (657, 960),
                     (664, 1000), (657, 1048), (632, 1046), (626, 1000), (632, 960), (630, 900), (632, 930), (637, 1120), (630, 1200), (634, 1290), (637, 1329),
                     (532, 1329), (560, 1310), (600, 1290), (590, 1230), (575, 1130), (556, 1130), (555, 1200), (528, 1270), (526, 1329), (422, 1329), (440, 1314),
                     (495, 1294), (500, 1230), (512, 1125), (515, 1100), (528, 960), (530, 900), (528, 860), (515, 960), (500, 1000), (490, 1050), (468, 1046),
                     (465, 1010), (485, 960), (485, 900), (491, 800), (492, 740), (512, 715), (555, 705), (550, 680), (527, 672), (526, 655), (518, 650), (526, 622)),
              S.body(0.09, 0.03, (411, 1332), (728, 1332), (728, 1365), (411, 1365), smooth=False)]
    return planes, masses


def wing_panels(view, side):
    """Sunk glyph panel of the wall set back on each side of the bay (front and back views)."""
    if view == "front":
        p = [(2.07, 6.49), (2.50, 6.49), (2.92, 1.98), (2.27, 1.98)]
    else:
        p = [(2.02, 6.60), (2.36, 6.60), (3.03, 2.00), (2.43, 2.00)]
    return [{"points": [[side * u, z] for u, z in p], "h": PANEL}]


FRIEZE = {  # crop x0, recess corners TL TR BR BL, fan centres, flower centres, top of the fans, top of the flowers, view rows (z, half u)
    "front": (-3.8, ((120, 175), (1610, 175), (1625, 365), (105, 365)), (231, 757, 1120, 1497), (380, 540, 610, 890, 972, 1267, 1353), 180, 184, ((.33, 3.56), (1.235, 3.45))),
    "back": (-3.8, ((82, 160), (1650, 160), (1678, 360), (54, 360)), (190, 700, 1070, 1545), (342, 483, 564, 845, 920, 1210, 1290, 1403), 166, 170, ((.365, 3.76), (1.30, 3.62))),
    "left": (-3.0, ((69, 155), (1296, 155), (1320, 361), (44, 361)), (176, 685, 1185), (351, 487, 872, 1002), 160, 165, ((.35, 2.98), (1.325, 2.885))),
    "right": (-3.0, ((168, 176), (1205, 176), (1228, 371), (148, 371)), (280, 687, 1095), (436, 524, 852, 945), 182, 187, ((.32, 2.61), (1.23, 2.54)))}
BASE = {"front": (3.63, 3.53, 2.79, 2.72), "left": (2.79, 2.72, 3.63, 3.53)}         # half width bottom, top, distance bottom, top


def frieze(view):
    x0, recess, fans, flowers, top, ftop, ((z0, u0), (z1, u1)) = FRIEZE[view]
    c = Crop(x0, 2.0)
    masses = []
    for x in fans:
        masses.append(c.body(0.06, 0.09, *[(x + dx, top + dy) for dx, dy in (
            (-98, 95), (-88, 48), (-55, 14), (0, -2), (55, 14), (88, 48), (98, 95), (40, 118), (24, 135), (24, 184), (-24, 184), (-24, 135), (-40, 118))]))
    for x in flowers:
        masses.append(c.body(0.06, 0.06, *[(x + dx, ftop + dy) for dx, dy in (
            (-50, 12), (0, -2), (50, 12), (28, 50), (24, 72), (-24, 72), (-28, 50))]))
        masses.append(c.line(0.045, 0.07, (x, ftop + 70), (x, recess[2][1])))
    w0, w1, d0, d1 = BASE["front" if view in ("front", "back") else "left"]
    return {"rows": [[z0, -u0, u0, 0.345, -w0, w0, d0], [z1, -u1, u1, 1.30, -w1, w1, d1]], "planes": [c.plane(-0.09, *recess)], "masses": masses}


def panels():
    out = {}
    for view, draw in (("front", front), ("back", back), ("left", left), ("right", right)):
        planes, masses = draw()
        fb = view in ("front", "back")
        out[("bay_" if fb else "wing_") + view] = {"rows": rows(view, 0), "planes": planes, "masses": masses}
        for side, tag in ((-1, "a"), (1, "b")):
            out[("wing_" if fb else "bay_") + view + "_" + tag] = {"rows": rows(view, side), "planes": wing_panels(view, side) if fb else [], "masses": []}
        out["frieze_" + view] = frieze(view)
    for name, p in out.items():
        view = next(v for v in VIEWS if v in name)
        img, y0, yaw = VIEWS[view]
        top = LEVEL_VIEW[view][4][0]
        cornice = {"points": [[-4, top], [4, top], [4, 8], [-4, 8]], "k": 1.3}
        p.update(out="build/assets/divine_triad/osiris_statue_%s_relief" % name, material="sandstone", image="projetos/divine_triad/360/osiris/%s.png" % img,
                 px_per_m=PPM, origin=[1080, y0], yaw=yaw, cell=0.0105,
                 shading={"light": [-0.7, 0.7], "depth": 0.055, "reach": 0.13, "quiet": 0.015, "gain": [] if "frieze" in name else [cornice]})
    return out


# ---------------------------------------------------------------- plain blocks
MAT = 'mat("sandstone", color=(0.80,0.59,0.32), roughness=0.86)'


def chamfered(z0, z1, z2, x, y, xt):
    """Box with a chamfered top: straight z0..z1, then in to half width xt at z2."""
    prof = "[(%.3f,%.3f),(%.3f,%.3f),(%.3f,%.3f),(%.3f,%.3f)]" % (-y, -x, y, -x, y, x, -y, x)
    return "add(box(%.3f,%.3f,%.3f, at=(0,0,%.4f)), sweep(%s, [(0,0,%.3f),(0,0,%.3f)], scale_end=%.4f))" % (
        2 * x, 2 * y, z1 - z0, (z0 + z1) / 2, prof, z1, z2, xt / x)


def torus():
    """Round moulding under the cornice, one bar per wall with rounded ends."""
    z, r, bars = 6.77, 0.09, []
    wx, wy, bx, by = 2.565, 1.62, 1.975, 1.82
    for s in (-1, 1):
        bars += [((-bx - .03, s * by), (bx + .03, s * by)), ((s * wx, -wy - .03), (s * wx, wy + .03))]
        for q in (-1, 1):
            bars += [((q * (bx - .1), s * wy), (q * (wx + .03), s * wy)), ((q * bx, s * (wy - .1)), (q * bx, s * (by + .03)))]
    out = []
    for (x0, y0), (x1, y1) in bars:
        ln, ax = abs(x1 - x0) + abs(y1 - y0), "x" if y0 == y1 else "y"
        out.append("cyl(%.3f, %.3f, segs=20, axis=%s, at=(%.3f,%.3f,%.3f))" % (r, ln, ax, (x0 + x1) / 2, (y0 + y1) / 2, z))
        out += ["sphere(%.3f, segs=16, at=(%.3f,%.3f,%.3f))" % (r, x, y, z) for x, y in ((x0, y0), (x1, y1))]
    return out[0] + "".join("\n  | add(%s)" % o for o in out[1:])           # add() takes one solid at a time


def sculta():
    parts = {"osiris_plinth": chamfered(0, 0.30, 0.345, 3.80, 2.93, 3.755), "osiris_cap": chamfered(1.28, 1.46, 1.535, 3.56, 2.74, 3.44),
             "osiris_wing_slab": chamfered(7.60, 7.89, 7.92, 2.87, 1.90, 2.85), "osiris_bay_slab": chamfered(7.605, 7.905, 7.935, 2.21, 2.12, 2.19),
             "osiris_torus": torus(), "osiris_core": "box(4.0,2.4,7.2, at=(0,0,3.9))"}
    text = ["# GENERATED by osiris_statue_pedestal_gen.py; edit the generator. Sculta Z-up, metres, front = -y."]
    text += ["%s = %s\n  | %s" % (k, v, MAT) for k, v in parts.items()]
    (HERE / "osiris_statue_pedestal.sculta").write_text("\n\n".join(text) + "\n", encoding="utf-8")


def chips(names):
    def box(half, z, edges, step, depth, width, **kw):
        return {"half": half, "z": z, "edges": edges, "step": step, "depth": depth, "width": width, **kw}
    solid = {"solid": True, "rough": 0.016, "cracks": 0.035, "pits": 0.045, "max_tris": 60000}
    placed = []
    for x, y, z, n, d, w, g in (
            (-2.87, -1.90, 7.8, (-1, -1, .4), .16, .45, "wslab"), (2.87, -1.90, 7.85, (1, -1, .5), .20, .5, "wslab"), (2.87, 1.90, 7.8, (1, 1, .3), .18, .45, "wslab"),
            (-2.87, 1.90, 7.8, (-1, 1, .3), .16, .4, "wslab"), (0.02, -2.12, 7.92, (0, -1, .8), .07, .22, "bslab"), (-1.5, -2.12, 7.92, (.1, -1, .7), .07, .3, "bslab"),
            (1.6, 2.12, 7.92, (.1, 1, .7), .08, .3, "bslab"), (3.5, -2.68, 1.48, (1, -1, .8), .20, .5, "cap"), (-3.5, -2.68, 1.48, (-1, -1, .8), .16, .45, "cap"),
            (3.5, 2.68, 1.48, (1, 1, .8), .18, .5, "cap"), (-3.5, 2.68, 1.48, (-1, 1, .8), .14, .4, "cap"), (2.75, -2.74, 1.44, (0, -1, .8), .10, .35, "cap"),
            (1.1, -2.74, 1.46, (0, -1, .9), .07, .25, "cap"), (-1.7, 2.74, 1.46, (0, 1, .9), .08, .3, "cap"), (3.56, 0.6, 1.46, (1, 0, .9), .08, .3, "cap"),
            (-3.56, 0.5, 1.46, (-1, 0, .9), .08, .3, "cap"), (-2.9, -2.93, .31, (0, -1, .8), .10, .35, "plinth"), (0.4, -2.93, .30, (0, -1, .7), .07, .3, "plinth"),
            (2.6, -2.93, .31, (0, -1, .8), .09, .35, "plinth"), (3.80, 0.0, .3, (1, 0, .8), .10, .35, "plinth"), (-3.80, -0.2, .3, (-1, 0, .8), .10, .35, "plinth"),
            (-1.7, 2.93, .3, (0, 1, .8), .10, .35, "plinth"), (2.05, -2.05, 4.9, (1, -1, 0), .10, .3, "bay"), (-2.12, -2.25, 3.3, (-1, -1, .1), .09, .28, "bay"),
            (2.2, 2.36, 2.7, (1, 1, 0), .10, .3, "bay"), (-2.03, 1.95, 5.4, (-1, 1, 0), .09, .28, "bay"), (2.9, -1.70, 4.2, (1, -1, 0), .12, .36, "wing"),
            (-2.8, -1.68, 4.9, (-1, -1, 0), .10, .3, "wing"), (-3.0, 1.72, 3.0, (-1, 1, 0), .10, .32, "wing"), (2.75, 1.67, 5.2, (1, 1, 0), .12, .36, "wing")):
        placed.append({"at": [x, y, z], "n": n, "depth": d, "width": w, "groups": [g]})
    spec = {
        "inputs": ["projetos/divine_triad/modelos/osiris_statue_pedestal.glb"] + ["build/assets/divine_triad/osiris_statue_%s_relief.glb" % n for n in names],
        "out": "projetos/divine_triad/gerado/osiris_statue_pedestal_worn.glb", "material": "sandstone", "seed": 11, "cell": 0.018,
        "parts": {
            "osiris_plinth": {"group": "plinth", **solid, "max_tris": 110000}, "osiris_cap": {"group": "cap", **solid}, "osiris_wing_slab": {"group": "wslab", **solid},
            "osiris_bay_slab": {"group": "bslab", **solid}, "osiris_torus": {"group": "torus", **solid, "rough": 0.008, "max_tris": 40000},
            "osiris_statue_bay_front": {"group": "bay", "max_tris": 230000}, "osiris_statue_bay_back": {"group": "bay", "max_tris": 230000},
            "osiris_statue_bay": {"group": "bay", "max_tris": 40000},
            "osiris_statue_wing_front": {"group": "wing", "max_tris": 45000}, "osiris_statue_wing_back": {"group": "wing", "max_tris": 45000},
            "osiris_statue_wing": {"group": "wing", "max_tris": 180000}, "osiris_statue_frieze": {"group": "frieze", "max_tris": 75000}},
        "groups": {
            "plinth": box([3.80, 2.93], [0, .32], ["corner", "top"], [.18, .6], [.015, .06], [.1, .3]),
            "cap": box([3.54, 2.72], [1.29, 1.48], ["corner", "top"], [.18, .6], [.015, .06], [.1, .28]),
            "wslab": box([2.87, 1.90], [7.60, 7.90], ["corner", "top", "bottom"], [.16, .5], [.012, .05], [.08, .24]),
            "bslab": box([2.21, 2.12], [7.605, 7.92], ["corner", "top", "bottom"], [.16, .5], [.012, .05], [.08, .24]),
            "torus": box([2.56, 1.82], [6.7, 6.84], ["top"], [.6, 1.6], [.005, .02], [.06, .14]),
            "bay": box([2.25, 2.43], [1.88, 6.62], ["corner"], [.10, .32], [.015, .06], [.08, .20], half_top=[1.98, 1.82]),
            "wing": box([3.17, 1.78], [1.88, 6.62], ["corner"], [.10, .32], [.015, .06], [.08, .20], half_top=[2.575, 1.62]),
            "frieze": box([3.63, 2.79], [.36, 1.28], ["corner"], [.10, .30], [.015, .05], [.08, .18], half_top=[3.53, 2.72])},
        "chips": placed}
    (HERE / "osiris_statue_pedestal.chips.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")


def trace(item):
    name, spec = item
    path = HERE / ("osiris_statue_%s.trace.json" % name)
    path.write_text(json.dumps(spec, indent=1), encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools/relief_trace.py"), str(path), *sys.argv[1:]], capture_output=True, text=True)
    return name, r.returncode, (r.stdout + r.stderr).strip()


if __name__ == "__main__":
    todo = panels()
    sculta()
    chips(list(todo))
    bad = 0
    with ThreadPoolExecutor(4) as pool:
        for name, code, text in pool.map(trace, todo.items()):
            print(text)
            bad += code != 0
    sys.exit(1 if bad else 0)
