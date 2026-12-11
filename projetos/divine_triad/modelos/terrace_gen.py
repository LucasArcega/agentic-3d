import random
random.seed(7)
P=lambda l:"["+",".join("(%.3f,%.3f)"%p for p in l)+"]"
L=lambda l:"["+",".join("(%.3f,%.3f,%.3f)"%p for p in l)+"]"
# stairs with rounded nosing (2-segment chamfer, ~3.5 cm)
n=18; y0=-7.0; run=7.0/n; rise=3.8/n
pts=[(y0,0.0)]
for i in range(n):
    ya=y0+i*run; yb=y0+(i+1)*run if i<n-1 else 0.0; z=(i+1)*rise
    pts+=[(ya,z-0.035),(ya+0.01,z-0.01),(ya+0.035,z),(yb,z)]
pts+=[(0.3,3.8),(0.3,0.0)]
stairs=P(pts)
# panel joints
panels=[(-25.5,-13.0),(13.0,22.5)]
hor=[];ver={}
for (a,b) in panels:
    for z in (1.0,2.0,3.0): hor.append(((a+b)/2,0.06,z))
    for ri,(z0,z1) in enumerate(((0.6,1.0),(1.0,2.0),(2.0,3.0),(3.0,3.2))):
        x=a+(1.1 if ri%2 else 0.4)+random.random()*0.6
        while x<b-0.3:
            ver.setdefault(round(z1-z0-0.03,3),[]).append((x,0.06,(z0+z1)/2)); x+=1.4+random.random()*0.8
horc="\n".join("| cut(box(12.4,0.02,0.015), at=(%.3f,%.3f,%.3f))"%h for h in hor)
verc="\n".join("| cut(box(0.02,0.02,%s), at=%s)"%(h,L(v)) for h,v in ver.items())
# figures: polygons (x,z) local, facing +x, feet at z=0
stand=[[(-.15,0),(.2,0),(.17,.9),(.2,1.15),(.2,1.55),(-.2,1.55),(-.17,1.15),(-.2,.9)],
       [(-.1,1.5),(.1,1.5),(.13,1.7),(.1,1.85),(-.08,1.9),(-.14,1.75)],
       [(.15,1.3),(.6,1.42),(.6,1.28),(.15,1.12)]]
seat=[[(-.45,0),(.25,0),(.25,.42),(-.1,.42),(-.1,1.1),(-.45,1.1)],
      [(-.1,.4),(.2,.4),(.2,1.0),(.15,1.3),(-.1,1.3)],
      [(0,.45),(.5,.45),(.5,0),(.38,0),(.38,.3),(0,.3)],
      [(-.08,1.25),(.14,1.25),(.17,1.45),(.12,1.62),(-.08,1.66),(-.15,1.45)],
      [(.1,1.0),(.55,1.1),(.55,.98),(.1,.85)]]
def fig(polys,cx,z0,s,flip,name):
    out=[]
    for k,p in enumerate(polys):
        q=[(cx+(-x if flip else x)*s, z0+z*s) for x,z in p]
        if flip: q=q[::-1]
        out.append("| cut(extrude2d(%s,-0.10,0) | rot(90,0,0))"%P(q))
    return "\n".join(out)
figs=[]
for x in [-22.2,-20.3,-18.4,-16.5,-14.6]: figs.append(fig(stand,x,0.95,1.0,False,""))
figs.append(fig(seat,-24.4,0.95,1.1,False,""))
for x in [19.8,17.9,16.0,14.1]: figs.append(fig(stand,x,0.95,1.0,True,""))
figs.append(fig(seat,21.8,0.95,1.1,True,""))
figc="\n".join(figs)
# hieroglyph bands (z 0.75 and 3.05), signs 0.15-0.3 m, depth ~2.5 cm
groups={}
for (a,b) in panels:
    for zc in (0.75,3.05):
        x=a+0.3
        while x<b-0.2:
            w=random.choice([0.12,0.15,0.18]); h=random.choice([0.15,0.2,0.26])
            groups.setdefault((w,h),[]).append((x,0.0675,zc+random.uniform(-0.02,0.02)))
            x+=0.34
