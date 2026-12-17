"""Worked example: a clear bottle with water, ribs and a spiral, measured from a photo. Run with runpy.run_path.

Heights and radii are pixels in the photo. 22 cm tall; origin under the base so it stands on the ground."""
import sys, os, math, importlib, bpy
from mathutils import Vector
KIT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "WaterBottle"
# fourth number = opacity in percent
PAL = dict(air=(176, 202, 250, 42), light=(148, 186, 251, 52), water=(126, 170, 250, 57), deep=(110, 157, 248, 62), surface=(96, 142, 236, 85),
           cap=(44, 94, 226), cap_d=(32, 74, 196))
PX, FLOOR, N = .22 / 788, 860, 10
WIDE = 1.03                                              # a 10-sided ring is narrower across its flats than the circle
Z = lambda y: (FLOOR - y) * PX
LEVEL = 230                                              # water line

def ring(y, r, n=N, y2=None, r2=None):
    """Flat ring; y2 / r2 apply to every other point."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n; odd = k % 2
        rr = (r2 if odd and r2 is not None else r) * PX * WIDE
        out.append(Vector((math.sin(a) * rr, -math.cos(a) * rr, Z(y2 if odd and y2 is not None else y))))
    return out

scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME)
bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)

# ---- one continuous skin: rings below the spiral, the spiral, rings above it
CREST, GROOVE = 116, 103
lower = [ring(849, 34), ring(847, 80, y2=859), ring(838, 102, y2=846), ring(812, 115), ring(772, 119), ring(750, GROOVE)]
upper = [ring(456, GROOVE), ring(444, CREST), ring(408, CREST)]
for y in (394, 350, 306): upper += [ring(y, GROOVE)] + ([ring(y - 13, CREST), ring(y - 31, CREST)] if y > 306 else [])
upper += [ring(293, CREST), ring(252, 113), ring(LEVEL, 97), ring(203, 77), ring(178, 52), ring(157, 51),
          ring(155, 62), ring(147, 62), ring(145, 47), ring(84, 47), ring(84, 39), ring(100, 39)]
verts = [p for r in lower + upper for p in r]; faces = []
B, T = (len(lower) - 1) * N, len(lower) * N              # first vertex of the rings that border the spiral
for rows, at in ((len(lower), 0), (len(upper), T)):
    for i in range(rows - 1):
        for j in range(N): a, b, k = at + i * N, at + (i + 1) * N, (j + 1) % N; faces.append((a + j, a + k, b + k, b + j))
faces.append(tuple(range(N)))                            # underside

# Spiral: STARTS grooves climb side by side. Rows follow the climb, and their ends merge into the border rings.
PITCH, STARTS, HEIGHT = 49, 2, 750 - 456
ROWS = ((0, GROOVE), (14, CREST), (35, CREST)); seen = {}
def vid(k, m):
    if k == N: return vid(0, m + len(ROWS) * STARTS)
    off, r = ROWS[m % len(ROWS)]; h = m // len(ROWS) * PITCH + off + PITCH * STARTS * k / N
    if h < 7: return B + k
    if h > HEIGHT - 7: return T + k
    if (k, m) not in seen:
        a = 2 * math.pi * k / N; seen[k, m] = len(verts)
        verts.append(Vector((math.sin(a) * r * PX * WIDE, -math.cos(a) * r * PX * WIDE, Z(750 - h))))
    return seen[k, m]
for m in range(-len(ROWS) * STARTS - 1, int(HEIGHT / PITCH + 2) * len(ROWS)):
    for k in range(N):
        f = (vid(k, m), vid(k + 1, m), vid(k + 1, m + 1), vid(k, m + 1))
        if len(set(f)) > 2: faces.append(f)
K.add("Bottle", verts, faces, "water")
K.recolor("Bottle", "air", lambda c, n: c.z > Z(LEVEL))
K.recolor("Bottle", "light", lambda c, n: Z(452) < c.z < Z(LEVEL))
K.recolor("Bottle", "deep", lambda c, n: c.z < Z(752))
K.add("Water", ring(LEVEL + 1, 96), [tuple(range(N))], "surface")      # a single face is enough, seen from above

# ---- cap: ridged grip, then the smooth safety ring
G = 2 * N
K.loft("Cap", [ring(128, 50, G), ring(128, 60, G, r2=54), ring(84, 59, G, r2=53), ring(73, 47, G, r2=46)], "cap")
K.loft("Cap", [ring(144, 50), ring(144, 59), ring(129, 59), ring(128, 50)], "cap_d")

print(K.build(scene, clear=("Bottle", "Water"), pivots=dict(Cap=(0, 0, Z(144)))))
L.setup_stage(scene)
L.audit(NAME, 1100)
