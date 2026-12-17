"""Starter vehicle: a small pickup. Copy into the project, rename, then replace part by part.
Run with: import runpy; runpy.run_path(r"<this file>")

Front is -Y, up is +Z, origin on the ground in the middle. Model the +X half and mirror it."""
import os, sys, math, importlib, bpy
from mathutils import Vector
KIT_DIR = os.path.dirname(os.path.abspath(__file__))     # lowpoly_kit.py lies beside this file
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "VehicleTemplate"
PAL = dict(paint=(74, 128, 122), paint_l=(96, 152, 144), trim=(70, 72, 78), under=(36, 37, 42), glass=(58, 78, 94),
           tyre=(46, 46, 50), rim=(150, 150, 146), lamp=(236, 226, 196), amber=(212, 118, 60), red=(172, 52, 46))
R, W, TRACK, AXLES = .42, .32, .74, (-1.22, 1.24)        # wheel radius, width, centre to centre / 2, axle positions
ARCH = .53

scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME)
bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)

def arch(y, r, n=6, z=R, a0=-8, a1=188):
    """Points over a wheel from back to front, as (y, z)."""
    return [(y + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

# 1. Body: one side profile with the wheel arches cut out, over a narrower dark block that fills the hollows.
K.slab("Body", [(-1.98, .46), (-1.98, .78), (-1.88, .98), (-.74, 1.08), (1.96, 1.04), (2.0, .50)] + arch(AXLES[1], ARCH)
       + arch(AXLES[0], ARCH), "paint", bevel=.05, t=lambda y, z: 1.74 + .06 * min(0, y))
K.slab("Body", [(-1.80, .34), (-1.80, .86), (1.84, .90), (1.84, .34)], "under", t=1.06, bevel=.03)

# 2. Cabin narrows towards the roof; the glass is cut into its surface.
K.slab("Body", [(-.80, 1.04), (-.34, 1.62), (-.22, 1.67), (.40, 1.67), (.50, 1.62), (.56, 1.04)], "paint", bevel=.05, t=lambda y, z: 1.60 - .42 * (z - 1.04))
for s in (1, -1):                                        # picture-right is +Y on the +X side and -Y on the other
    K.paint("Body", [(s * y, z) for y, z in ((-.58, 1.14), (-.27, 1.56), (.36, 1.56), (.42, 1.14))], (s * .72, 0, 0), "glass", d=(-s, 0, 0), depth=.25)
K.paint("Body", [(-.62, 1.13), (-.54, 1.57), (.54, 1.57), (.62, 1.13)], (0, -.5, 0), "glass", d=(0, 1, 0), depth=.5)
K.paint("Body", [(-.50, 1.20), (-.46, 1.54), (.46, 1.54), (.50, 1.20)], (0, .5, 0), "glass", d=(0, -1, 0), depth=.3)

# 3. Cargo bed: walls standing on the body.
K.slab("Body", [(.60, 1.0), (.60, 1.26), (1.96, 1.24), (1.98, 1.0)], "paint", t=.10, bevel=.02, origin=(.78, 0, 0))
K.slab("Body", [(-.80, 1.0), (-.80, 1.24), (.80, 1.24), (.80, 1.0)], "paint_l", t=.10, bevel=.02, origin=(0, 1.93, 0), u=(1, 0, 0))

# 4. Right-hand side only, mirrored at the end.
for y in AXLES:                                          # raised flare around each arch
    K.strap("Body", [(.86, a, b) for a, b in arch(y, ARCH + .01)], (1, 0, 0), .14, .06, "trim")
K.slab("Body", [(-.60, .40), (-.60, .50), (.62, .50), (.62, .40)], "trim", t=.12, bevel=.02, origin=(.86, 0, 0))
K.slab("Body", [(-.02, .93), (-.02, .97), (.14, .97), (.14, .93)], "trim", t=.05, bevel=.012, origin=(.87, 0, 0))
K.slab("Body", [(-.66, 1.10), (-.66, 1.26), (-.58, 1.28), (-.54, 1.10)], "trim", t=.20, bevel=.03, origin=(.90, 0, 0))
K.plate("Body", L.rect(.15, -.08, .08, .03), (.56, -1.93, .80), "lamp", t=.09, bevel=.02)
K.plate("Body", L.rect(.05, -.08, .08, .02), (.77, -1.91, .80), "amber", t=.08, bevel=.02)
K.plate("Body", L.rect(.08, -.12, .12, .02), (.72, 1.95, .84), "red", n=(0, 1, 0), t=.07, bevel=.02)
K.mirror("Body", lambda c: c.x > .3)

# 5. Pieces across the middle.
K.plate("Body", L.rect(.36, -.10, .10, .03), (0, -1.93, .80), "under", t=.06, bevel=.015)
for z in (.75, .80, .85): K.plate("Body", L.rect(.34, -.012, .012), (0, -1.98, z), "rim", t=.03, bevel=.004)
K.slab("Body", [(-2.10, .42), (-2.12, .60), (-1.90, .62), (-1.90, .42)], "trim", t=1.66, bevel=.04)
K.slab("Body", [(1.92, .44), (1.92, .60), (2.12, .60), (2.12, .44)], "trim", t=1.66, bevel=.04)

# 6. Wheels are separate objects that turn about their own axle.
pivots = {}
for y, f in zip(AXLES, "fr"):
    for s, side in ((1, "l"), (-1, "r")):                # the driver's left is +X when the front is -Y
        n = f"Wheel_{f}{side}"; pivots[n] = (s * TRACK, y, R)
        K.wheel(n, pivots[n], R, W, "tyre", "rim", "under", side=s)

print(K.build(scene, pivots=pivots, glow=("lamp", "amber", "red")))
# Other liveries: L.variant(NAME, NAME + "_Blue", dict(paint=(60, 92, 140), paint_l=(84, 118, 168)), offset=(3, 0, 0))
L.setup_stage(scene)
L.audit(NAME, 6000)
