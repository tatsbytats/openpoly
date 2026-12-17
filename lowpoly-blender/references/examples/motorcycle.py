"""Scrambler motorcycle, measured from a side photo (1200 x 776) and a front and two three-quarter photos for the widths and the left side.
Every position is written in pixels of the side photo: V(x, px, py). Front is -Y, the photo shows the bike's right side (-X)."""
import os, sys, math, importlib, bpy
from mathutils import Vector, Matrix
KIT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
sys.path[:] = [KIT_DIR] + [p for p in sys.path if p != KIT_DIR]; sys.modules.pop("lowpoly_kit", None)
import lowpoly_kit as L; importlib.reload(L)

NAME = "Motorcycle"
S, X0, GROUND = .00222, 577, 621                        # metres per pixel (wheelbase 1.5 m), middle of the wheelbase, ground line
PAL = dict(tank=(178, 156, 122), tank_d=(146, 124, 94), rust=(146, 98, 70), rust_l=(164, 128, 98), grip=(98, 66, 52), mesh=(140, 135, 128), seat=(110, 60, 50), redpart=(128, 52, 48), frame=(52, 51, 56),
           black=(33, 32, 36), tyre=(37, 36, 38), knob=(62, 59, 57), rim=(46, 46, 51), steel=(156, 154, 151), steel_d=(112, 110, 108),
           case=(106, 101, 95), gold=(212, 160, 62), bronze=(182, 142, 94), wrap=(202, 180, 138), wrap_d=(150, 126, 92), bag=(112, 89, 62),
           bag_l=(134, 108, 76), leather=(126, 62, 50), orange=(232, 148, 44), cream=(226, 220, 186), lamp=(240, 228, 196), red=(186, 40, 38),
           wood=(120, 92, 66), fender_in=(116, 48, 40), can=(170, 140, 96), navy=(66, 66, 82))
scene = bpy.data.scenes.get(NAME) or bpy.data.scenes.new(NAME); bpy.context.window.scene = scene
K = L.Kit(NAME, PAL)
R = -1                                                   # the right side, the one in the photo

def Q(px, py): return ((X0 - px) * S, (GROUND - py) * S)
def V(x, px, py): return Vector((x, *Q(px, py)))
def out(*pts): return [Q(*p) for p in pts]
def tube(part, pts, r, color, n=6): K.tube(part, [V(*p) for p in pts], r, color, n)
def turned(part, a, b, st, color, n=8, bore=None):
    """Lathe from a to b (x, px, py); stations are (0..1 along a-b, radius in metres)."""
    a, b = V(*a), V(*b); d = b - a
    K.lathe(part, [(t * d.length, r) for t, r in st], color, n, a, d, bore)
def side_slab(part, pts, x, t, color, bevel=.004): K.slab(part, out(*pts), color, t, bevel, origin=(x, 0, 0))

# ================= wheels: knobbly tyre, open rim, five spokes =================
def moto_wheel(part, px, py, r_px, w, rim_px, a0, blocks=20):
    c, r, q, n = V(0, px, py), r_px * S, rim_px * S, blocks
    K.hoop(part, c, [(-w * .55, q - .004), (-w, r - .052), (-w * .72, r - .024), (w * .72, r - .024), (w, r - .052), (w * .55, q - .004)], "tyre", n)
    K.hoop(part, c, [(-w * .62, q + .006), (-w * .62, q - .010), (-w * .40, q - .036), (w * .40, q - .036), (w * .62, q - .010), (w * .62, q + .006)], "rim", n)
    def at(x, rad, a): return c + Vector((x, -math.sin(a) * rad, math.cos(a) * rad))
    for side in (1, -1):                                 # two rows of blocks, half a step apart, wrapping over the shoulder
        for k in range(blocks):
            a = 2 * math.pi * (k + (.40 if side > 0 else .60)) / blocks; h = .36 * 2 * math.pi / blocks * .86
            prof = [(.06 * w, r - .028), (.06 * w, r), (.76 * w, r - .004), (1.05 * w, r - .044)]
            K.add(part, [at(side * x, rad, a + e) for e in (-h, h) for x, rad in prof],
                  [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], "knob")
    for k in range(5):
        a = math.radians(90 - (a0 + 72 * k)); u = Vector((0, -math.cos(a), math.sin(a))); u = Vector((0, -math.sin(a), math.cos(a)))
        K.slab(part, [(.03, -.030), (q - .028, -.017), (q - .028, .017), (.03, .030)], "rim", .042, .010, c, u, Vector((1, 0, 0)).cross(u))
    return c

