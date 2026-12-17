"""Officer with peaked beret and moustache, dressed on the user's male base body."""
import bpy, sys, math, importlib
from mathutils import Vector
import os; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")
sys.path[:] = [D] + [p for p in sys.path if p != D]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit; importlib.reload(lowpoly_kit)
from lowpoly_kit import Kit, rect, mirror_ring, oct_ring, setup_stage, prepare_base

PAL = dict(skin=(222, 172, 140), skin_d=(204, 152, 122), dark=(38, 34, 40), hair=(82, 74, 72),
           shirt=(136, 131, 92), shirt_d=(118, 113, 79), shirt_l=(152, 146, 104), under=(92, 86, 62),
           pants=(122, 116, 84), belt=(78, 62, 56), buckle=(196, 174, 132), button=(206, 196, 168),
           cap=(78, 75, 80), cap_d=(60, 57, 63), gold=(222, 164, 62), red=(158, 46, 48),
           shoe=(72, 67, 73), sole=(48, 44, 50))
K = Kit("Officer", PAL)
sc = bpy.data.scenes.get("Officer") or bpy.data.scenes.new("Officer")
bpy.context.window.scene = sc
setup_stage(sc)
base, rig = prepare_base(sc, "Character_Male_Face_01", "Armature", "Officer", curl=(28, 42, 34))

# ---------------- shirt: bloused over the belt ----------------
TORSO = [(.925, .168, .118, .130), (.958, .194, .150, .146), (1.03, .199, .160, .146), (1.12, .195, .160, .140),
         (1.22, .191, .156, .145), (1.32, .188, .143, .152), (1.40, .182, .098, .142), (1.455, .142, .060, .116), (1.482, .080, .056, .092)]
def tring(z, hw, f, b, flat=.80):
    return mirror_ring([(0, -f, z), (flat * hw, -f * .93, z), (hw, -f * .42, z), (hw, b * .42, z), (.62 * hw, b * .94, z), (0, b, z)])
K.loft("Shirt", [tring(*r) for r in TORSO], "shirt")

def seat(part, x, z, target="Shirt"):
    return K.hit(target, (x, -.6, z))
# placket + buttons
K.strap("Trim", [K.hit("Shirt", (0, -.6, z))[0] for z in (1.350, 1.24, 1.12, 1.03, .966)], (1, 0, 0), .034, .008, "shirt")
def button(x, z, r=.0085, lift=.004, target="Shirt"):
    p, n = K.hit(target, (x, -.6, z))
    K.plate("Trim", [(r * math.cos(a), r * math.sin(a)) for a in [math.radians(60 * i) for i in range(6)]], p + n * lift, "button", n=n, t=.007, bevel=.002)
for z in (1.325, 1.245, 1.14, 1.035): button(0, z)
# chest pockets with flaps
for s in (1, -1):
    p, n = seat("Shirt", .094 * s, 1.172); n.x *= .5
    K.plate("Trim", [(-.056, -.094), (.056, -.094), (.056, .085), (-.056, .085)], p - n * .006, "shirt", n=n, t=.020, bevel=.005)
    K.plate("Trim", [(-.060, .034), (0, .026), (.060, .034), (.060, .098), (-.060, .098)], p - n * .006, "shirt_l", n=n, t=.029, bevel=.005)
    q = p + Vector((0, 0, .050)) + n * .022
    K.plate("Trim", [(.009 * math.cos(a), .009 * math.sin(a)) for a in [math.radians(60 * i) for i in range(6)]], q, "button", n=n, t=.007, bevel=.002)

# ---------------- collar ----------------
K.loft("Shirt", [mirror_ring([(0, -.058, 1.440), (.046, -.054, 1.450), (.080, -.005, 1.465), (.076, .060, 1.475), (.048, .108, 1.470), (0, .118, 1.470)]),
                 mirror_ring([(0, -.050, 1.448), (.044, -.052, 1.470), (.072, -.005, 1.512), (.068, .056, 1.528), (.042, .104, 1.532), (0, .112, 1.532)])], "shirt_d")
def leaf(pts, color, t=.013):
    """Folded cloth flap: same outline pushed back/down for thickness."""
    pts = [(x, y - .007, z + .004) for x, y, z in pts]
    K.loft("Shirt", [[(x, y + t * .7, z - t * .7) for x, y, z in pts], pts], color)
