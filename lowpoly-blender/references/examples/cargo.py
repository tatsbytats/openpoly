"""A loaded rack: hard case, two flat crates, ammo box, all held by taut straps. Shows stamp(), lash(), glow and variant().
Built for practice after the cargo of a low-poly quad bike."""
import os, sys, importlib, bpy
from mathutils import Vector
KIT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "Cargo"
PAL = dict(case=(122, 84, 62), case_d=(98, 67, 50), crate=(160, 138, 112), crate_d=(138, 118, 95), green=(72, 84, 66), green_d=(56, 66, 52),
           metal=(66, 70, 75), strap=(52, 55, 60), rope=(84, 72, 60), dark=(42, 44, 48), amber=(226, 132, 62))
scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME); bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)

def box(part, levels, color, c=.0):
    """Box through (z, half x, half y) levels with corners clipped by c: cases, lids, crates."""
    def ring(z, x, y):
        if not c: return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        return [(-x + c, -y, z), (x - c, -y, z), (x, -y + c, z), (x, y - c, z), (x - c, y, z), (-x + c, y, z), (-x, y - c, z), (-x, -y + c, z)]
    K.loft(part, [ring(*l) for l in levels], color)

# Small parts, modelled once facing -Y with their back on the origin.
K.plate("latch", L.rect(.055, .018, .048), (0, .004, 0), "dark", t=.022, bevel=.006)
K.tube("latch", [(-.042, 0, .02), (-.038, -.012, -.028), (.038, -.012, -.028), (.042, 0, .02)], .007, "dark", n=4)
K.plate("clip", L.rect(.017, -.05, .05), (0, .004, 0), "metal", t=.018, bevel=.005)
K.tube("loop", [(-.055, .012, .035), (-.052, -.02, .0), (-.028, -.026, -.035), (.028, -.026, -.035), (.052, -.02, 0), (.055, .012, .035)], .011, "rope", n=5)

# Hard case, 69 x 52 x 38 cm: body leans in at the bottom, the lid overhangs it, raised ribs on top.
box("hard", [(0, .315, .23), (.02, .33, .245), (.27, .34, .255)], "case", c=.05)
box("hard", [(.262, .332, .247), (.285, .345, .26), (.32, .345, .26), (.355, .315, .23)], "case", c=.05)
for x in (-.225, 0, .225): K.slab("hard", [(-.262, .27), (-.262, .325), (-.225, .375), (.225, .375), (.262, .325), (.262, .27)], "case", t=.055, bevel=.01, origin=(x, 0, 0))
K.slab("hard", [(-.31, .34), (-.29, .367), (.29, .367), (.31, .34)], "case_d", t=.055, bevel=.008, u=(1, 0, 0))
for x in (-.11, .11): K.stamp("latch", "hard", (x, -.252, .20)); K.stamp("latch", "hard", (x, .252, .20), yaw=180)
for x in (-.225, .225): K.stamp("clip", "hard", (x, -.258, .275))
for y in (-.10, .10): K.stamp("latch", "hard", (.337, y, .20), yaw=90); K.stamp("latch", "hard", (-.337, y, .20), yaw=-90)

# Flat crate, 66 x 32 x 15 cm: box, lid with a small step, battens, rope handles between two end posts.
box("crate1", [(0, .325, .155), (.125, .325, .155)], "crate"); box("crate1", [(.122, .318, .148), (.142, .318, .148)], "crate")
for x in (-.18, .18): K.slab("crate1", [(-.135, .135), (-.125, .165), (.125, .165), (.135, .135)], "crate_d", t=.07, bevel=.008, origin=(x, 0, 0))
for s in (1, -1):
    for y in (-.125, .125): K.slab("crate1", [(-.027, -.003), (-.027, .145), (.027, .145), (.027, -.003)], "crate_d", t=.03, bevel=.006, origin=(s * .335, y, 0))
    K.stamp("loop", "crate1", (s * .325, 0, .075), yaw=90 * s)

# Ammo box: straight body, thin overhanging lid, folded handle.
box("ammo", [(0, .085, .18), (.175, .088, .185)], "green", c=.008); box("ammo", [(.17, .096, .195), (.195, .096, .195), (.205, .088, .187)], "green_d", c=.012)
K.tube("ammo", [(0, -.075, .20), (0, -.06, .235), (0, .06, .235), (0, .075, .20)], .009, "metal", n=4)
K.stamp("latch", "ammo", (0, -.183, .125))

# Rack: bars with visible corners, standing 30 cm up. Its top carries the load at z = .312.
for x in (-.60, .60): K.tube("Rack", [(x, -.52, .30), (x, .52, .30)], .016, "metal", n=6)
for y in (-.52, -.17, .17, .52): K.tube("Rack", [(-.60, y, .296), (.60, y, .296)], .016, "metal", n=6)
for x in (-.59, .59):
    for y in (-.51, .51): K.tube("Rack", [(x, y, .30), (x, y * 1.06, 0)], .018, "metal", n=6)
for x in (-.5, .5): K.plate("Rack", L.rect(.05, -.03, .03, .012), (x, -.53, .30), "amber", t=.03, bevel=.008)

# The load. Nothing sits perfectly square: two or three degrees, and the upper crate a little smaller and shifted.
Z = .309                                              # 3 mm into the bars, so nothing floats
K.stamp("hard", "Load", (.22, .225, Z))
K.stamp("crate1", "Load", (.14, -.265, Z), yaw=3)
K.stamp("crate1", "Load", (.155, -.262, Z + .143), yaw=-1, scale=.96)
K.stamp("ammo", "Load", (-.36, -.16, Z), yaw=-4)
K.drop("latch", "clip", "loop", "hard", "crate1", "ammo")

# Straps last: lash() finds the corners by itself.
for x in (.02, .36): K.lash("Straps", "Load", (x, -.53, .30), (x + .03, .53, .30), .028, .012, "strap")
K.lash("Straps", "Load", (-.61, -.20, .30), (.61, -.22, .30), .028, .012, "strap")

print(K.build(scene, glow=("amber",)))
L.setup_stage(scene); L.audit(NAME, 3000)