REAR, FRONT = (236, 471), (917, 477)
c = moto_wheel("Wheel_r", *REAR, 150, .086, 106, 66)
K.lathe("Wheel_r", [(-.07, .04), (-.06, .088), (.055, .100), (.075, .092), (.095, .045)], "steel_d", 12, c, (R, 0, 0))      # drum hub
K.lathe("Wheel_r", [(.05, .05), (.085, .05), (.087, .075), (.095, .075)], "steel_d", 12, c, (1, 0, 0))                       # sprocket side
f = moto_wheel("Wheel_f", *FRONT, 144, .076, 101, 62)
K.lathe("Wheel_f", [(-.086, .045), (.086, .045)], "black", 8, f, (1, 0, 0))
for s in (1, -1):
    K.hoop("Wheel_f", f, [(s * .080, .168), (s * .087, .168), (s * .087, .116), (s * .080, .116)], "steel", 16)
    for k in range(5):                                   # carrier arms between hub and disc
        a = math.radians(72 * k + 20); u = Vector((0, math.sin(a), math.cos(a)))
        K.slab("Wheel_f", [(.02, -.022), (.126, -.012), (.126, .012), (.02, .022)], "navy", .010, .002, f + Vector((s * .084, 0, 0)), u, Vector((1, 0, 0)).cross(u))
        K.lathe("Wheel_f", [(0, .010), (.010, .010)], "steel_d", 4, f + u * .120 + Vector((s * .086, 0, 0)), (s, 0, 0))

# ================= frame =================
F = "Body"
for s in (1, -1):
    tube(F, [(s * .085, 520, 297), (s * .105, 372, 297), (s * .105, 335, 286), (s * .085, 256, 262)], .017, "frame")           # seat rail
    tube(F, [(s * .105, 318, 285), (s * .115, 345, 343), (s * .115, 470, 452), (s * .110, 492, 492), (s * .110, 540, 519), (s * .110, 668, 517),
             (s * .105, 692, 497), (s * .090, 724, 432), (s * .035, 786, 285)], .018, "frame")                                # strut, cradle, down tube
    tube(F, [(s * .085, 520, 300), (s * .100, 512, 372), (s * .110, 500, 430), (s * .110, 494, 480)], .020, "frame")
    tube(F, [(s * .115, 335, 428), (s * .115, 455, 458)], .012, "frame", 5); tube(F, [(s * .115, 346, 406), (s * .115, 380, 378)], .012, "frame", 5)
    side_slab(F, [(203, 468), (358, 455), (480, 456), (480, 486), (358, 487), (203, 498)], s * .125, .034, "black", .005)     # swing arm
    K.lathe(F, [(0, .017), (.020, .017)], "steel", 6, V(s * .138, 227, 482), (s, 0, 0))
    side_slab(F, [(232, 262), (236, 270), (312, 293), (330, 300), (330, 284), (300, 274)], s * .092, .014, "black", .003)     # drilled tail rails
    side_slab(F, [(312, 283), (350, 290), (346, 312), (330, 326), (316, 318)], s * .112, .022, "frame", .004)                 # shock mount plate
    # shock: gold top, coils, remote reservoir
    turned(F, (s * .150, 327, 306), (s * .150, 255, 448), [(0, .018), (.06, .024), (.20, .027), (.24, .030), (.27, .030)], "bronze", 8)
    turned(F, (s * .150, 327, 306), (s * .150, 255, 448), [(.26, .020)] + [(t, r) for k in range(5) for t, r in ((.30 + k * .125, .022), (.345 + k * .125, .036))] + [(.90, .024), (1, .020)], "black", 7)
    turned(F, (s * .150, 284, 300), (s * .150, 262, 349), [(0, .022), (.25, .026)], "bronze", 7); turned(F, (s * .150, 284, 300), (s * .150, 262, 349), [(.25, .023), (1, .023)], "black", 7)
    K.tube(F, [V(s * .150, 286, 306), V(s * .150, 318, 322)], .012, "bronze", 5)
    K.lathe(F, [(0, .020), (.012, .020)], "steel_d", 6, V(s * .172, 325, 310), (s, 0, 0))
    tube(F, [(s * .12, 492, 492), (s * .25, 492, 494)], .015, "black", 6)                                                     # foot pegs
