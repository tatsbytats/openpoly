"""Zombie woman (floppy hat, glasses, striped shirt, torn skirt) on the user's female base body."""
import bpy, sys, math, importlib
from mathutils import Vector, Matrix
import os; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")
sys.path[:] = [D] + [p for p in sys.path if p != D]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit; importlib.reload(lowpoly_kit)
from lowpoly_kit import Kit, rect, mirror_ring, oct_ring, setup_stage, prepare_base

PAL = dict(skin=(198, 192, 172), bruise=(152, 149, 142), dark=(34, 28, 36), white=(232, 236, 232), socket=(120, 116, 122),
           brow=(150, 132, 92), teeth=(222, 206, 158), hair=(200, 184, 138), hair_d=(168, 151, 112),
           hat=(62, 122, 118), hat_d=(34, 56, 70), frame=(156, 84, 72),
           white_s=(212, 212, 206), grey_s=(122, 124, 138), strap=(150, 92, 70), clip=(202, 208, 204), band=(198, 190, 168),
           skirt=(160, 98, 78), skirt_d=(124, 76, 64), legging=(72, 74, 88), boot=(122, 116, 118), sole=(88, 82, 88), wrist=(70, 70, 86),
           blood=(164, 30, 44), blood_d=(104, 20, 32))
K = Kit("Zombie", PAL, seed=11)
sc = bpy.data.scenes.get("Zombie") or bpy.data.scenes.new("Zombie")
bpy.context.window.scene = sc
setup_stage(sc)
base, rig = prepare_base(sc, "Character_Female_Face_01", "Armature", "Zombie", arm_drop=76, curl=(24, 36, 30))
F, B_ = (0, 1, 0), (0, -1, 0)                       # looking at the front / back

# ---------------- skin: the base body itself; legs are recoloured as leggings ----------------
LEG = ("Leg", "Hips", "Ankle", "Ball")
ARM = ("Shoulder", "Elbow", "Hand", "inger", "humb")
K.add_body("Skin", base, {(.014, .012): "white", (.23, .30): "brow", (.23, .33): "blood_d"}, "skin",
           keep=lambda c, b: (b in ("Head", "Neck", "Eyes", "Eyebrows") and 1.44 < c.z < 1.755)
           or (any(k in b for k in ARM) and c.z < 1.375 and abs(c.x) > .12)
           or (any(k in b for k in LEG) and .14 < c.z < .745))
K.recolor("Skin", "legging", lambda c, n: c.z < .95 and abs(c.x) < .2 and not (abs(c.x) > .185 and c.z > .6))

def ring(rx, ry, zs, n, cy=.004, start=0.0):
    out = []
    for i in range(n):
        a = math.tau * i / n + start
        out.append(Vector((rx * math.sin(a), cy - ry * math.cos(a), zs[i % len(zs)] if isinstance(zs, (list, tuple)) else zs)))
    return out

# ---------------- face ----------------
m, mn = K.hit("Skin", (0, -.6, 1.572))
for sh in ([(-.056, -.020), (-.046, .030), (-.006, .040), (.046, .028), (.060, -.008), (.036, -.050), (-.042, -.044)],
           [(-.050, -.030), (.052, -.030), (.030, -.085), (-.036, -.080)], [(.040, .0), (.060, .0), (.056, -.055), (.048, -.06)],
           [(.040, .020), (.088, .038), (.050, .000)], [(-.040, .010), (-.094, -.004), (-.048, -.022)], [(-.030, .030), (-.066, .058), (-.046, .020)], [(.050, -.010), (.092, -.030), (.044, -.034)]):
    K.paint("Skin", sh, m, "blood", depth=.06)
