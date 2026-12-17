"""Worked example: a greatsword measured from a tilted 2D drawing. Run with runpy.run_path.

Numbers are pixels along / across the straightened picture, so they can be checked against it.
Tip points up (+Z), flat face to -Y, origin in the grip where the leading hand holds it."""
import sys, os, importlib, bpy
KIT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "Greatsword"
PAL = dict(steel=(114, 132, 157), steel_d=(86, 101, 121), edge=(214, 218, 225), edge_d=(176, 180, 187), dark=(66, 79, 102), guard=(100, 114, 146),
           wood=(84, 73, 40), leather=(106, 64, 8))
PX, HAND = .00205, 135                       # metres per pixel (1.5 m overall), where the hand sits
S = lambda s: (s - HAND) * PX
def pts(rows): return [(S(s), t * PX, h) for s, t, h in rows]
def both(half):                              # mirror a half outline running from one centre point to the other
    return half + [(s, -t, h) for s, t, h in reversed(half) if abs(t) > 1e-6]

scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME)
bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)

# ---- blade: edge -> bevel line -> central ridge
E, B, R = .002, .013, .027                  # steep enough for light to split the two halves
K.relief("Sword", [
    pts([(186, -10, E), (192, -11.5, E), (198, -14.5, E), (201.5, -22, E), (657, -22, E), (723.5, 0, E),
         (657, 22, E), (201.5, 22, E), (198, 14.5, E), (192, 11.5, E), (186, 10, E)]),
    pts([(186, -8, B), (192, -9, B), (199, -11, B), (204, -15.5, B), (654.6, -15.5, B), (707.7, 0, B),
         (654.6, 15.5, B), (204, 15.5, B), (199, 11, B), (192, 9, B), (186, 8, B)]),
    pts([(186, 0, R), (657, 0, R)])],
    [list(range(11)), [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0]], "steel", colors=["edge", None])
# One half darker, as drawn. Mirrored on the back, so the dark half is on the viewer's left from both sides.
half = lambda c, n: c.x * n.y > 1e-5
K.recolor("Sword", "steel_d", lambda c, n: half(c, n) and abs(n.y) > .85)
K.recolor("Sword", "edge_d", lambda c, n: half(c, n) and .2 < abs(n.y) <= .85)
for d in (1, -1):                            # dark V where the blade leaves the guard
    K.paint("Sword", [(-.047, S(180)), (.047, S(180)), (.047, S(201.5)), (0, S(216.5)), (-.047, S(201.5))], (0, -.02 * d, 0), "dark", d=(0, d, 0), depth=.05)

# ---- guard: swept arms with a ridge that bends into a point towards the blade
K.relief("Sword", [
    pts([(174.7, 0, .025), (176.7, -20, .018), (179.5, -35, .011), (188.7, -45.7, .003), (186.5, -31, .010), (189, -12, .026),
         (203.3, 0, .031), (189, 12, .026), (186.5, 31, .010), (188.7, 45.7, .003), (179.5, 35, .011), (176.7, 20, .018)]),
    pts([(193.5, 0, .041), (182, -11, .034), (183, -33, .014), (182, 11, .034), (183, 33, .014)])],
    [[0, 1, 2, 2, 2, 1, 0, 3, 4, 4, 4, 3]], "guard")
# The drawing has a darker facet facing the hand: two tones of one metal, split exactly at the ridge.
K.recolor("Sword", "dark", lambda c, n: S(173) < c.z < S(194) and n.z < -.12)

# ---- grip
K.lathe("Sword", [(S(13), .0232), (S(95), .0242), (S(182), .0236)], "wood", axis=(0, 0, 1))
K.wrap("Sword", (0, 0, S(16)), .0236, 4.5 * PX, "leather", t=.003)
for s, lean in ((31.7, 1), (55, -1), (68.7, -1), (97.6, 1), (120.6, -1), (134.6, -1), (158, 1)):
    K.wrap("Sword", (0, 0, S(s)), .0240, 10.4 * PX, "leather", tilt=.365 * lean, t=.0045)

# ---- pommel
K.lathe("Sword", [(S(4), .0215), (S(14), .0225)], "guard", axis=(0, 0, 1))
K.relief("Sword", [
    pts([(-10, -15.5, .016), (6, -20, .018), (9.5, -10, .018), (9.5, 10, .018), (6, 20, .018), (-10, 15.5, .016),
         (-6, 8, .018), (-10, 0, .018), (-6, -8, .018)]),
    pts([(1.5, -13, .030), (7, -8, .030), (7, 8, .030), (1.5, 13, .030), (-4, 0, .030)])],
    [[0, 0, 1, 2, 3, 3, 4, 4, 4]], "guard", colors=["dark"], cap=True)

print(K.build(scene))
L.setup_stage(scene)
L.audit(NAME, 1200)