tube(F, [(-.085, 256, 262), (.085, 256, 262)], .017, "frame"); tube(F, [(-.1, 668, 517), (.1, 668, 517)], .016, "frame"); tube(F, [(-.1, 540, 519), (.1, 540, 519)], .016, "frame")
K.paint(F, [(-Q(x, 0)[0], Q(0, y)[1]) for x, y in ((262, 464), (315, 459), (315, 488), (262, 493))], (-.2, 0, 0), "rust", d=(1, 0, 0), depth=.07)
side_slab(F, [(742, 212), (782, 214), (816, 296), (788, 300), (764, 332), (742, 305), (726, 268)], 0, .085, "black", .010)     # steering head plates
side_slab(F, [(766, 330), (790, 334), (793, 350), (782, 362), (766, 356)], R * .05, .07, "black", .006)
# tail rack with four wrapped pegs
K.slab(F, out((178, 233), (236, 244), (235, 249), (178, 239)), "frame", .36, .004)
for s in (1, -1): K.strap(F, [V(s * .075, *p) for p in ((198, 243), (205, 258), (236, 271))], (1, 0, 0), .020, .010, "steel")
for x, r in ((-.135, .027), (-.050, .027), (.030, .016), (.125, .030)):
    turned(F, (x, 212, 241), (x, 216, 212), [(0, r * .92), (.55, r * 1.06), (.9, r), (1, r * .75)], "wood", 6)

# ================= tank and seat =================
def tank_ring(px, top, bot, hw):
    T = [(0, 0), (.45, .03), (.82, .17), (1, .48), (.93, .78), (.66, 1)]; h = bot - top
    return [V(x * hw, px, top + t * h) for x, t in T] + [V(-x * hw, px, top + t * h) for x, t in T[:0:-1]]
K.loft(F, [tank_ring(*q) for q in ((507, 262, 286, .050), (520, 238, 289, .088), (550, 213, 290, .118), (596, 194, 290, .138), (648, 184, 290, .150),
                                   (702, 181, 288, .152), (730, 188, 270, .132), (745, 210, 242, .080))], "tank")
K.slab(F, out((512, 284), (512, 290), (692, 293), (712, 286), (738, 254), (733, 252), (706, 280), (690, 286)), "tank_d", .17, .004)  # seam
K.slab(F, out((638, 186), (642, 178), (690, 176), (692, 182)), "steel", .075, .006)                                                  # filler cap

TOP = [(256, 253), (266, 243), (282, 240), (305, 244), (330, 251), (355, 259), (385, 264), (420, 265), (455, 261), (505, 255)]
BOT = [(256, 259), (300, 272), (345, 287), (375, 292), (505, 292)]
def line(tab, x):
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return tab[-1][1]
def seat_ring(px, dent):
    t, b = line(TOP, px) + dent, line(BOT, px); hw = .100 + .030 * min(1, (px - 256) / 60) - .020 * max(0, (px - 420) / 85) - dent * .0011
    prof = [(0, -.06), (.55, 0), (.92, .28), (1, .68), (.90, 1)]
    return [V(x * hw, px, t + y * (b - t)) for x, y in prof] + [V(-x * hw, px, t + y * (b - t)) for x, y in prof[:0:-1]]