hole = K.paint("Skin", [(-.043, -.018), (-.037, .020), (0, .027), (.037, .020), (.043, -.018), (.026, -.034), (-.026, -.034)], m, "dark", depth=.05)
K.sink("Skin", hole, (0, .030, 0), "dark")
K.plate("Face", [(-.032, .006), (.032, .006), (.034, .019), (0, .025), (-.034, .019)], m + Vector((0, .014, 0)), "teeth", t=.012, bevel=.002)
K.plate("Face", [(-.022, -.033), (.022, -.033), (.025, -.020), (-.025, -.020)], m + Vector((0, .014, 0)), "teeth", t=.010, bevel=.002)
for s in (1, -1):
    e, en = K.hit("Skin", (.047 * s, -.6, 1.662))
    K.paint("Skin", [(-.030, -.020), (.030, -.020), (.034, .012), (-.028, .016)], e, "socket", depth=.04)
    K.plate("Face", [(-.018, -.010), (.016, -.012), (.020, .006), (-.016, .010)][::1], e - en * .002, "white", n=en, t=.006, bevel=.002)
    g = [[Vector((.052 * s + r * math.cos(a), y + abs(.052 * s + r * math.cos(a)) * .15, 1.654 + r * .95 * math.sin(a)))
          for a in [math.tau * (i + .5) / 8 for i in range(8)]] for r, y in ((.038, -.152), (.046, -.152), (.046, -.141), (.038, -.141))]
    K.loft("Glasses", g, "frame", wrap=True)
    K.strap("Glasses", [(.094 * s, -.132, 1.664), (.128 * s, -.108, 1.664), (.141 * s, .005, 1.660)], (0, 0, 1), .013, .007, "frame")
K.plate("Glasses", rect(.010, -.006, .006), (0, -.139, 1.662), "frame", t=.013, bevel=.002)

# ---------------- hair: skull cap, jagged bangs, heavy bob ----------------
K.loft("Hair", [ring(.146, .146, 1.735, 12), ring(.150, .152, 1.775, 12), ring(.128, .130, 1.818, 12), ring(.070, .072, 1.838, 12)], "hair")
def polar(deg, rx, ry, z):
    a = math.radians(deg); return Vector((rx * math.sin(a), .004 - ry * math.cos(a), z))
bang = {-66: 1.690, -50: 1.712, -34: 1.694, -18: 1.712, -4: 1.726, 12: 1.708, 28: 1.700, 46: 1.712, 66: 1.690}
K.loft("Hair", [[polar(a, .140, .132, 1.785), polar(a, .156, .156, 1.780), polar(a, .159, .163, z + .025), polar(a, .156, .159, z), polar(a, .142, .140, z + .004)] for a, z in bang.items()], "hair")
low = [1.452, 1.425, 1.455, 1.420, 1.445, 1.415, 1.440, 1.415, 1.445, 1.420, 1.455, 1.425, 1.452]
K.loft("Hair", [[polar(a, .140, .138, 1.785), polar(a, .157, .158, 1.780), polar(a, .172, .172, 1.665), polar(a, .178, .178, 1.555), polar(a, .168, .172, z), polar(a, .146, .150, z + .012), polar(a, .146, .146, 1.60)]
                for a, z in zip([56 + i * (248 / 12) for i in range(13)], low)], "hair")
K.recolor("Hair", "hair_d", lambda c, n: n.z < -.45)

# ---------------- floppy hat, tipped back ----------------
TIP = Matrix.Translation((0, .025, 1.80)) @ Matrix.Rotation(math.radians(-15), 4, 'X') @ Matrix.Rotation(math.radians(7), 4, 'Y')
tip = lambda r: [TIP @ v for v in r]
W = [.030, .004, -.034, -.010, .022, -.018, -.040, -.012, .020, -.020, -.030, .012]
K.loft("Hat", [tip(ring(.150, .152, -.030, 12, 0)), tip(ring(.154, .156, .010, 12, 0)), tip(ring(.142, .144, .065, 12, 0)), tip(ring(.085, .088, .094, 12, 0))], "hat")
mid = [w * .35 - .004 for w in W]
K.loft("Hat", [tip(ring(.148, .150, 0.0, 12, 0)), tip(ring(.225, .225, mid, 12, 0)), tip(ring(.305, .300, [w - .010 for w in W], 12, 0)),
               tip(ring(.302, .297, [w - .022 for w in W], 12, 0)), tip(ring(.225, .225, [w - .014 for w in mid], 12, 0)), tip(ring(.146, .148, -.014, 12, 0))], "hat", wrap=True)