K.add("Shirt", [(-.050, -.085, 1.435), (.050, -.085, 1.435), (0, -.134, 1.352), (0, -.060, 1.40)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], "under")
for s in (1, -1):
    m = lambda P: [(x * s, y, z) for x, y, z in P]
    leaf(m([(.006, -.152, 1.342), (.036, -.104, 1.432), (.074, -.130, 1.404), (.080, -.152, 1.362)]), "shirt")                         # lapel
    leaf(m([(.034, -.100, 1.436), (.066, -.046, 1.500), (.078, .030, 1.528), (.128, .020, 1.470), (.140, -.060, 1.440), (.136, -.136, 1.376), (.078, -.134, 1.408)]), "shirt_l")   # collar leaf

fall = [((.076, .022, 1.532), (.130, .012, 1.478)), ((.046, .108, 1.538), (.082, .146, 1.468)), ((0, .118, 1.538), (0, .160, 1.464))]
fall = fall + [tuple((-x, y, z) for x, y, z in st) for st in reversed(fall[:-1])]
K.loft("Shirt", [[a, b, (b[0], b[1] - .006, b[2] - .012), (a[0] * .9, a[1] * .9, a[2] - .012)] for a, b in fall], "shirt_l")

# ---------------- trousers + belt ----------------
K.loft("Pants", [tring(.742, .040, .030, .060, .55), tring(.795, .150, .084, .122, .6), tring(.86, .179, .104, .146, .7), tring(.94, .172, .112, .138, .75)], "pants")
for s in (1, -1):
    leg = [(.093, .018, .895, .076, .090, .100), (.093, .020, .83, .088, .108, .124), (.094, .022, .74, .088, .098, .108), (.100, .022, .60, .080, .086, .094),
           (.106, .016, .475, .071, .082, .074), (.107, .022, .435, .068, .076, .070), (.110, .034, .26, .069, .074, .076), (.112, .040, .125, .074, .080, .082)]
    K.loft("Pants", [[Vector((p.x * s, p.y, p.z)) for p in oct_ring(*r)] for r in leg], "pants")
K.loft("Belt", [tring(z, .181, .121, .147, .75) for z in (.882, .936)], "belt")
K.plate("Belt", rect(.034, -.029, .029), (0, -.116, .909), "buckle", t=.016, bevel=.004)
for x in (-.098, .098):
    K.plate("Belt", rect(.010, -.037, .037), (x, -.108, .909), "pants", t=.018, bevel=.003)

# ---------------- shoes ----------------
def sole_ring(z, g=0.0):
    P = [(-.034, -.150), (.030, -.150), (.054, -.100), (.048, 0), (.044, .080), (.026, .100), (-.026, .100), (-.044, .080), (-.046, 0), (-.052, -.100)]
    return [(x + math.copysign(g, x), y + math.copysign(g, y), z) for x, y in P]
def top_ring(z, hw, f, b):
    return [(-hw * .5, f, z), (hw * .5, f, z), (hw * .9, f + .02, z), (hw, (f + b) / 2, z), (hw * .9, b - .02, z), (hw * .5, b, z), (-hw * .5, b, z), (-hw * .9, b - .02, z), (-hw, (f + b) / 2, z), (-hw * .9, f + .02, z)]
for s in (1, -1):
    off = lambda r: [((.115 + x) * s, y, z) for x, y, z in r]
    K.loft("Shoes", [off(sole_ring(0, .003)), off(sole_ring(.020, .003))], "sole")
    K.loft("Shoes", [off(sole_ring(.020)), off(sole_ring(.046)), off(top_ring(.072, .047, -.112, .100)), off(top_ring(.108, .046, -.052, .096)), off(top_ring(.165, .046, -.030, .092))], "shoe")

# ---------------- sleeves + epaulettes ----------------
for s in (1, -1):
    rows = [(.140, .036, 1.466, .040, .052, .056, .008), (.192, .040, 1.446, .062, .070, .072, .022), (.217, .042, 1.372, .066, .076, .075, .010),
            (.231, .042, 1.27, .056, .068, .066), (.238, .040, 1.165, .054, .062, .062), (.245, .042, 1.105, .057, .060, .070),
            (.252, .028, 1.02, .053, .058, .060), (.262, .006, .90, .051, .056, .056), (.267, -.002, .834, .055, .061, .059), (.267, -.002, .822, .045, .051, .049)]
    K.loft("Sleeves", [[Vector((p.x * s, p.y, p.z)) for p in oct_ring(*r)] for r in rows], "shirt")
    P = lambda *a: [(x * s, .036, z) for x, z in a]
    K.strap("Epaulettes", P((.112, 1.480), (.168, 1.470), (.226, 1.448), (.272, 1.402)), (0, 1, 0), [.056, .062, .066, .066], .014, "shirt_l")
    K.strap("Epaulettes", P((.268, 1.414), (.286, 1.374)), (0, 1, 0), .072, .018, "red")
    K.strap("Epaulettes", P((.283, 1.380), (.293, 1.338)), (0, 1, 0), .066, .014, "shirt_l")