ribs = [258, 284, 312, 338, 362, 386, 410, 434, 458, 482, 505]; rings = [seat_ring(258, 3)]
for a, b in zip(ribs, ribs[1:]): rings += [seat_ring(a + 5, 0), seat_ring(b - 4, 0), seat_ring(b, 3.5)]
K.loft(F, rings, "seat")

side_slab(F, [(318, 288), (506, 294), (504, 384), (410, 400), (352, 330)], 0, .196, "black", .006)                             # battery box behind the bags
side_slab(F, [(262, 262), (330, 288), (326, 298), (258, 272)], 0, .15, "black", .004)                                        # under-tail pan

# ================= canvas bags =================
for s in (1, -1):
    side_slab(F, [(352, 306), (505, 306), (504, 394), (496, 412), (412, 412), (398, 384), (354, 332)], s * .135, .075, "bag", .012)
    side_slab(F, [(406, 342), (502, 342), (500, 402), (492, 410), (416, 408), (408, 396)], s * .172, .034, "bag_l", .008)
    side_slab(F, [(403, 338), (503, 338), (503, 360), (478, 364), (424, 362), (406, 352)], s * .180, .034, "bag", .006)
    side_slab(F, [(452, 349), (463, 349), (463, 384), (458, 394), (452, 384)], s * .198, .012, "leather", .002)
    for px in (362, 429, 494): side_slab(F, [(px - 4, 296), (px + 4, 296), (px + 4, 318), (px - 4, 318)], s * .172, .010, "steel_d", .002)

# ================= engine: cases, finned cylinders leaning forward, twin cam covers =================
side_slab(F, [(530, 418), (560, 396), (612, 392), (640, 412), (690, 420), (700, 470), (690, 508), (560, 513), (516, 496), (512, 450)], 0, .30, "black", .012)
def covers(s):
    A = (s, 0, 0)
    side_slab(F, [(620, 434), (637, 414), (676, 420), (686, 440), (686, 480), (672, 492), (620, 494)], s * .165, .050, "bronze", .010)
    K.lathe(F, [(0, .052), (.010, .052), (.018, .044)], "gold" if s > 0 else "bronze", 10, V(s * .188, 651, 456), A)
    for k in range(3): K.lathe(F, [(0, .008), (.024, .008)], "steel_d", 4, V(s * .186, 651 + 20 * math.sin(2.1 * k + 1), 456 - 20 * math.cos(2.1 * k + 1)), A)
covers(1); covers(R)
# right: clutch cover with its raised rib; left: sprocket cover, red alternator cover
K.lathe(F, [(0, .112), (.045, .112), (.062, .092)], "case", 12, V(-.145, 575, 460), (R, 0, 0))
side_slab(F, [(543, 428), (552, 422), (609, 496), (600, 502)], -.205, .014, "steel_d", .004)
side_slab(F, [(556, 420), (606, 428), (584, 456)], -.206, .010, "navy", .002)
for k in range(6): K.lathe(F, [(0, .009), (.014, .009)], "steel_d", 4, V(-.180, 575 + 46 * math.sin(k * 1.047 + .4), 460 - 46 * math.cos(k * 1.047 + .4)), (R, 0, 0))
side_slab(F, [(520, 440), (556, 424), (604, 432), (622, 462), (612, 498), (556, 506), (522, 492)], .170, .050, "case", .012)
K.lathe(F, [(0, .030), (.012, .026)], "steel", 8, V(.19, 548, 468), (1, 0, 0))
K.lathe(F, [(0, .062), (.045, .062), (.058, .050)], "redpart", 10, V(.150, 596, 416), (1, 0, 0))
K.lathe(F, [(0, .030), (.012, .026)], "rust", 8, V(.206, 596, 416), (1, 0, 0))
side_slab(F, [(588, 396), (600, 381), (616, 382), (623, 396), (621, 410), (612, 420), (600, 410), (584, 402)], -.150, .050, "redpart", .008)