K.recolor("Hat", "hat_d", lambda c, n: (TIP.inverted().to_3x3() @ n).z < -.3)
K.loft("Hat", [tip(ring(.158, .160, .004, 12, 0)), tip(ring(.157, .159, .026, 12, 0))], "hat_d")

# ---------------- striped shirt ----------------
def tring(z, hw, f, b, flat=.62):
    return mirror_ring([(0, -f, z), (flat * hw, -f * .94, z), (hw, -f * .42, z), (hw, b * .42, z), (.6 * hw, b * .94, z), (0, b, z)])
K.loft("Shirt", [tring(*r) for r in ((.985, .156, .124, .134), (1.06, .146, .123, .108), (1.12, .151, .124, .106), (1.20, .168, .150, .124), (1.27, .180, .161, .142),
                                     (1.33, .182, .146, .154), (1.40, .178, .100, .146), (1.455, .136, .062, .120), (1.478, .082, .050, .094))], "white_s")
K.bands("Shirt", [(1.02 + i * .066, 1.053 + i * .066) for i in range(7)], "grey_s")
for s in (1, -1):
    c = lambda P: [(x * s, y, z) for x, y, z in P]
    top = c([(.012, -.112, 1.420), (.052, -.060, 1.490), (.082, -.004, 1.500), (.112, -.040, 1.462), (.086, -.118, 1.392)])
    K.loft("Shirt", [[(x, y + .010, z - .010) for x, y, z in top], top], "grey_s")
    # torn puff sleeve with pale stripes
    j = [.000, -.022, .006, -.018, .004, -.020, .000, -.014]
    rows = [(.140, .036, 1.466, .040, .052, .056, .008), (.196, .042, 1.450, .066, .078, .080, .028), (.228, .042, 1.385, .078, .092, .090, .016), (.232, .042, 1.318, .070, .082, .080, 0)]
    rr = [[Vector((p.x * s, p.y, p.z + (j[i] if k == 3 else 0))) for i, p in enumerate(oct_ring(*r))] for k, r in enumerate(rows)]
    K.loft("Sleeves", rr, "grey_s")
    for y in (-.030, .030, .085):
        K.paint("Sleeves", [(-.009, -.2), (.009, -.2), (.009, .2), (-.009, .2)], (.27 * s, y, 1.39), "white_s", d=(-s, 0, 0), depth=.12)

# ---------------- waistband, suspenders, torn skirt ----------------
K.loft("Skirt", [tring(.955, .166, .130, .146), tring(1.005, .160, .130, .138)], "band")
hem = [.655, .700, .625, .690, .640, .712, .650, .700, .630, .690, .645, .705, .635, .680, .620, .695]
K.loft("Skirt", [ring(.160, .128, .968, 16), ring(.212, .178, .850, 16), ring(.262, .222, hem, 16), ring(.254, .214, [z + .004 for z in hem], 16), ring(.204, .170, .850, 16), ring(.150, .118, .964, 16)], "skirt", wrap=True)
K.recolor("Skirt", "skirt_d", lambda c, n: c.z < .95 and (n.x * c.x + n.y * c.y) < 0)
for s in (1, -1):
    path = []
    for x, z in ((.088, 1.000), (.088, 1.09), (.094, 1.20), (.098, 1.28), (.104, 1.36)):
        p, n = K.hit("Shirt", (x * s, -.6, z)); path.append(p + n * .006)
    path += [Vector((.108 * s, -.070, 1.447)), Vector((.110 * s, .020, 1.482)), Vector((.104 * s, .105, 1.452))]
    for x, z in ((.090, 1.36), (.070, 1.25), (.060, 1.12), (.066, 1.000)):
        p, n = K.hit("Shirt", (x * s, .6, z), (0, -1, 0)); path.append(p + n * .006)
    K.strap("Straps", path, (1, 0, 0), .034, .010, "strap")
    K.plate("Straps", rect(.019, -.020, .020), (.088 * s, -.122, .980), "clip", t=.018, bevel=.003)