glyc="\n".join("| cut(box(%s,0.035,%s), at=%s)"%(w,h,L(v)) for (w,h),v in groups.items())
notches=[(round(-28.2+0.4*i,2),-0.15,3.62) for i in range(126)]
notches=[p for p in notches if p[0]<22.3 and not (4.4<abs(p[0])<13.1)]
src=f"""# Terrace of the Divine Triad temple: global plan coordinates (Z-up, front = -y, metres).
# Generated lists (stair profile, joints, figure silhouettes, glyph cuts, frieze notches) come from a script
# (terrace_gen.py); do not hand-edit them.
units("m")

# P1.1 terrace body, x -28.5..22.5, y 0..26, z 0..3.8. Two relief panels recessed 6 cm; course joints (1.5 cm);
# P1.4.a figure processions facing the axis (worn relief, 4 cm deep, simple silhouettes); P1.4.b glyph bands (2.5 cm)
terrace_body = box(51, 26, 3.8, at=(-3, 13, 1.9)) | bevel(vertical, 0.06) | cut(box(12.5, 0.12, 2.6), at=(-19.25, 0.0, 1.9)) | cut(box(9.5, 0.12, 2.6), at=(17.75, 0.0, 1.9))
{horc}
{verc}
{figc}
{glyc}
| mat("sandstone")

# P1.3.a plinth (darker band at the foot, partly buried) and P1.2 coping with a notched sign frieze (visible stretches only)
terrace_plinth = box(51, 0.5, 0.5, at=(-3, 0.05, 0.25)) | bevel(all, 0.03) | mat("sandstone", color=(0.62,0.44,0.24))
terrace_coping = box(51.3, 0.7, 0.42, at=(-3, 0.2, 3.61)) | bevel(all, 0.03) | cut(box(0.14, 0.04, 0.2), at={L(notches)}) | mat("sandstone")

# P1.3 left pilaster (2.0 x 0.6 x 3.9)
terrace_pilaster = box(2.0, 0.6, 3.9, at=(-26.5, -0.25, 1.95)) | bevel(all, 0.05) | mat("sandstone")

# P1.6 left end block: lower (3.3) and set back (face at y=+1), overlaps the body by 0.2
terrace_left_end = box(3.2, 26, 3.3, at=(-29.9, 14, 1.65)) | bevel(all, 0.06) | mat("sandstone")

# P1.6.a right end block: battered outer face (~10 deg); profile in x,z extruded along y
terrace_right_end = extrude2d([(21.5,0),(25.18,0),(24.5,3.8),(21.5,3.8)], -26, 0) | rot(90,0,0) | bevel(all, 0.05) | mat("sandstone")

# P2.1 staircase, 18 steps, 9.2 wide, nosings rounded ~3.5 cm; profile in (y,z) extruded along x
terrace_stairs = extrude2d({stairs}, -4.6, 4.6) | rot(90,0,0) | rot(0,0,90) | mat("sandstone")

# P2.2.a stringers (0.6 wide, x +-4.8)
stringer_r = extrude2d([(-7,0),(-7,0.4),(-0.4,4.62),(-0.4,0)], 4.5, 5.1) | rot(90,0,0) | rot(0,0,90) | bevel(all, 0.04) | mat("sandstone")
stringer_l = extrude2d([(-7,0),(-7,0.4),(-0.4,4.62),(-0.4,0)], -5.1, -4.5) | rot(90,0,0) | rot(0,0,90) | bevel(all, 0.04) | mat("sandstone")

# P2.2 jackal blocks 8.5 x 4.5 x 4.6 (x +-4.5..13, y -0.5..4), front panel recessed 5 cm and a projecting coping
jackal_block_r = box(8.5, 4.5, 4.6, at=(8.75, 1.75, 2.3)) | bevel(vertical, 0.05) | cut(box(7.2, 0.1, 3.0), at=(8.75, -0.5, 2.2)) | mat("sandstone")
jackal_block_l = box(8.5, 4.5, 4.6, at=(-8.75, 1.75, 2.3)) | bevel(vertical, 0.05) | cut(box(7.2, 0.1, 3.0), at=(-8.75, -0.5, 2.2)) | mat("sandstone")
jackal_coping_r = box(8.74, 4.74, 0.35, at=(8.75, 1.75, 4.445)) | bevel(all, 0.03) | mat("sandstone")
jackal_coping_l = box(8.74, 4.74, 0.35, at=(-8.75, 1.75, 4.445)) | bevel(all, 0.03) | mat("sandstone")

# P2.4 paving landing between the jackal blocks (9 x 4, top at z=3.82)
terrace_landing = box(9, 4.1, 0.12, at=(0, 1.95, 3.76)) | cut(box(9.2, 0.02, 0.01), at=[(0,1.0,3.82),(0,2.0,3.82),(0,3.0,3.82)]) | cut(box(0.02, 4.2, 0.01), at=[(-1.5,2,3.82),(1.5,2,3.82)]) | mat("paving")
"""
import os; open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terrace.sculta"), "w", encoding="utf-8", newline="\n").write(src)