T = math.radians(11); U, W = Vector((0, -math.cos(T), -math.sin(T))), Vector((0, -math.sin(T), math.cos(T))); B = V(0, 659, 421)
def stack(lo, hi, u0, u1, t, color, bevel=.004): K.slab(F, [(u0 * S, lo * S), (u0 * S, hi * S), (u1 * S, hi * S), (u1 * S, lo * S)], color, t, bevel, B, U, W)
stack(-4, 56, -22, 24, .32, "black")
for k in range(5): stack(4 + k * 9.5, 8.5 + k * 9.5, -32, 32, .37, "frame", .003)
stack(50, 84, -34, 36, .34, "steel_d")
for k in range(4): stack(53 + k * 8.5, 57.5 + k * 8.5, -44, 45, .385, "steel", .003)
for u in (-26, 24): K.slab(F, [((u + a) * S, b * S) for a, b in ((-20, 82), (-20, 104), (-11, 118), (12, 118), (20, 104), (20, 82))], "steel", .345, .014, B, U, W)
for s in (1, -1):
    for u in (-26, 24): K.lathe(F, [(0, .022), (.012, .022)], "steel_d", 8, B + U * u * S + W * 98 * S + Vector((s * .170, 0, 0)), (s, 0, 0))
    for v in (92, 108):                                  # wire guard round the cam covers
        K.tube(F, [B + U * a * S + W * v * S + Vector((s * x, 0, 0)) for a, x in ((-48, .15), (-46, .200), (48, .200), (50, .15))], .0045, "steel_d", 4)
    # carburettor with a polished trumpet
    turned(F, (s * .120, 630, 345), (s * .120, 534, 341), [(0, .030), (.28, .030), (.30, .026), (.72, .026), (.74, .040), (.90, .044), (1, .050)], "steel", 8, bore=(.036, .03, "black"))
    side_slab(F, [(566, 316), (594, 316), (597, 340), (592, 372), (572, 372), (564, 340)], s * .125, .060, "steel_d", .008)
    turned(F, (s * .045, 630, 345), (s * .045, 536, 341), [(0, .026), (.74, .026), (.76, .042), (1, .046)], "steel_d", 7)

# ================= exhaust: four wrapped pipes into a muffler on each side =================
WAY = [(718, 385), (734, 388), (747, 399), (753, 416), (751, 436), (743, 462), (733, 486), (720, 510), (700, 529), (676, 540), (640, 543), (600, 543), (562, 542)]
def pipe(x0, x1, r, dz=0):
    """Wound bandage: every turn starts a little wider than the last one ended."""
    P = [V(x0 + (x1 - x0) * max(0, (i - 5) / (len(WAY) - 6)), a, b + dz * min(1, i / 6)) for i, (a, b) in enumerate(WAY)]
    rings = []
    for i, (p, q) in enumerate(zip(P, P[1:])):
        for m, t, k in ((p, i, 1.07), (p.lerp(q, .84), i + .84, .97)):
            j = min(int(t + .5), len(P) - 1); d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized(); a = Vector((1, 0, 0)); a = (a - d * a.x).normalized(); b = d.cross(a)
            rings.append([m + (a * math.cos(z) + b * math.sin(z)) * r * k for z in (2 * math.pi * h / 6 for h in range(6))])
    vs = K.loft(F, rings, "wrap"); bm = K.parts[F]
    for i in range(1, len(rings) - 1, 2):                # the short step between two turns
        band = set(vs[i * 6:(i + 2) * 6]); K._tint(bm, {f for v in vs[i * 6:i * 6 + 6] for f in v.link_faces if set(f.verts) <= band}, "wrap_d")
