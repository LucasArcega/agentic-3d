"""Generate editable Horus face studies. See LEIAME for the Blender and Godot commands."""
import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = ROOT / "build" / "horus_steps"
HEAD = "horus_statue_head"


def design(stage):
    """Keep immutable source indices so a phase never depends on a prior Blender run."""
    a = json.loads((HERE / (HEAD + ".base.json")).read_text(encoding="utf8"))
    if stage == 1:
        return a
    base = a["elements"]
    # First seven masses are axial. Each side has 17 mirrored features.
    assert len(base) == 41 and base[10]["neg"] and base[12]["neg"]
    remove = {4, 5, 6}
    for start in (7, 24):
        remove.update(start+j for j in [2, 3, 4])
        if stage >= 3:
            remove.update(start+j for j in [8, 9, 10])
        if stage >= 4:
            remove.update(start+j for j in [1, 11, 12, 13, 14, 15, 16])
    a["elements"] = [v for i,v in enumerate(base) if i not in remove]
    a["_why_face"] = "Hybrid study %d. Regenerate with horus_face_stages.py from the frozen 41-mass base." % stage
    a["surfaces"] = surfaces = []
    a["strokes"] = []
    a["resolution"] = .015
    base[1].update(ell=[.273,.24,.233], at=[0,-.482,.182])
    base[2].update(ell=[.345,.405,.403], at=[0,-.307,-.191])

    def loft(name, rows, **extra):
        surfaces.append(dict(name=name, kind="loft", rows=rows, sides=48, steps=5, **extra))
        return surfaces[-1]

    def rim(name, rows, sides=12):
        surfaces.append(dict(name=name, kind="sweep", rows=rows, sides=sides, steps=4, mirror=True))

    def stroke(path, radius, depth):
        return dict(path=path, radius=radius, depth=depth, mirror=True)

    # The width stations sit near the cutting edge. A separate mandible leaves a narrow seam.
    upper = loft("maxilla", [
        [0,-.422,.049,.235,.277,.089], [0,-.585,.024,.304,.377,.045],
        [0,-.71,.042,.298,.393,.031], [0,-.825,.076,.244,.341,.032],
        [0,-.954,.089,.179,.285,.029], [0,-1.066,.077,.139,.214,.028],
        [0,-1.162,.044,.095,.145,.055], [0,-1.222,-.032,.057,.116,.062],
        [0,-1.252,-.069,.026,.09,.042], [0,-1.268,-.051,.009,.042,.017]])
    loft("mandible", [
        [0,-.408,-.079,.245,.089,.186], [0,-.604,-.037,.289,.036,.189],
        [0,-.73,-.002,.284,.025,.15], [0,-.858,.019,.215,.022,.11],
        [0,-.969,.027,.163,.024,.096], [0,-1.073,-.002,.114,.032,.062],
        [0,-1.155,-.034,.057,.015,.032], [0,-1.186,-.05,.017,.009,.012]])
    upper["strokes"] = [stroke([[.154,-.93,.268],[.137,-.972,.263]],.073,-.043)]
    if stage >= 3:
        # Place lid margins on the globe in a rotated basis instead of using circular tori.
        a["spheres"], a["tori"] = [], []
        cx, cy, cz, radius = .341,-.48,.344,.16
        for sign, i in [(1,7),(-1,24)]:
            base[i+5].update(ell=[.205,.192,.151], at=[sign*.385,-.499,.333])
            base[i+6].update(chain=[[sign*x,y,z,r] for x,y,z,r in [
                [.12,-.597,.387,.055],[.266,-.611,.48,.067],[.386,-.553,.507,.069],
                [.539,-.41,.455,.074],[.642,-.253,.343,.055]]])
            a["spheres"].append(dict(at=[sign*cx,cy,cz],r=radius))
            a["tori"].append(dict(at=[sign*.382,-.624,.345],R=.05,r=.012,rot=[90,0,sign*15]))
            a["spheres"].append(dict(at=[sign*.383,-.633,.35],r=.021))
        angle = math.radians(33)
        for name, height, width in [("upper_lid",.092,.026),("lower_lid",-.068,.022),
                                    ("malar_fold",-.118,.016)]:
            arc = []
            for j in range(13):
                u = 2*j/12-1
                x = .151*u
                z = .022*u + height*(1-u*u)
                depth = math.sqrt(max(0,radius**2-x*x-z*z))
                if name == "malar_fold":
                    depth += .021
                elif name == 'upper_lid':
                    depth += .009
                arc.append([cx+x*math.cos(angle)+depth*math.sin(angle),
                            cy+x*math.sin(angle)-depth*math.cos(angle),
                            cz+z, width*(1-.28*u*u)])
            rim(name, arc)
        rim("brow", [[.142,-.603,.37,.025],[.258,-.675,.467,.032],
                     [.386,-.624,.503,.037],[.53,-.51,.459,.032],[.62,-.308,.338,.014]])
    if stage >= 4:
        # Continuous malar volume and ear backing beneath the helix.
        for sign, i in [(1,7),(-1,24)]:
            base[i].update(ell=[.213,.235,.264], at=[.429*sign,-.363,-.003])
            a["elements"].extend([
                dict(ell=[.155,.165,.234],at=[.522*sign,-.263,-.158],rot=[0,18*sign,0]),
                dict(ell=[.124,.169,.228],at=[.673*sign,-.014,.084],rot=[0,0,-22*sign]),
                dict(ell=[.124,.115,.157],at=[.776*sign,-.075,.094],rot=[0,0,-22*sign],neg=True)])
        base[3].update(ell=[.387,.425,.588],at=[0,.104,-.622])
        rim("helix", [[.689,-.135,.111,.03],[.69,-.146,.22,.04],[.739,-.084,.283,.043],
                      [.786,.023,.275,.043],[.801,.102,.181,.041],[.801,.115,.045,.043],
                      [.772,.053,-.081,.049],[.737,-.038,-.104,.05],[.691,-.106,-.047,.042],
                      [.676,-.106,.019,.028]])
        rim("antihelix", [[.699,-.117,-.012,.024],[.736,-.044,.018,.028],
                          [.741,.014,.105,.022],[.719,-.034,.158,.018],[.695,-.116,.14,.015]])
        rim("jaw_edge", [[.647,-.169,-.035,.04],[.63,-.251,-.157,.044],
                         [.535,-.335,-.292,.053],[.449,-.407,-.343,.048],[.374,-.489,-.303,.027]])
    if stage >= 5:
        a["strokes"] = [
            stroke([[.324,-.628,.014],[.358,-.613,-.09],[.379,-.583,-.202],
                    [.351,-.55,-.275],[.369,-.498,-.323]],.045,-.022),
            stroke([[.406,-.547,-.249],[.453,-.519,-.281],[.506,-.471,-.26],
                    [.561,-.445,-.191],[.611,-.369,-.112]],.041,-.019),
            stroke([[.514,-.558,.066],[.552,-.494,.039],[.593,-.432,.012]],.029,-.009)]
        a["strokes"].append(stroke([[.351,-.617,-.09],[.37,-.59,-.177],
                                    [.352,-.535,-.272],[.382,-.478,-.344]],.072,.018))
        upper["strokes"].append(stroke([[.207,-.821,.25],[.197,-.844,.244],[.181,-.883,.236]],.026,-.011))
    return a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Also write the final editable sculpt spec")
    args = parser.parse_args()
    STUDIES.mkdir(parents=True, exist_ok=True)
    for stage in range(1,6):
        spec = design(stage)
        if stage == 5 and args.publish:
            (HERE / (HEAD+".sculpt.json")).write_text(json.dumps(spec, indent=1)+"\n",encoding="utf8")
        spec["out"] = f"build/horus_steps/head_{stage}.glb"
        (STUDIES/f"head_{stage}.json").write_text(json.dumps(spec, indent=1)+"\n",encoding="utf8")


if __name__ == "__main__":
    main()
