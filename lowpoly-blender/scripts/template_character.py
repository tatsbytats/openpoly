"""Starter character: T-shirt, trousers, shoes, fitted to whatever base body it is given.
Copy into the project, edit the CONFIG block, then replace garments one by one.
Run inside Blender:  import runpy; runpy.run_path(r"<project>/<name>.py")
"""
import os, bpy, sys, math, importlib
from mathutils import Vector

# ---------------- CONFIG ----------------
KIT_DIR = os.path.dirname(os.path.abspath(__file__))     # lowpoly_kit.py lies beside this file
NAME, SRC_BODY, SRC_RIG = "CharacterTemplate", "Character_Male_Face_01", "Armature"
PAL = dict(skin=(222, 172, 140), dark=(38, 34, 40), hair=(82, 62, 52),
           shirt=(96, 122, 138), shirt_d=(80, 103, 118), pants=(92, 88, 96),
           shoe=(72, 67, 73), sole=(190, 184, 174))
SWATCH = {(.014, .012): "dark", (.231, .301): "hair"}   # from lowpoly_kit.swatches(body)
# ----------------------------------------
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit; importlib.reload(lowpoly_kit)
from lowpoly_kit import *

K = Kit(NAME, PAL)
sc = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME)
bpy.context.window.scene = sc
setup_stage(sc)
base, rig = prepare_base(sc, SRC_BODY, SRC_RIG, NAME)

# 1. Measure the body, add ease (cloth thickness), loft. Ease differs per garment so layers never coincide.
T = measure(base, r"Hips|Spine|Clavicle", (.80, .86, .92, .98, 1.06, 1.14, 1.22, 1.30, 1.38))
L = measure(base, r"(Upper|Lower)Leg_L|Ankle_L", (.16, .26, .35, .42, .48, .58, .68, .76))
A = measure(base, r"(Shoulder|Elbow)_L", (1.20, 1.26, 1.32))
def body_rows(zs, ease): return [(z, T[z][2] + ease, T[z][3] + ease - T[z][1], T[z][4] + ease + T[z][1]) for z in zs if z in T]

hip = {r[0]: r for r in body_rows((.80, .86, .92, .98), .010)}
# The pelvis only fills the gap between the legs: keep it behind the thigh fronts or it reads as a nappy.
K.loft("Pants", [torso_ring(.735, .036, .020, .050), torso_ring(.80, hip[.80][1] - .030, hip[.80][2] - .042, hip[.80][3] - .030),
                 torso_ring(.86, hip[.86][1] - .004, hip[.86][2] - .012, hip[.86][3] - .008), torso_ring(*hip[.92]), torso_ring(*hip[.98])], "pants")
for s in (1, -1):
    rows = [(L[z][0], L[z][1], z, L[z][2] + .012, L[z][3] + .012, L[z][4] + .012) for z in sorted(L)]
    rows[0] = rows[0][:3] + (rows[1][3] - .004, rows[1][4] - .004, rows[1][5] - .004)      # straight hem, not the ankle
    rows.append((rows[-1][0], rows[-1][1], .87, rows[-1][3] - .004, rows[-1][4] - .004, rows[-1][5] - .004))
    K.loft("Pants", [[Vector((p.x * s, p.y, p.z)) for p in oct_ring(*r)] for r in rows], "pants")

shirt = body_rows((.92, .98, 1.06, 1.14, 1.22, 1.30, 1.38), .020)
shirt[-1] = (1.385, shirt[-2][1] - .004, shirt[-1][2], shirt[-1][3])
shirt += [(1.45, .135, .060, .116), (1.478, .080, .054, .094)]                           # shoulder slope, neck opening
K.loft("Shirt", [torso_ring(.905, shirt[0][1] - .012, shirt[0][2] - .012, shirt[0][3] - .012)] + [torso_ring(*r) for r in shirt], "shirt")
K.loft("Shirt", [torso_ring(1.455, .090, .060, .124), torso_ring(1.492, .080, .056, .118)], "shirt_d")       # collar rib
for s in (1, -1):
    a = A[1.26]
    sl = [(.140, a[1] - .004, 1.462, .040, .052, .056, .008), (.190, a[1], 1.442, .060, .068, .070, .020), (.214, a[1], 1.370, .064, .074, .073, .010),
          (a[0], a[1], 1.26, a[2] + .020, a[3] + .022, a[4] + .020), (A[1.20][0], A[1.20][1], 1.195, a[2] + .018, a[3] + .022, a[4] + .022)]
    K.loft("Sleeves", [[Vector((p.x * s, p.y, p.z)) for p in oct_ring(*r)] for r in sl], "shirt")

# 2. Seat details with hit() instead of guessing depths.
p, n = K.hit("Shirt", (.085, -.6, 1.235)); n.x *= .5
K.plate("Pocket", [(-.036, -.044), (0, -.054), (.036, -.044), (.036, .040), (-.036, .040)], p - n * .006, "shirt_d", n=n, t=.016, bevel=.004)

# 3. Shoes follow the foot.
def sole(z, g=0.0):
    P = [(-.034, -.150), (.030, -.150), (.054, -.100), (.048, 0), (.044, .080), (.026, .100), (-.026, .100), (-.044, .080), (-.046, 0), (-.052, -.100)]
    return [(x + math.copysign(g, x), y + math.copysign(g, y), z) for x, y in P]
def upper(z, hw, f, b):
    return [(x * hw, f + (b - f) * t, z) for x, t in ((-.5, 0), (.5, 0), (.9, .12), (1, .5), (.9, .88), (.5, 1), (-.5, 1), (-.9, .88), (-1, .5), (-.9, .12))]
for s in (1, -1):
    off = lambda r: [((.115 + x) * s, y, z) for x, y, z in r]
    K.loft("Shoes", [off(sole(0, .003)), off(sole(.022, .003))], "sole")
    K.loft("Shoes", [off(sole(.022)), off(sole(.046)), off(upper(.074, .046, -.105, .100)), off(upper(.105, .042, -.036, .092)), off(upper(.19, .034, .000, .078))], "shoe")

# 4. Build, bind, hide covered skin, check.
K.build(sc, rig=rig, body=base, regions=dict(Shirt=r"Hips|Spine", Sleeves=r"Shoulder|Clavicle", Pants=r"Hips|UpperLeg|LowerLeg", Shoes=r"Ankle|Ball", Pocket="=Spine_02"))
K.dress_body(base, rig, SWATCH, "skin",
             keep=lambda c, b: (b in ("Head", "Neck", "Eyes", "Eyebrows") and c.z > (1.50 if c.y > .05 else 1.46))
             or (any(k in b for k in ("Shoulder", "Elbow", "Hand", "inger", "humb")) and c.z < 1.25))
audit(NAME)