for s in (1, -1):
    pipe(s * .150, s * .135, .029); pipe(s * .055, s * .080, .027, 4)
    turned(F, (s * .150, 708, 381), (s * .150, 722, 387), [(0, .038), (1, .038)], "steel_d", 8)
    K.tube(F, [V(s * .135, 568, 542), V(s * .140, 530, 547), V(s * .150, 508, 540), V(s * .165, 490, 527)], [.024, .024, .025, .026], "steel", 8)
    turned(F, (s * .163, 494, 530), (s * .195, 418, 478), [(0, .030), (.06, .030), (.97, .050), (1, .050)], "steel", 8)
    turned(F, (s * .193, 424, 480), (s * .205, 361, 462), [(0, .050), (.04, .054), (.74, .054), (.75, .058), (.86, .050)], "can", 8)
    turned(F, (s * .2015, 378, 467), (s * .2055, 360.5, 461.8), [(0, .0585), (.06, .060), (.94, .060), (1, .056)], "steel", 8, bore=(.046, .02, "black"))

# ================= small parts that differ left and right =================
tube(F, [(-.165, 484, 448), (-.185, 486, 432), (-.200, 490, 400), (-.205, 491, 341)], .010, "steel", 6)                      # kick starter
tube(F, [(-.205, 486, 339), (-.205, 525, 331)], .014, "black", 6); K.lathe(F, [(0, .022), (.05, .020)], "steel_d", 7, V(-.15, 477, 437), (R, 0, 0))
side_slab(F, [(463, 457), (492, 428), (523, 438), (518, 475), (497, 473)], -.160, .014, "steel_d", .003)
side_slab(F, [(471, 457), (493, 435), (516, 442), (512, 469), (498, 467)], -.168, .006, "mesh", .001)
tube(F, [(-.125, 209, 470), (-.130, 211, 526)], .008, "steel_d", 5); tube(F, [(-.130, 196, 528), (-.135, 380, 490)], .005, "steel_d", 4)
tube(F, [(-.10, 250, 534), (-.11, 372, 494)], .010, "black", 5)
K.hoop(F, V(.100, *REAR), [(-.005, .098), (.005, .098), (.005, .076), (-.005, .076)], "steel_d", 16)                        # chain side
for a, b in (((236, 427), (530, 446)), ((236, 515), (530, 492))): K.strap(F, [V(.100, *a), V(.100, *b)], (1, 0, 0), .018, .018, "case")
K.strap(F, [V(.100, 236 - 45 * math.sin(a), 471 - 45 * math.cos(a)) for a in (0, .63, 1.26, 1.88, 2.51, 3.14)], (1, 0, 0), .018, .018, "case")
turned(F, (.165, 252, 410), (.165, 226, 406), [(0, .022), (.6, .028)], "black", 8); turned(F, (.165, 252, 410), (.165, 226, 406), [(.6, .030), (.9, .030), (1, .022)], "red", 8)
K.tube(F, [V(.11, 590, 520), V(.145, 592, 528), V(.235, 615, 576), V(.290, 630, 615)], .011, "black", 6)                     # side stand
K.slab(F, out((614, 614), (646, 614), (644, 620.5), (616, 620.5)), "black", .045, .004, origin=(.295, 0, 0))

# ================= steering: forks, clamps, lamp, bars. One object that turns about the steering axis =================
G = "Steering"
TOPF, AXLE = (786, 184), (919, 478)
def along(t): return (TOPF[0] + (AXLE[0] - TOPF[0]) * t, TOPF[1] + (AXLE[1] - TOPF[1]) * t)
axis = (V(0, *TOPF) - V(0, *AXLE)).normalized(); fwd = Vector((1, 0, 0)).cross(axis); fwd = fwd if fwd.y < 0 else -fwd
for s in (1, -1):
    x = s * .118
    turned(G, (x, *along(-.02)), (x, *along(.69)), [(0, .024), (.02, .028), (1, .028)], "gold", 8)
    for t in (.46, .62): turned(G, (x, *along(t)), (x, *along(t + .014)), [(0, .0315), (1, .0315)], "black", 8)
    turned(G, (x, *along(.67)), (x, *along(.69)), [(0, .0315), (1, .0315)], "black", 8)
    turned(G, (x, *along(.68)), (x, *along(.87)), [(0, .019), (1, .019)], "steel", 8)
    turned(G, (x, *along(.84)), (x, *along(1.05)), [(0, .025), (.2, .029), (1, .027)], "black", 8)
    K.lathe(G, [(0, .020), (.016, .020)], "steel", 7, V(s * .140, *FRONT), (s, 0, 0))
    side_slab(G, [(846, 452), (862, 446), (896, 444), (918, 464), (920, 486), (894, 500), (862, 503), (846, 496)], s * .112, .030, "black", .006)
    side_slab(G, [(848, 448), (874, 446), (876, 496), (850, 500)], s * .104, .062, "black", .008)
    for py in (466, 487): K.lathe(G, [(0, .018), (.012, .016)], "orange", 8, V(s * .133, 862, py), (s, 0, 0))
    K.tube(G, [V(s * .205, 760, 152), V(s * .185, 790, 178), V(s * .155, 822, 225), V(s * .150, 826, 300), V(s * .150, 862, 380), V(s * .13, 850, 450)], .006, "steel_d", 4)