# ---------------- head dressing ----------------
K.plate("Face", [(-.066, -.030), (-.044, -.017), (0, -.011), (.044, -.017), (.066, -.030), (.056, .010), (.026, .022), (-.026, .022), (-.056, .010)], (0, -.126, 1.588), "hair", t=.020, bevel=.007)
K.loft("Face", [mirror_ring([(0, .060, 1.600), (.060, .062, 1.600), (.090, .052, 1.625), (.098, .078, 1.620), (.066, .118, 1.600), (0, .132, 1.600)]),
                mirror_ring([(0, .040, 1.66), (.10, .045, 1.66), (.130, .046, 1.66), (.131, .072, 1.66), (.090, .126, 1.66), (0, .142, 1.66)]),
                mirror_ring([(0, .030, 1.74), (.10, .035, 1.74), (.128, .030, 1.74), (.129, .065, 1.74), (.090, .126, 1.74), (0, .142, 1.74)])], "hair")
# peaked beret: snug band, crown flopping to the character's right
def hr(z, rx, ry, cx=0, cy=.004, tx=0, ty=0, peak=0):
    out = []
    for i in range(12):
        a = math.radians(30 * i); sx, cy_ = math.sin(a), math.cos(a)
        out.append(Vector((cx + rx * sx, cy - ry * cy_, z + tx * sx + ty * cy_ + (peak if i == 0 else 0))))
    return out
K.loft("Cap", [hr(1.700, .142, .150), hr(1.748, .144, .153)], "cap_d")
K.loft("Cap", [hr(1.738, .145, .154), hr(1.778, .170, .172, -.022, .010, .014, .006), hr(1.815, .160, .164, -.016, .010, .026, .012),
               hr(1.842, .112, .118, -.004, .004, .024, .014, .008)], "cap")
vis = []
for deg in (-58, -32, 0, 32, 58):
    a = math.radians(deg); sx, c = math.sin(a), math.cos(a); ext = .036 * max(.15, math.cos(a * 1.25))
    pt = lambda r, z: Vector(((.141 + r) * sx, .004 - (.149 + r) * c, z))
    vis.append([pt(-.004, 1.716), pt(ext, 1.703), pt(ext, 1.694), pt(-.004, 1.702)])
K.loft("Cap", vis, "cap_d")
p, n = K.hit("Cap", (.038, -.6, 1.800))
K.plate("Cap", [(.019 * math.cos(a), .019 * math.sin(a)) for a in [math.radians(30 + 60 * i) for i in range(6)]], p - n * .003, "gold", n=n, t=.012, bevel=.004)
for e in (-1, 1):
    K.plate("Cap", [(e * .017, -.012), (e * .027, .002), (e * .025, .027), (e * .018, .010)][::e], p - n * .003, "gold", n=n, t=.009, bevel=.002)

# ---------------- build ----------------
RIG = dict(Shirt=r"Hips|Spine", Trim="=Spine_02", Pants=r"Hips|UpperLeg|LowerLeg", Belt="=Hips", Shoes=r"Ankle|Ball",
           Sleeves=r"Shoulder|Elbow|Hand_|Clavicle", Epaulettes=r"Shoulder|Clavicle", Cap="=Head", Face="=Head")
t = K.build(sc, rig=rig, body=base, regions=RIG)
K.dress_body(base, rig, {(.014, .012): "dark", (.231, .301): "hair"}, "skin",
             keep=lambda c, b: (b in ("Head", "Neck", "Eyes", "Eyebrows") and (1.505 if c.y > .06 else 1.46) < c.z < 1.728) or (1.46 < c.z < 1.6 and abs(c.x) < .06 and c.y < .06)
             or (abs(c.x) > .19 and c.z < .855 and not any(k in b for k in ("Leg", "Hips", "Spine"))))
print("tris", t, "total", sum(t.values()) + len(bpy.data.objects["Officer_Body_Skin"].data.polygons))
lowpoly_kit.audit(K.name)
