"""Starter prop: a toy ray blaster. Copy into the project, rename, then replace part by part.
Run with: import runpy; runpy.run_path(r"<this file>")

Barrel points to -Y, up is +Z, and the origin sits in the hand."""
import os, sys, importlib, bpy
KIT_DIR = os.path.dirname(os.path.abspath(__file__))     # lowpoly_kit.py lies beside this file
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "PropTemplate"
# One body colour, one accent, one colour for what the player touches, one dark.
PAL = dict(body=(214, 206, 190), panel=(184, 174, 158), accent=(206, 92, 60), glass=(92, 168, 176), dark=(54, 52, 60))

for c in [NAME]:
    col = bpy.data.collections.get(c)
    if col:
        for o in list(col.objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(col)
scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME)
bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)

# 1. Silhouette first: side profiles as slabs, the widest being the body.
K.slab("Body", [(.055, .046), (.075, .070), (.060, .112), (-.100, .118), (-.150, .100), (-.150, .062), (-.060, .040)], "body", t=.052, bevel=.010)
K.slab("Body", [(-.014, .055), (.044, .055), (.066, -.052), (.052, -.074), (.016, -.066)], "body", t=.034, bevel=.007)

# 2. Turned parts. Every change of radius is a separate step that catches light.
K.lathe("Body", [(.135, .020), (.215, .020)], "panel", origin=(0, 0, .082))
K.lathe("Body", [(.170, .026), (.173, .030), (.186, .030), (.189, .026)], "accent", origin=(0, 0, .082))
K.lathe("Body", [(.208, .022), (.212, .027), (.236, .027), (.244, .020)], "accent", origin=(0, 0, .082), bore=(.012, .012, "dark"))
K.lathe("Tank", [(-.050, .016), (-.038, .028), (.052, .028), (.064, .016)], "glass", origin=(0, -.030, .146))
for y in (.006, -.062): K.slab("Body", [(y - .008, .104), (y + .008, .104), (y + .008, .128), (y - .008, .128)], "accent", t=.030, bevel=.004)

# 3. Secondary shapes: raised grip panel, stripe and bolts on both sides, seated on the surface.
for s in (1, -1):
    K.slab("Body", [(.006, .030), (.040, .030), (.050, -.044), (.026, -.048)], "panel", t=.008, bevel=.003, origin=(.016 * s, 0, 0))
    K.slab("Body", [(.030, .080), (.030, .092), (-.085, .096), (-.105, .084)], "accent", t=.008, bevel=.003, origin=(.026 * s, 0, 0))
    K.lathe("Body", [(0, .009), (.005, .009), (.008, .005)], "dark", n=6, origin=(.025 * s, .048, .072), axis=(s, 0, 0))
K.slab("Body", [(-.118, .110), (-.142, .104), (-.142, .122), (-.134, .130)], "dark", t=.010, bevel=.003)

# 4. Trigger guard, and the trigger as its own object so it can move.
K.strap("Body", [(0, -.066, .044), (0, -.064, .012), (0, -.050, -.004), (0, -.016, -.004), (0, .012, .010)], (1, 0, 0), .012, .007, "body")
K.slab("Trigger", [(-.018, .046), (-.034, .046), (-.034, .026), (-.042, .012), (-.034, .010), (-.022, .026)], "accent", t=.010, bevel=.003)

print(K.build(scene, pivots=dict(Trigger=(0, -.026, .046), Tank=(0, -.030, .146))))
L.setup_stage(scene)
L.audit(NAME, 2000)