# ---------------- boots + wristbands ----------------
def sole_ring(z, g=0.0):
    P = [(-.030, -.140), (.028, -.140), (.048, -.095), (.042, 0), (.040, .080), (.024, .100), (-.024, .100), (-.040, .080), (-.040, 0), (-.046, -.095)]
    return [(x + math.copysign(g, x), y + math.copysign(g, y), z) for x, y in P]
def top_ring(z, hw, f, b, zig=None):
    P = [(-.5, 0), (.5, 0), (.9, .15), (1, .5), (.9, .85), (.5, 1), (-.5, 1), (-.9, .85), (-1, .5), (-.9, .15)]
    return [(x * hw, f + (b - f) * t, z + (zig[i % len(zig)] if zig else 0)) for i, (x, t) in enumerate(P)]
for s in (1, -1):
    off = lambda r: [((.113 + x) * s, y, z) for x, y, z in r]
    K.loft("Boots", [off(sole_ring(0, .003)), off(sole_ring(.020, .003))], "sole")
    K.loft("Boots", [off(sole_ring(.020)), off(sole_ring(.050)), off(top_ring(.080, .042, -.100, .100)), off(top_ring(.118, .041, -.040, .098)), off(top_ring(.180, .044, -.032, .100)), off(top_ring(.250, .050, -.032, .106))], "boot")
    z = [.012, -.006, .014, -.004, .010]
    K.loft("Boots", [off(top_ring(.232, .052, -.034, .108)), off(top_ring(.272, .061, -.044, .116, z)), off(top_ring(.268, .052, -.034, .106, z)), off(top_ring(.236, .046, -.028, .102))], "boot", wrap=True)
wr = [v.co for v in K.parts["Skin"].verts if v.co.x > .2 and .80 < v.co.z < .88]
wc = sum(wr, Vector()) / len(wr); wz = wc.z
for s in (1, -1):
    K.loft("Wrist", [[Vector((p.x * s, p.y, p.z)) for p in oct_ring(wc.x, wc.y, z, .040, .044)] for z in (wz - .014, wz + .014)], "wrist")

# ---------------- wear: bruises, torn knee, then blood ----------------
S, P = K.splat, K.paint
for s in (1, -1):
    side = (-s, 0, 0)
    for y, z, w in ((.03, 1.20, .022), (.0, .95, .026)):
        P("Skin", [(-w, -w), (w * .6, -w * 1.5), (w, w * .4), (-w * .4, w * 1.5)], (.27 * s, y, z), "bruise", d=side, depth=.12)
for x, z, w in ((-.108, .455, .036), (.120, .360, .016), (-.100, .375, .014)):
    q, n = K.hit("Skin", (x, -.6, z))
    P("Skin", [(-w, -w * .3), (-w * .3, -w * .9), (w * .8, -w * .6), (w, w * .5), (0, w), (-w * .8, w * .7)], q, "skin", depth=.06)
# throat and shirt front: the main spill
P("Skin", [(-.07, -.10), (.07, -.10), (.045, .02), (-.045, .02)], (0, -.055, 1.50), "blood_d", depth=.07)
q = Vector((0, -.14, 1.40))
for sh, c in (([(-.040, .115), (.044, .115), (.036, .04), (.040, -.04), (-.010, -.15), (-.052, -.13)], "blood"), ([(-.052, -.12), (-.030, -.12), (-.034, -.235), (-.046, -.225)], "blood"),
              ([(-.018, -.12), (.002, -.10), (-.010, -.20), (-.018, -.19)], "blood"), ([(.018, -.02), (.044, -.02), (.034, -.13), (.026, -.12)], "blood")):
    P("Shirt", sh, q, c, depth=.11)
for sh in ([(-.044, .02), (-.084, -.030), (-.046, -.050)], [(.036, -.02), (.076, .010), (.038, .030)], [(-.050, -.09), (-.078, -.135), (-.046, -.14)], [(.030, -.07), (.060, -.10), (.028, -.11)]):
    P("Shirt", sh, q, "blood", depth=.11)