def clamp(t, w, d, color, half): K.slab(G, [(-half, -d), (-half, d), (half, d), (half, -d)], color, w, .008, V(0, *along(t)), Vector((1, 0, 0)), fwd)
clamp(.005, .026, .034, "steel", .152); clamp(.405, .052, .038, "steel", .155)
K.tube(G, [V(0, *along(.0)) - fwd * .055, V(0, *along(.42)) - fwd * .055], .022, "black", 8)
K.slab(G, [(-.082, .02), (-.082, .262), (.082, .262), (.082, .02)], "steel_d", .010, .002, V(0, *along(.41)) + fwd * .022, Vector((1, 0, 0)), axis)      # perforated plate
K.slab(G, [(-.070, .032), (-.070, .168), (.070, .168), (.070, .032)], "mesh", .008, .001, V(0, *along(.41)) + fwd * .026, Vector((1, 0, 0)), axis)
K.slab(G, [(-.070, .182), (-.070, .250), (.070, .250), (.070, .182)], "black", .008, .001, V(0, *along(.41)) + fwd * .026, Vector((1, 0, 0)), axis)
# headlight, off centre to the bike's left, with a wire star
H, E = (.080, 824, 216), (.080, 870, 220)
turned(G, H, E, [(0, .022), (.22, .052), (.55, .070), (.84, .077), (.86, .082), (1, .082)], "black", 10)
turned(G, H, E, [(.98, .073), (1.10, .062)], "lamp", 10)
h0 = V(*E); hd = (V(*E) - V(*H)).normalized(); hu = Vector((1, 0, 0)).cross(hd).normalized()
for k in range(4):
    a = math.pi * k / 4; e = Vector((1, 0, 0)) * math.sin(a) + hu * math.cos(a)
    K.tube(G, [h0 - e * .080, h0 - e * .062 + hd * .026, h0 + e * .062 + hd * .026, h0 + e * .080], .0032, "black", 4)
tube(G, [(.080, 842, 246), (.070, 842, 272), (.05, 828, 292)], .014, "black", 6)
# short front mudguard: an arched beak
def beak(px, top, w, h): return [V(x * w, px, top + y * h) for x, y in ((-1, 1), (-.88, .42), (-.45, .06), (.45, .06), (.88, .42), (1, 1), (.80, .95), (.40, .42), (-.40, .42), (-.80, .95))]
K.loft(G, [beak(*q) for q in ((842, 280, .062, 20), (868, 272, .070, 22), (900, 270, .066, 18), (924, 273, .046, 11), (938, 278, .016, 4))], "rust_l")
K.recolor(G, "fender_in", lambda c, n: n.z < -.3 and 842 < X0 - c.y / S < 938 and 270 < GROUND - c.z / S < 303 and abs(c.x) < .062 and c.y < V(0, 846, 0).y)
# handlebar with brace, grips, levers, mirror (left) and brake reservoir (right)
K.tube(G, [V(x, *p) for x, p in ((-.39, (722, 148)), (-.235, (748, 146)), (-.185, (758, 150)), (-.09, (778, 168)), (.09, (778, 168)), (.185, (758, 150)), (.235, (748, 146)), (.39, (722, 148)))], .012, "steel_d", 6)
K.tube(G, [V(-.175, 760, 148), V(.175, 760, 148)], .007, "steel", 5)
for s in (1, -1):
    turned(G, (s * .255, 744.6, 146), (s * .39, 722, 148), [(0, .018), (.5, .021), (1, .019)], "grip", 8)
    turned(G, (s * .384, 723, 148), (s * .402, 720, 148), [(0, .022), (1, .020)], "black", 8)
    turned(G, (s * .200, 755, 147), (s * .258, 744, 146), [(0, .020), (.15, .026), (.85, .026), (1, .022)], "black", 7)
    K.tube(G, [V(s * .205, 764, 152), V(s * .27, 768, 154), V(s * .375, 748, 156)], [.010, .009, .007], "grip", 5)
    K.lathe(G, [(-.010, .009), (.010, .009)], "steel", 5, V(s * .382, 747, 156), (s, 0, 0))
    K.tube(G, [V(s * .055, *along(-.01)), V(s * .055, 776, 160)], .015, "black", 6)
