"""Tendons and veins for the colossi (tools/blender_figure.py "reliefs"), written once in anatomical terms.

Run: python figure_reliefs.py  -> rewrites "reliefs" in horus_body.body.json and isis_body.body.json.
Angles: forearm/hand use the palm frame (0 palm, 180 back of hand, +90 thumb side); upper arm and neck use the bone
frame (0 front; +90 medial on the arm, figure's left on the neck). Paths are for the left side, mirrored on _r.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


KN = 3.1  # knuckles sit at t = 3.1 of the game_engine hand bone (it covers only the wrist third of the hand)


def hand(s, k_t, k_v):
    out = []
    # extensor tendons fanning from the wrist to the index..little knuckles
    for a0, a1 in ((160, 140), (172, 166), (186, 194), (200, 220)):
        out.append({"bone": "hand_" + s, "frame": "palm", "rmax": 1.4, "h": 0.045 * k_t, "w": 0.05,
                    "path": [[0.5, a0], [0.5 * KN, (a0 + a1) / 2], [0.92 * KN, a1]]})
    # dorsal venous arch with its thumb-side (cephalic) and little-finger-side (basilic) roots
    out.append({"bone": "hand_" + s, "frame": "palm", "h": 0.05 * k_v, "w": 0.07, "rmax": 1.4, "vary": 0.5,
                "path": [[0.0, 108], [0.3 * KN, 118], [0.55 * KN, 138], [0.66 * KN, 165], [0.62 * KN, 192],
                         [0.52 * KN, 215], [0.3 * KN, 238], [0.0, 250]]})
    return out


def forearm(s, k_t, k_v):
    b = "lowerarm_" + s
    v = {"bone": b, "frame": "palm", "vary": 0.6}
    return [
        dict(v, h=0.06 * k_v, w=0.09, path=[[0.98, 118], [0.85, 104], [0.7, 96], [0.55, 78], [0.4, 66],
                                            [0.25, 48], [0.08, 34]]),                       # cephalic
        dict(v, h=0.045 * k_v, w=0.08, path=[[0.9, 10], [0.75, -6], [0.6, 4], [0.45, -8], [0.3, 2],
                                             [0.15, -4]]),                                  # median
        dict(v, h=0.05 * k_v, w=0.09, path=[[0.98, 238], [0.8, 252], [0.62, 268], [0.45, 286], [0.28, 300],
                                            [0.12, 318]]),                                  # basilic
    ]


def upperarm(s, k_v):
    b = "upperarm_" + s
    return [
        {"bone": b, "h": 0.07 * k_v, "w": 0.09, "vary": 0.5,
         "path": [[0.3, -48], [0.5, -42], [0.7, -36], [0.92, -28]]},                       # cephalic groove
        {"bone": b, "h": 0.05 * k_v, "w": 0.08, "vary": 0.6,
         "path": [[0.45, 22], [0.6, 14], [0.75, 18], [0.95, 10]]},                          # over the biceps
    ]


def neck(k_l, k_r, w=0.17):
    # sternocleidomastoid: mastoid (behind the ear) -> sternum; k_l/k_r per side (the one stretched by the turn)
    return [{"bone": "neck_01", "h": 0.11 * k, "w": w, "rmax": 2.5,
             "path": [[1.05, sg * 100], [0.7, sg * 70], [0.3, sg * 35], [-0.15, sg * 12]]}
            for sg, k in ((1, k_l), (-1, k_r)) if k]


FIGS = {
    # Horus: raised open left hand, right fist; veins strong on the working arm
    "horus": (hand("l", 0.9, 1.0) + hand("r", 1.3, 1.1) + forearm("l", 1.0, 1.2) + forearm("r", 1.3, 1.0)
              + upperarm("l", 1.2) + upperarm("r", 0.8) + neck(1.0, 1.0, 0.2)),
    # Isis: same anatomy, much softer; head turned to her right stretches the left sternocleidomastoid
    "isis": (hand("l", 0.5, 0.35) + hand("r", 0.8, 0.45) + forearm("l", 0.4, 0.3) + forearm("r", 0.8, 0.4)
             + neck(0.8, 0.35, 0.14)),
}

GAIN = 2.0  # colossal stone: a vein must survive 25 m of distance and the stone grain
selected, destination = sys.argv[1:] if len(sys.argv) > 1 else (None, None)
for name, feats in FIGS.items():
    if selected and name != selected:
        continue
    for f in feats:
        f["h"] = round(f["h"] * GAIN, 3)
    p = os.path.join(HERE, name + "_body.body.json")
    d = json.load(open(p))
    d["reliefs"] = feats
    d["max_tris"] = 160000  # room for the refined tendon and vein strips
    json.dump(d, open(destination or p, "w"), indent=2)
    print(name, len(feats), "reliefs")