S("Shirt", (-.092, -.15, 1.235), .024, "blood", drips=2); S("Shirt", (.060, -.15, 1.300), .013, "blood", spikes=3, drips=1); S("Shirt", (.04, -.12, 1.08), .012, "blood", spikes=3)
S("Shirt", (.02, .13, 1.30), .030, "blood", d=B_, drips=3)
# hem soaked through, with tongues creeping up the cloth
for i in range(20):
    a = math.tau * i / 20; R = K.rng.uniform
    o = Vector((.255 * math.sin(a), .004 - .216 * math.cos(a), .68)); dd = Vector((-math.sin(a), math.cos(a), 0))
    h = R(-.02, .045); lean = R(-.05, .05)
    P("Skirt", [(-.055, -.08), (.055, -.08), (.050, h * .5), (lean + .016, h + .035), (lean - .010, h + .03), (-.050, h * .4)], o, "blood", d=dd, depth=.05)
for x, z, r in ((-.17, .735, .040), (-.095, .715, .050), (-.02, .735, .034), (.065, .700, .052), (.145, .760, .046), (.19, .700, .034), (-.06, .83, .016), (.10, .86, .018)):
    S("Skirt", (x, -.2, z), r, "blood", spikes=6, drips=1, drip_len=1.6)
for x, z, r in ((-.12, .72, .046), (.02, .70, .040), (.14, .74, .046)): S("Skirt", (x, .22, z), r, "blood", d=B_, spikes=6, drips=1, drip_len=1.6)
for s in (1, -1):
    side = (-s, 0, 0)
    S("Skirt", (.25 * s, .02, .72), .050, "blood", d=side, spikes=6)
    S("Skin", (.12 * s, -.05, .335), .030, "blood", spikes=5, drips=3); S("Skin", (.16 * s, .03, .33), .026, "blood", d=side, drips=2)
    S("Skin", (.12 * s, .08, .34), .024, "blood", d=B_, drips=2); S("Skin", (.10 * s, -.05, .58), .008, "blood", spikes=2, drips=1)
    for a, d, r in (((.113 * s, -.04, .20), F, .042), ((.113 * s, -.12, .06), F, .046), ((.16 * s, .03, .18), side, .042), ((.16 * s, -.06, .05), side, .048), ((.113 * s, .10, .16), B_, .030)):
        S("Boots", a, r, "blood", d=d, spikes=6, drips=2, drip_len=2)
    S("Boots", (.113 * s, -.08, .09), .036, "blood", d=(0, .5, -1), spikes=5, drips=0)
    # hands soaked, forearms streaked
    for a, d, r in (((.32 * s, -.01, .73), side, .038), ((.30 * s, -.01, .67), side, .036), ((.29 * s, -.05, .74), F, .022), ((.24 * s, -.01, .72), (s, 0, 0), .026)):
        S("Skin", a, r, "blood", d=d, spikes=5, drips=2, drip_len=2)
    S("Skin", (.27 * s, .02, 1.14), .016, "blood", d=side, spikes=4, drips=2); S("Skin", (.24 * s, -.01, 1.20), .012, "blood", spikes=3, drips=1)
    S("Skin", (.28 * s, .0, .98), .012, "blood", d=side, drips=2, drip_len=5); S("Skin", (.26 * s, -.04, .95), .011, "blood", drips=2, drip_len=5)
S("Sleeves", (-.26, .02, 1.38), .016, "blood", d=(1, 0, 0), spikes=3); S("Hat", (-.20, -.2, 1.83), .022, "blood", d=(0, .3, -1), drips=0)

# ---------------- build ----------------
RIG = dict(Skin=".", Shirt=r"Hips|Spine", Straps=r"Spine|Hips", Sleeves=r"Shoulder|Clavicle", Skirt=r"Hips|UpperLeg", Boots=r"Ankle|Ball|LowerLeg",
           Wrist=r"Hand_|Elbow", Face="=Head", Glasses="=Head", Hair="=Head", Hat="=Head")
t = K.build(sc, rig=rig, body=base, regions=RIG)
base.hide_set(True); base.hide_render = True
print("tris", t, "total", sum(t.values()))
lowpoly_kit.audit(K.name)