K.tube(G, [V(.235, 750, 144), V(.262, 742, 138), V(.272, 734, 130)], .007, "black", 5)
m0 = V(.275, 733, 115); K.lathe(G, [(-.006, .032), (.004, .039), (.010, .039)], "black", 12, m0, (-.15, 1, .08)); K.lathe(G, [(.008, .034), (.0125, .033)], "steel", 12, m0, (-.15, 1, .08))
K.tube(G, [V(-.195, 766, 150), V(-.195, 780, 144), V(-.195, 781, 130)], .007, "black", 5)
K.lathe(G, [(0, .017), (.026, .022)], "cream", 8, V(-.195, 782, 131), (0, 0, 1)); K.lathe(G, [(0, .026), (.014, .025)], "black", 8, V(-.195, 782, 119), (0, 0, 1))

# ================= weathering: pale stains first, small dark cores inside them, thin runs downwards =================
PALE = [((534, 256), (548, 248), (566, 252), (570, 264), (552, 272), (537, 268)), ((566, 262), (588, 258), (604, 268), (592, 279), (570, 276)),
        ((588, 200), (606, 194), (622, 199), (618, 209), (597, 213)), ((640, 248), (662, 238), (684, 240), (690, 254), (668, 264), (646, 262)),
        ((682, 236), (706, 230), (716, 242), (706, 256), (688, 254)), ((668, 202), (684, 194), (700, 198), (694, 210), (676, 212))]
CORE = [((548, 256), (560, 254), (562, 263), (551, 266)), ((656, 247), (674, 244), (680, 252), (664, 258)), ((692, 239), (705, 237), (707, 246), (695, 249))]
RUNS = [(606, 204, 5, 62), (616, 204, 3, 34), (655, 188, 4, 44), (580, 206, 3, 30), (684, 206, 4, 30), (630, 192, 3, 40)]
for s in (1, -1):
    def stain(poly, color): K.paint(F, [(s * Q(x, 0)[0], Q(0, y)[1]) for x, y in poly], (s * .25, 0, 0), color, d=(-s, 0, 0), depth=.22)
    for q in PALE: stain(q, "rust_l")
    for x, y, w, h in RUNS: stain(((x, y), (x + w, y), (x + w * .7, y + h), (x + w * .3, y + h)), "rust_l")
    for q in CORE: stain(q, "rust")
tank_px = lambda c: 505 < X0 - c.y / S < 748 and 225 < GROUND - c.z / S < 291 and abs(c.x) < .16
K.recolor(F, "tank_d", lambda c, n: tank_px(c) and n.z < -.35 and c.z > Q(0, 291)[1])

piv = {"Wheel_r": V(0, *REAR), "Wheel_f": V(0, *FRONT), G: (V(0, *along(.1)) - fwd * .055, axis)}
print(K.build(scene, pivots=piv, glow=("lamp", "red"), parents={"Wheel_f": G}, cull=True))
L.setup_stage(scene, 1.2)
L.audit(NAME, 12000)
