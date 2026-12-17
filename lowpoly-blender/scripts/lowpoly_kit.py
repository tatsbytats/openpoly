"""Low-poly modelling helpers for Blender (bpy). Front is -Y, up is +Z, metres.

Every primitive is a closed shell made from explicit points, coloured through one
corner colour attribute ("Col") so the whole model shares a single material.
"""
import bpy, bmesh, math, random, re
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform, convex_hull_2d
from mathutils import Vector, Matrix


class Kit:
    def __init__(self, name, palette, seed=7):
        self.name, self.pal = name, palette
        self.parts = {}                       # object name -> bmesh
        self.rng = random.Random(seed)

    def _rgba(self, color):
        """Palette entry -> 0..1 RGBA. A fourth number is opacity in percent, for clear parts."""
        c = self.pal[color]
        return [v / 255 for v in c[:3]] + [c[3] / 100 if len(c) > 3 else 1]

    # ---------- storage ----------
    def _bm(self, part):
        if part not in self.parts:
            bm = bmesh.new()
            bm.loops.layers.color.new("Col")
            self.parts[part] = bm
        return self.parts[part]

    def add(self, part, verts, faces, color, vary=0.0):
        """Add a closed shell. Leave vary at 0: per-face jitter exposes the triangulation."""
        bm = self._bm(part)
        lay = bm.loops.layers.color["Col"]
        vs = [bm.verts.new(Vector(v)) for v in verts]
        fs = []
        for f in faces:
            idx = [i for k, i in enumerate(f) if i != f[k - 1]]
            if len(set(idx)) >= 3:
                fs.append(bm.faces.new([vs[i] for i in idx]))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        # recalc can settle on "all inward" for lumpy shells: a closed shell must enclose positive volume
        vol = 0
        for f in fs:
            c = [l.vert.co for l in f.loops]
            vol += sum(c[0].dot(c[i].cross(c[i + 1])) for i in range(1, len(c) - 1))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=fs)
        # Colour whole panels before splitting, so flat quads never show their diagonal.
        base = self.pal[color]
        for f in fs:
            f.material_index = list(self.pal).index(color)
            k = 1 + self.rng.uniform(-vary, vary)
            c = [min(1, v * k) for v in self._rgba(color)[:3]] + [self._rgba(color)[3]]
            for l in f.loops:
                l[lay] = c
        # Split bent quads now: each triangle then gets its own crisp facet.
        bmesh.ops.triangulate(bm, faces=fs, quad_method='BEAUTY', ngon_method='BEAUTY')
        return vs

    def hit(self, part, origin, direction=(0, 1, 0)):
        """Cast a ray at an already built part -> (point, outward normal).
        Use it to seat pockets, buttons and badges instead of guessing depths."""
        bm = self.parts[part]; bm.normal_update()
        d = Vector(direction).normalized()
        p, n, _, _ = BVHTree.FromBMesh(bm).ray_cast(Vector(origin), d)
        if p is None: raise ValueError(f"ray from {tuple(origin)} misses {part}")
        return p, (n if n.dot(d) < 0 else -n)

    # ---------- primitives ----------
    def loft(self, part, rings, color, caps=(True, True), wrap=False, vary=0.0):
        """Skin between equal-length closed rings. wrap=True closes last->first (hoops)."""
        n = len(rings[0])
        verts = [p for r in rings for p in r]
        faces = []
        m = len(rings)
        for i in range(m if wrap else m - 1):
            a, b = i * n, ((i + 1) % m) * n
            for j in range(n):
                k = (j + 1) % n
                faces.append((a + j, a + k, b + k, b + j))
        if not wrap:
            if caps[0]: faces.append(tuple(range(n)))
            if caps[1]: faces.append(tuple(range((m - 1) * n, m * n)))
        return self.add(part, verts, faces, color, vary)

    def plate(self, part, outline, origin, color, n=(0, -1, 0), up=(0, 0, 1),
              t=0.01, bevel=0.003, vary=0.0):
        """Chamfered slab: 2D outline (u, v) extruded by t along n from origin.
        If n is tilted up/down, put the real height in origin and keep v local (near 0):
        the slab pivots about origin, so an absolute v swings it far off the surface."""
        n = Vector(n).normalized()
        up = Vector(up); up = (up - n * up.dot(n)).normalized()
        u = up.cross(n)
        o = Vector(origin)
        us, vs_ = [p[0] for p in outline], [p[1] for p in outline]
        cu, cv = (min(us) + max(us)) / 2, (min(vs_) + max(vs_)) / 2
        hu, hv = (max(us) - min(us)) / 2, (max(vs_) - min(vs_)) / 2
        su, sv = max(.1, 1 - bevel / hu), max(.1, 1 - bevel / hv)
        def ring(d, inset):
            return [o + u * (cu + (a - cu) * (su if inset else 1))
                      + up * (cv + (b - cv) * (sv if inset else 1)) + n * d for a, b in outline]
        self.loft(part, [ring(0, 0), ring(t - bevel, 0), ring(t, 1)], color, vary=vary)

    def slab(self, part, outline, color, t, bevel=.005, origin=(0, 0, 0), u=(0, 1, 0), v=(0, 0, 1)):
        """Side profile given thickness, chamfered on both faces: gun bodies, blades, guards, planks.
        outline = [(u, v), ...] may be concave. The slab is centred on origin, t thick in total.
        Unlike plate() the bevel is mitred, so it keeps one width round every corner.
        t may be a function of (u, v): a car cabin that narrows towards the roof, a bonnet towards the nose.
        Keep that function linear, otherwise the side stops being one flat plane."""
        u, v, o = Vector(u).normalized(), Vector(v).normalized(), Vector(origin); n = u.cross(v)
        pts = [Vector(p) for p in outline]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts.reverse()
        inner = []
        for i, p in enumerate(pts):
            a, b = (p - pts[i - 1]).normalized(), (pts[(i + 1) % len(pts)] - p).normalized()
            na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); m = na + nb
            inner.append(p + m * (bevel / max(.35, 1 + na.dot(nb))))
        T = t if callable(t) else (lambda *_: t)
        def ring(q, side, drop):
            w = [T(a.x, a.y) for a in q]
            return [o + u * a.x + v * a.y + n * side * (x / 2 - min(drop, x * .45)) for a, x in zip(q, w)]
        self.loft(part, [ring(inner, -1, 0), ring(pts, -1, bevel), ring(pts, 1, bevel), ring(inner, 1, 0)], color)

    def lathe(self, part, stations, color, n=8, origin=(0, 0, 0), axis=(0, -1, 0), bore=None):
        """Turned part: barrels, tanks, nozzles, handles, gems. stations = [(distance, radius), ...].
        A flat facet faces up. radius may be (across, up) for an oval.
        bore = (radius, depth, color) sinks a hole into the far end."""
        d = Vector(axis).normalized(); o = Vector(origin)
        up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, -1, 0))
        up = (up - d * up.dot(d)).normalized(); side = up.cross(d)
        def ring(s, r):
            a, b = r if isinstance(r, (list, tuple)) else (r, r)
            k = [2 * math.pi * (i + .5) / n for i in range(n)]
            return [o + d * s + side * a * math.sin(x) + up * b * math.cos(x) for x in k]
        rings = [ring(*q) for q in stations]
        if bore:
            r, depth, c = bore; e = stations[-1][0]
            rings += [ring(e, r), ring(e - depth, r)]
            self.loft(part, [ring(e - depth - .001, r * 1.02), ring(e - depth + .001, r * 1.02)], c)
        self.loft(part, rings, color)

    def relief(self, part, levels, links, color, colors=None, cap=False, origin=(0, 0, 0), u=(0, 0, 1), v=(1, 0, 0)):
        """Two-sided form that rises from an outline to a ridge or a raised face: blades, guards, pommels, emblems.
        levels = [outline, ..., ridge], each a list of (u, v, height from the middle plane).
        links[k][i] = which point of level k+1 the i-th point of level k climbs to; several may share one.
        colors = one colour per step between levels (None keeps color). cap=True closes the last level as a flat face."""
        u, v, o = Vector(u), Vector(v), Vector(origin); n = u.cross(v)
        base, verts = [], []
        for pts in levels:
            base.append(len(verts) // 2)
            for a, b, h in pts: verts += [o + u * a + v * b + n * h, o + u * a + v * b - n * h]
        idx = lambda k, i, side: 2 * (base[k] + i) + side
        m = len(levels[0]); faces = [(idx(0, i, 0), idx(0, (i + 1) % m, 0), idx(0, (i + 1) % m, 1), idx(0, i, 1)) for i in range(m)]
        for side in (0, 1):
            for k, link in enumerate(links):
                q = len(levels[k])
                for i in range(q):
                    j = (i + 1) % q
                    faces.append((idx(k, i, side), idx(k, j, side), idx(k + 1, link[j], side), idx(k + 1, link[i], side)))
            if cap: faces.append(tuple(idx(len(levels) - 1, i, side) for i in range(len(levels[-1]))))
        vs = self.add(part, verts, faces, color)
        for k, c in enumerate(colors or []):
            if not c: continue
            lo = {vs[idx(k, i, s)] for i in range(len(levels[k])) for s in (0, 1)}
            hi = {vs[idx(k + 1, i, s)] for i in range(len(levels[k + 1])) for s in (0, 1)}
            self._tint(self.parts[part], [f for f in self.parts[part].faces if set(f.verts) <= lo | hi and set(f.verts) & hi and set(f.verts) & lo], c)

    def wheel(self, part, center, radius, width, tyre, rim, dark, side=1, n=12, nuts=5, rim_r=.56, dish=.30):
        """Wheel with its axle along X. side = +1 when the outer face looks to +X.
        Chunky tyre with chamfered shoulders, a pale rim sunk into it, a dark dish, hub and nuts."""
        o = Vector(center); a = (side, 0, 0); w, r = width / 2, radius; q = r * rim_r
        e, d = w * .80, width * dish                       # lip of the rim, depth of the dish
        self.lathe(part, [(-w * .72, q), (-w, r * .86), (-w * .68, r), (w * .68, r), (w, r * .86), (e, q), (e - d - .05 * r, q * .95)],
                   tyre, n, o, a)                          # ends behind the dish, or its cap would hide the hub
        self.lathe(part, [(e - d - .03 * r, q * .90), (e - .02 * r, q * 1.03), (e + .05 * r, q), (e + .05 * r, q * .86), (e - d * .6, q * .78), (e - d, q * .42)], rim, n, o, a)
        self.lathe(part, [(e - d - .02 * r, q * .42), (e - d + .10 * r, q * .34), (e - d + .13 * r, q * .22)], dark, 6, o, a)
        for k in range(nuts):
            x = 2 * math.pi * (k + .5) / nuts
            c = o + Vector((0, math.sin(x), math.cos(x))) * q * .60
            self.lathe(part, [(e - d * .95, q * .085), (e - d * .62, q * .085)], dark, 4, c, a)

    def hoop(self, part, center, profile, color, n=16, axis=(1, 0, 0), phase=.5):
        """Open ring you can look through: tyre, spoked rim, brake disc, bezel. profile = closed outline [(along axis, radius), ...]."""
        d = Vector(axis).normalized(); o = Vector(center); up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, -1, 0))
        up = (up - d * up.dot(d)).normalized(); side = up.cross(d); k = [2 * math.pi * (i + phase) / n for i in range(n)]
        self.loft(part, [[o + d * s + (side * math.sin(x) + up * math.cos(x)) * r for x in k] for s, r in profile], color, wrap=True)

    def mirror(self, part, pred=None):
        """Copy the part's shells to the other side of x = 0. Model the right half once, then call this last.
        pred(centre of shell) -> bool picks shells, so pieces lying across the middle are not doubled."""
        bm = self.parts[part]; lay = bm.loops.layers.color["Col"]; seen, todo = set(), []
        for f in bm.faces:
            if f in seen: continue
            stack, grp = [f], []; seen.add(f)
            while stack:
                x = stack.pop(); grp.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y not in seen: seen.add(y); stack.append(y)
            vs = {v for x in grp for v in x.verts}; c = sum((v.co for v in vs), Vector()) / len(vs)
            if (pred(c) if pred else min(v.co.x for v in vs) > 1e-4): todo += grp
        new = {}
        for v in {v for f in todo for v in f.verts}: new[v] = bm.verts.new((-v.co.x, v.co.y, v.co.z))
        for f in todo:
            ls = list(f.loops)[::-1]; g = bm.faces.new([new[l.vert] for l in ls]); g.material_index = f.material_index
            for l, m in zip(g.loops, ls): l[lay] = m[lay]

    def wrap(self, part, center, r, width, color, tilt=0.0, axis=(0, 0, 1), n=8, t=.004):
        """Raised band round a grip or shaft. tilt = how far it climbs along the axis per metre towards +X (seen from the front)."""
        d = Vector(axis).normalized(); o = Vector(center)
        up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, -1, 0))
        up = (up - d * up.dot(d)).normalized(); side = d.cross(up)
        rx, ry = r if isinstance(r, (list, tuple)) else (r, r); c = min(t, width * .25)
        def ring(s, e):
            return [o + side * (rx + e) * math.sin(k) + up * (ry + e) * math.cos(k) + d * (s + tilt * (rx + e) * math.sin(k))
                    for k in (2 * math.pi * (i + .5) / n for i in range(n))]
        self.loft(part, [ring(-width / 2, -.002), ring(-width / 2, t - c * .6), ring(-width / 2 + c, t), ring(width / 2 - c, t),
                         ring(width / 2, t - c * .6), ring(width / 2, -.002)], color)

    def strap(self, part, path, side, width, t, color, vary=0.0):
        """Flat band following path; side = width direction."""
        path = [Vector(p) for p in path]; side = Vector(side).normalized()
        rings = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            nrm = side.cross(d).normalized()
            w = width[i] if isinstance(width, (list, tuple)) else width
            a, b = side * w / 2, nrm * t / 2
            rings.append([p - a - b, p + a - b, p + a + b, p - a + b])
        self.loft(part, rings, color, vary=vary)

    def lash(self, part, over, a, b, width, t, color, hook=.025, up=(0, 0, 1), slack=.004):
        """Strap pulled tight over a load, from anchor a to anchor b, with a small hook under each anchor.
        Finds its own path: it slices the `over` parts along the strap and follows the convex outline, so it
        bends only at the corners it touches and spans the gaps, like a real strap. Call it after the load is placed.
        Anchors are the rack bars or rails. slack = corners shallower than this are skipped."""
        a, b = Vector(a), Vector(b); s = (b - a).normalized()
        h = Vector(up); h = (h - s * h.dot(s)).normalized(); side = s.cross(h); L = (b - a).length; P = [(0.0, 0.0), (L, 0.0)]
        for name in ([over] if isinstance(over, str) else over):
            for e in self.parts[name].edges:
                q0, q1 = (v.co - a for v in e.verts); d0, d1 = q0.dot(side), q1.dot(side)
                lo, hi = (0, 1)
                if abs(d1 - d0) < 1e-9:
                    if abs(d0) > width / 2: continue
                else:
                    x, y = sorted(((-width / 2 - d0) / (d1 - d0), (width / 2 - d0) / (d1 - d0))); lo, hi = max(0, x), min(1, y)
                    if lo > hi: continue
                P += [(q.dot(s), q.dot(h)) for q in (q0.lerp(q1, lo), q0.lerp(q1, hi)) if q.dot(h) > .002]
        pts = [Vector(P[i]) for i in convex_hull_2d(P)]           # counter-clockwise; walk from b over the top to a
        i = min(range(len(pts)), key=lambda k: (pts[k] - Vector((L, 0))).length); pts = pts[i:] + pts[:i]
        j = min(range(len(pts)), key=lambda k: pts[k].length); pts = pts[:j + 1]
        if len(pts) < 3: raise ValueError("lash: nothing of the load lies above the line between the anchors")
        def off(k):
            d = pts[k + 1] - pts[k - 1]; return abs(d.x * (pts[k] - pts[k - 1]).y - d.y * (pts[k] - pts[k - 1]).x) / d.length
        while len(pts) > 3:
            k = min(range(1, len(pts) - 1), key=off)
            if off(k) > slack: break
            del pts[k]
        if hook: pts = [Vector((L - hook, -hook * .5))] + pts + [Vector((hook, -hook * .5))]
        rings = []
        for k, q in enumerate(pts):                               # mitred, so the strap keeps its thickness round corners
            e = [(y - x).normalized() for x, y in zip(pts[max(0, k - 1):k + 1], pts[k:k + 2])] if 0 < k < len(pts) - 1 else \
                [(pts[1] - pts[0]).normalized() if k == 0 else (pts[-1] - pts[-2]).normalized()]
            N = [Vector((d.y, -d.x)) for d in e]; m = sum(N, Vector((0, 0)))
            m = m / max(.5, 1 + N[0].dot(N[-1])) if len(N) == 2 else m
            c = [q - m * .002, q + m * t]
            rings.append([a + s * x.x + h * x.y + side * w for x, w in ((c[0], -width / 2), (c[0], width / 2), (c[1], width / 2), (c[1], -width / 2))])
        self.loft(part, rings, color)

    def stamp(self, src, part, at=(0, 0, 0), yaw=0.0, scale=1.0, tilt=0.0):
        """Copy everything in part `src` into `part`, turned yaw degrees about Z (after tilt about X) and moved to `at`.
        Model a crate, latch or wheel once around the origin, stamp it often, then `drop(src)`."""
        M = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Scale(scale, 4)
        a, b = self._bm(src), self._bm(part); la, lb = a.loops.layers.color["Col"], b.loops.layers.color["Col"]
        new = {v: b.verts.new(M @ v.co) for v in a.verts}
        for f in a.faces[:]:
            g = b.faces.new([new[l.vert] for l in f.loops]); g.material_index = f.material_index
            for l, m in zip(g.loops, f.loops): l[lb] = m[la]

    def drop(self, *parts):
        """Forget helper parts that were only stamped from."""
        for p in parts: self.parts.pop(p).free()

    def tube(self, part, path, r, color, n=5):
        path = [Vector(p) for p in path]
        rings = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized() if i == 0 else (a - d * a.dot(d)).normalized()
            b = d.cross(a)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * rr
                          for k in range(n)])
        self.loft(part, rings, color)

    def text(self, part, body, origin, size, color, depth=0.002):
        cu = bpy.data.curves.new("tmp", 'FONT')
        cu.body, cu.size, cu.extrude = body, size, depth / 2
        cu.align_x, cu.align_y, cu.resolution_u = 'CENTER', 'CENTER', 3
        ob = bpy.data.objects.new("tmp", cu)
        me = bpy.data.meshes.new_from_object(ob)
        rot = Matrix.Rotation(math.radians(90), 3, 'X')
        self.add(part, [rot @ v.co + Vector(origin) for v in me.vertices],
                 [tuple(p.vertices) for p in me.polygons], color)
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)

    # ---------- surface colour: cut shapes into the mesh, no texture needed ----------
    def _tint(self, bm, faces, color):
        lay = bm.loops.layers.color["Col"]
        c = self._rgba(color)
        k = list(self.pal).index(color)
        for f in faces:
            f.material_index = k              # temporary colour id, see _merge_slivers
            for l in f.loops: l[lay] = c

    def _merge_slivers(self, bm, glow=()):
        """Cuts slice far past the shape they draw. Rejoin flat neighbours of equal colour,
        otherwise a few dozen splats multiply the triangle count tenfold."""
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.6), verts=bm.verts[:], edges=bm.edges[:], delimit={'MATERIAL'})
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        for f in bm.faces: f.material_index = 1 if f.material_index in glow else 0      # slot 1 = glowing

    def _cull(self, bm):
        """Delete faces buried completely inside another closed shell of the same part: nobody can ever see them."""
        seen, shells = set(), []
        for f in bm.faces:
            if f in seen: continue
            stack, grp = [f], []; seen.add(f)
            while stack:
                x = stack.pop(); grp.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y not in seen: seen.add(y); stack.append(y)
            if not all(len(e.link_faces) == 2 for x in grp for e in x.edges): shells.append((grp, None, None, None)); continue
            vs = list({v for x in grp for v in x.verts}); ix = {v: i for i, v in enumerate(vs)}; P = [v.co.copy() for v in vs]
            shells.append((grp, BVHTree.FromPolygons(P, [[ix[v] for v in x.verts] for x in grp]), [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]))
        def inside(q, tree, lo, hi):
            if any(not lo[i] < q[i] < hi[i] for i in range(3)): return False
            near = tree.find_nearest(q)
            if near[3] < 2e-4: return False
            votes = 0
            for d in (Vector((.91, .31, .27)), Vector((-.23, .87, -.43)), Vector((.37, -.29, .88))):      # odd number of hits = inside; three rays outvote a grazing one
                n, o = 0, q.copy(); d = d.normalized()
                while n < 60:
                    h = tree.ray_cast(o, d)
                    if h[0] is None: break
                    n += 1; o = h[0] + d * 1e-5
                votes += n % 2
            return votes >= 2
        dead = []
        for grp, *_ in shells:
            for f in grp:
                c = [v.co for v in f.verts]; m = f.calc_center_median()
                pts = [m] + [v.copy() for v in c] + [(a + b) / 2 for a, b in zip(c, c[1:] + c[:1])] + [(a + m) / 2 for a in c]
                if any(g is not grp and tree and all(inside(q, tree, lo, hi) for q in pts) for g, tree, lo, hi in shells): dead.append(f)
        bmesh.ops.delete(bm, geom=dead, context='FACES')

    def recolor(self, part, color, pred):
        bm = self.parts[part]; bm.normal_update()
        self._tint(bm, [f for f in bm.faces if pred(f.calc_center_median(), f.normal)], color)

    def _split(self, bm, faces, co, no):
        """Slice faces by a plane -> the pieces on the +normal side."""
        if not faces: return []
        geom = list({v for f in faces for v in f.verts} | {e for f in faces for e in f.edges}) + faces
        r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=no)
        return [f for f in r["geom"] if isinstance(f, bmesh.types.BMFace) and (f.calc_center_median() - co).dot(no) > 0]

    def paint(self, part, shape, at, color, d=(0, 1, 0), up=(0, 0, 1), depth=.08):
        """Project a convex 2D shape along d onto the part near `at` and recolour what it covers.
        Only faces looking back at d and within `depth` of `at` are cut. Returns the faces."""
        bm = self.parts[part]; bm.normal_update()
        d = Vector(d).normalized(); up = Vector(up); up = (up - d * up.dot(d)).normalized()
        u = up.cross(-d); at = Vector(at)
        shape = [Vector(q) for q in shape]; shape = [shape[i] for i in convex_hull_2d(shape)]
        mid = sum(shape, Vector((0, 0))) / len(shape); rad = max((q - mid).length for q in shape)
        c3 = at + u * mid.x + up * mid.y
        faces = []
        for f in bm.faces:
            if f.normal.dot(d) > -.05: continue
            rel = [v.co - c3 for v in f.verts]
            if min(abs(r.dot(d)) for r in rel) > depth: continue
            if min(r.dot(u) for r in rel) > rad or max(r.dot(u) for r in rel) < -rad: continue
            if min(r.dot(up) for r in rel) > rad or max(r.dot(up) for r in rel) < -rad: continue
            faces.append(f)
        for a, b in zip(shape, shape[1:] + shape[:1]):
            e = b - a
            if e.length < 1e-6: continue
            nn = Vector((-e.y, e.x)).normalized()
            if nn.dot(mid - a) < 0: nn = -nn
            faces = self._split(bm, faces, at + u * a.x + up * a.y, u * nn.x + up * nn.y)
        self._tint(bm, faces, color)
        return faces

    def bands(self, part, cuts, color, axis=(0, 0, 1)):
        """Recolour slabs [(lo, hi), ...] measured along axis: stripes, hoops, waistbands."""
        bm = self.parts[part]; ax = Vector(axis).normalized()
        for lo, hi in cuts:
            f = self._split(bm, list(bm.faces), ax * lo, ax)
            self._tint(bm, self._split(bm, f, ax * hi, -ax), color)

    def sink(self, part, faces, offset, color):
        """Push painted faces inwards to make a real hole (mouth, socket)."""
        bm = self.parts[part]
        r = bmesh.ops.extrude_face_region(bm, geom=faces)
        bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=Vector(offset))
        floor = [f for f in r["geom"] if isinstance(f, bmesh.types.BMFace)]
        self._tint(bm, floor, color)
        lowered = {v for f in floor for v in f.verts}
        self._tint(bm, {f for v in lowered for f in v.link_faces}, color)
        old = [f for f in faces if f.is_valid]
        if old: bmesh.ops.delete(bm, geom=old, context='FACES_ONLY')

    def splat(self, part, at, r, color, d=(0, 1, 0), spikes=5, drips=2, specks=2, drip_len=3.0):
        """Blood/mud hit: ragged blob + spikes + downward drips + loose specks."""
        R = self.rng.uniform; d = Vector(d).normalized()
        try: at, _ = self.hit(part, Vector(at) - d * .5, d)
        except ValueError: return
        self.paint(part, [(r * R(.6, 1) * math.cos(a), r * R(.6, 1) * math.sin(a)) for a in [math.tau * i / 7 for i in range(7)]], at, color, d)
        lean = R(0, math.pi)     # tongues share one direction: flung liquid, not a cartoon star
        for _ in range(spikes):
            a = lean + R(-.5, .5) + math.pi * self.rng.randint(0, 1); c, q = math.cos(a), math.sin(a); L, w = r * R(1.2, 1.9), r * R(.28, .5)
            self.paint(part, [(c * r * .4 - q * w, q * r * .4 + c * w), (c * r * .4 + q * w, q * r * .4 - c * w), (c * L, q * L)], at, color, d)
        for _ in range(drips):
            x, w, L = R(-.6, .6) * r, r * R(.12, .22), r * R(.5, 1) * drip_len
            self.paint(part, [(x - w, 0), (x + w, 0), (x + w * .8, -L), (x, -L - w), (x - w * .8, -L)], at, color, d)
        for _ in range(specks):
            a, k, w = R(0, math.tau), r * R(1.8, 2.8), r * R(.1, .22); x, y = k * math.cos(a), k * math.sin(a)
            self.paint(part, [(x - w, y), (x, y - w * 1.5), (x + w, y), (x, y + w)], at, color, d)

    def add_body(self, part, body, swatches, default, keep, tol=.008):
        """Bring the posed base body in as an editable part, so skin can be painted too.
        keep(face_centre, dominant_bone) drops what clothing hides."""
        body.hide_set(False); bpy.context.view_layer.update()
        bm = self._bm(part); lay = bm.loops.layers.color["Col"]
        dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); em = ev.to_mesh()
        vs = [bm.verts.new(ev.matrix_world @ v.co) for v in em.vertices]; ev.to_mesh_clear()
        names = {g.index: g.name for g in body.vertex_groups}
        dom = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices]
        uv = body.data.uv_layers[0].data; fs, drop = [], []
        for p in body.data.polygons:
            f = bm.faces.new([vs[i] for i in p.vertices]); fs.append(f)
            t = uv[p.loop_start].uv
            cn = next((c for k, c in swatches.items() if abs(t.x - k[0]) < tol and abs(t.y - k[1]) < tol), default)
            f.material_index = list(self.pal).index(cn)
            for l in f.loops: l[lay] = [x / 255 for x in self.pal[cn]] + [1]
            c = f.calc_center_median()
            if not any(keep(c, dom[i]) for i in p.vertices): drop.append(f)
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        bmesh.ops.delete(bm, geom=drop, context='FACES')

    # ---------- output ----------
    def build(self, scene, rig=None, body=None, regions=None, pivots=None, clear=(), glow=(), parents=None, cull=False):
        """Replace this kit's collection in `scene` only. Never touches other data."""
        cname = self.name
        if body: body.hide_set(False); bpy.context.view_layer.update()
        col = bpy.data.collections.get(cname)
        if col:
            for o in list(col.objects):
                d = o.data
                bpy.data.objects.remove(o)
                if d and d.users == 0: bpy.data.meshes.remove(d)
        else:
            col = bpy.data.collections.new(cname)
        if cname not in scene.collection.children:
            scene.collection.children.link(col)
        mat = bpy.data.materials.get(cname + "_Mat") or bpy.data.materials.new(cname + "_Mat")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        att = next((x for x in nt.nodes if x.type == "VERTEX_COLOR"), None) \
            or nt.nodes.new("ShaderNodeVertexColor")
        att.layer_name = "Col"
        nt.links.new(att.outputs[0], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        light = self._glow_material(cname + "_Glow") if glow else None
        ids = {list(self.pal).index(c) for c in glow}
        if clear: glass = self._clear_material(cname + "_Clear")
        root = bpy.data.objects.new(cname + "_Root", None)
        col.objects.link(root)
        root["palette"] = {k: list(v[:3]) for k, v in self.pal.items()}      # variant() looks colours up here
        tris = {}
        for part, bm in self.parts.items():
            self._merge_slivers(bm, ids)
            if cull and part not in clear: self._cull(bm)      # for models made of many overlapping shells
            me = bpy.data.meshes.new(f"{cname}_{part}")
            bm.to_mesh(me); bm.free()
            me.materials.append(glass if part in clear else mat)
            if any(p.material_index for p in me.polygons): me.materials.append(light)
            for p in me.polygons: p.use_smooth = False
            ob = bpy.data.objects.new(f"{cname}_{part}", me)
            ob.parent = root
            col.objects.link(ob)
            tris[part] = len(me.polygons)
            if pivots and part in pivots:         # moving part: turn or slide about its own hinge
                q = pivots[part]; R = Matrix.Identity(4)
                if hasattr(q[0], "__len__"):      # (point, axis): the part's own Z lies along the axis it turns about
                    q, ax = q; R = Vector(ax).to_track_quat('Z', 'Y').to_matrix().to_4x4()
                M = Matrix.Translation(Vector(q)) @ R; me.transform(M.inverted()); ob.matrix_basis = M
            if rig: self._bind(ob, rig, body, (regions or {}).get(part, '.'))
        for kid, boss in (parents or {}).items():      # e.g. the front wheel follows the fork when it steers
            a, b = (bpy.data.objects[f"{cname}_{x}"] for x in (kid, boss))
            a.parent = b; a.matrix_parent_inverse = b.matrix_basis.inverted()
        self.parts = {}
        return tris

    def _glow_material(self, name):
        """Lamps, screens, lava: the corner colour also drives emission. A second material slot, only on those faces."""
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.use_nodes = True; nt = mat.node_tree
        bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        att = next((x for x in nt.nodes if x.type == "VERTEX_COLOR"), None) or nt.nodes.new("ShaderNodeVertexColor")
        att.layer_name = "Col"
        for k in ("Base Color", "Emission Color"): nt.links.new(att.outputs[0], bsdf.inputs[k])
        bsdf.inputs["Emission Strength"].default_value = .35      # more burns pale lamps out to white; bsdf.inputs["Roughness"].default_value = 1.0
        return mat

    def _clear_material(self, name):
        """Glass, plastic, water: colour and opacity both come from the corner colours.
        Back faces are culled, so a closed clear shell never shows its own far side."""
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.use_nodes = True; nt = mat.node_tree
        bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        att = next((x for x in nt.nodes if x.type == "VERTEX_COLOR"), None) or nt.nodes.new("ShaderNodeVertexColor")
        att.layer_name = "Col"
        nt.links.new(att.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(att.outputs[1], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = .3
        mat.use_backface_culling = True
        if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'   # smooth, and safe for a single skin
        return mat

    # ---------- rigging ----------
    def _bind(self, ob, rig, body, region):
        """Skin a mesh modelled around the *posed* body.
        "=Bone" -> rigid gear on one bone. Otherwise a regex of allowed bones: weights are
        read from the nearest body surface, so cloth bends with the skin underneath.
        Vertices are then pushed back through the inverse pose, so the mesh ends up
        in the rig's rest pose and the Armature modifier re-poses it exactly."""
        Aw = rig.matrix_world; Ai = Aw.inverted()
        skin = {b.name: Aw @ b.matrix @ b.bone.matrix_local.inverted() @ Ai for b in rig.pose.bones}
        me = ob.data
        if region[0] == "=":
            W = [{region[1:]: 1.0}] * len(me.vertices)
        else:
            dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); em = ev.to_mesh()
            P = [ev.matrix_world @ v.co for v in em.vertices]
            names = {g.index: g.name for g in body.vertex_groups}
            vw = [{names[g.group]: g.weight for g in v.groups if re.search(region, names[g.group])} for v in body.data.vertices]
            tri = [tuple(p.vertices) for p in body.data.polygons if all(vw[i] for i in p.vertices)]
            bvh = BVHTree.FromPolygons(P, tri); W = []
            for v in me.vertices:
                hit, _, fi, _ = bvh.find_nearest(v.co)
                a, b, c = tri[fi]
                k = barycentric_transform(hit, P[a], P[b], P[c], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
                w = {}
                for i, f in zip((a, b, c), k):
                    for n, x in vw[i].items(): w[n] = w.get(n, 0) + max(0, f) * x
                w = dict(sorted(w.items(), key=lambda t: -t[1])[:4]); s = sum(w.values()) or 1
                W.append({n: x / s for n, x in w.items()})
            ev.to_mesh_clear()
        for v, w in zip(me.vertices, W):
            M = Matrix.Diagonal((0, 0, 0, 0))
            for n, x in w.items():
                M = M + skin[n] * x
                (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], x, 'REPLACE')
            v.co = M.inverted() @ v.co
        ob.parent = rig; ob.matrix_parent_inverse = Ai
        ob.modifiers.new("Armature", 'ARMATURE').object = rig

    def dress_body(self, body, rig, swatches, default, keep, tol=.008):
        """Copy the base body, colour it by UV swatch, delete skin hidden under clothes.
        keep(centre_in_pose, dominant_bone) -> bool. The source body is only hidden."""
        name = self.name + "_Body_Skin"
        ob = body.copy(); ob.data = body.data.copy(); ob.name = ob.data.name = name
        bpy.data.collections[self.name].objects.link(ob)
        ob.hide_render = False; ob.hide_set(False)   # copies inherit the source's hidden flags
        dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); em = ev.to_mesh()
        P = [ev.matrix_world @ v.co for v in em.vertices]
        names = {g.index: g.name for g in body.vertex_groups}
        dom = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices]
        me = ob.data; uv = me.uv_layers[0].data
        col = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        drop = set()
        for p in me.polygons:
            p.use_smooth = False
            u = uv[p.loop_start].uv
            cn = next((c for k, c in swatches.items() if abs(u.x - k[0]) < tol and abs(u.y - k[1]) < tol), default)
            for l in p.loop_indices: col.data[l].color_srgb = [x / 255 for x in self.pal[cn]] + [1]
            c = sum((P[i] for i in p.vertices), Vector()) / len(p.vertices)
            if not any(keep(c, dom[i]) for i in p.vertices): drop.add(p.index)
        ev.to_mesh_clear()
        me.materials.clear(); me.materials.append(bpy.data.materials[self.name + "_Mat"])
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES')
        bm.to_mesh(me); bm.free()
        body.hide_set(True); body.hide_render = True


def rect(hw, v0, v1, c=0.0):
    """Rectangle outline in plate space, optionally with clipped corners."""
    if not c: return [(-hw, v0), (hw, v0), (hw, v1), (-hw, v1)]
    return [(-hw + c, v0), (hw - c, v0), (hw, v0 + c), (hw, v1 - c),
            (hw - c, v1), (-hw + c, v1), (-hw, v1 - c), (-hw, v0 + c)]


def mirror_ring(half):
    """Half ring from front-centre to back-centre (x>=0) -> full ring."""
    half = [Vector(p) for p in half]
    return half + [Vector((-p.x, p.y, p.z)) for p in reversed(half[1:-1])]


def oct_ring(cx, cy, z, hw, f, b=None, tilt=0.0):
    """8-sided limb ring: flat front/back/sides with chamfered corners.
    tilt drops the outer side (slanted cuffs/hems)."""
    b = f if b is None else b
    pts = [(-.5, -1), (.5, -1), (1, -.45), (1, .45), (.5, 1), (-.5, 1), (-1, .45), (-1, -.45)]
    return [Vector((cx + x * hw, cy + y * (f if y < 0 else b), z - tilt * x)) for x, y in pts]


def prepare_base(scene, src_body, src_rig, prefix, arm_drop=80, elbow=-8, curl=(28, 42, 34),
                 shoulder="Shoulder_{}", forearm="Elbow_{}", finger=r"(Index)?Finger_0{}"):
    """Copy the user's base body + rig into `scene` and lower the arms. Originals are not edited.
    curl = bend per finger joint in degrees. The name patterns suit rigs with bones named like Shoulder_L and Elbow_L; pass others
    for a different skeleton. Returns (body, rig)."""
    for n in (prefix + "Base", prefix + "Rig"):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    col = bpy.data.collections.get(prefix + "BaseCol") or bpy.data.collections.new(prefix + "BaseCol")
    if col.name not in scene.collection.children: scene.collection.children.link(col)
    A = bpy.data.objects[src_rig].copy(); A.data = A.data.copy(); A.name = prefix + "Rig"
    A.animation_data_clear(); col.objects.link(A)
    B = bpy.data.objects[src_body].copy(); B.data = B.data.copy(); B.name = prefix + "Base"
    col.objects.link(B); B.parent = A; B.hide_render = False
    for m in B.modifiers:
        if m.type == 'ARMATURE': m.object = A
    bpy.context.view_layer.update()
    for s, k in (("L", 1), ("R", -1)):
        rotate_bone(A, shoulder.format(s), 'Y', arm_drop * k)
        rotate_bone(A, forearm.format(s), 'X', elbow)
    # finger bones carry no L/R suffix: tell the side from where they are
    for joint, deg in enumerate(curl, 1):
        for b in A.pose.bones:
            if deg and re.match(finger.replace("{}", str(joint)), b.name):
                rotate_bone(A, b.name, 'Y', deg if (A.matrix_world @ b.matrix).translation.x > 0 else -deg)
    return B, A


def rotate_bone(rig, name, axis, deg):
    """World-axis rotation about the bone's joint, so its odd local axes don't matter.
    Limb hanging down: +X swings it back, -X forward (front is -Y)."""
    pb = rig.pose.bones[name]; M = rig.matrix_world @ pb.matrix; p = M.translation.copy()
    pb.matrix = (rig.matrix_world.inverted() @ Matrix.Translation(p)
                 @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-p) @ M)
    bpy.context.view_layer.update()


def setup_stage(scene, height=1.85):
    """Dark backdrop + warm key / cool fill / rim, and a 3/4-ish front camera.
    The Stage collection is shared by every scene made with the kit: to remove a test scene,
    delete only that model's own collection, never everything the scene contains."""
    col = bpy.data.collections.get("Stage")
    if not col or len(col.objects) < 4:       # first use, or someone deleted part of it
        col = col or bpy.data.collections.new("Stage")
        for o in list(col.objects): bpy.data.objects.remove(o)
        for nm, rot, e, c in (("Key", (52, 0, 32), 3.6, (1, .97, .93)),
                              ("Fill", (65, 0, -50), 1.8, (.80, .86, 1)),
                              ("Rim", (-55, 0, 20), 2.2, (1, .85, .7))):
            l = bpy.data.lights.new("Stage_" + nm, 'SUN'); l.energy, l.color, l.angle = e, c, .05
            o = bpy.data.objects.new("Stage_" + nm, l)
            o.rotation_euler = [math.radians(a) for a in rot]; col.objects.link(o)
        cd = bpy.data.cameras.new("Stage_Cam"); cd.lens = 70
        cam = bpy.data.objects.new("Stage_Cam", cd); col.objects.link(cam)
        cam.location = (1.5, -5.2, 1.35)
        cam.rotation_euler = (Vector((0, 0, height / 2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if col.name not in scene.collection.children: scene.collection.children.link(col)
    scene.camera = next(o for o in col.objects if o.type == 'CAMERA')
    w = scene.world or bpy.data.worlds.new("Stage_World"); scene.world = w
    w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (.16, .15, .18, 1); bg.inputs[1].default_value = 1.0
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = 900, 1200


def sheet(scene, path, views, target=(0, 0, .93), dist=6.2, lens=85, size=(700, 900)):
    """Render several camera directions side by side into one PNG. Needs no open viewport."""
    import numpy as np, os, tempfile
    cam = scene.camera; r = scene.render; old = (r.resolution_x, r.resolution_y, r.filepath, cam.matrix_world.copy(), cam.data.lens)
    r.resolution_x, r.resolution_y = size; cam.data.lens = lens; tiles = []
    for i, v in enumerate(views):
        loc = Vector(target) + Vector(v).normalized() * dist
        cam.matrix_world = Matrix.Translation(loc) @ (Vector(target) - loc).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        r.filepath = os.path.join(tempfile.gettempdir(), f"_sheet{i}.png")
        bpy.ops.render.render(write_still=True, scene=scene.name)
        im = bpy.data.images.load(r.filepath, check_existing=False)
        tiles.append(np.array(im.pixels[:]).reshape(size[1], size[0], 4)); bpy.data.images.remove(im)
    a = np.concatenate(tiles, 1); out = bpy.data.images.new("_sheet", a.shape[1], a.shape[0]); out.pixels = a.ravel()
    out.filepath_raw = path; out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
    r.resolution_x, r.resolution_y, r.filepath, cam.matrix_world, cam.data.lens = old


def fit(name, lens=85, margin=1.0, size=(700, 560)):
    """Target and distance that frame a whole model: sheet(scene, path, views, *fit(NAME), size=(700, 560))."""
    P = [o.matrix_world @ Vector(c) for o in bpy.data.collections[name].objects if o.type == 'MESH' for c in o.bound_box]
    lo, hi = Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
    fov = 36 / lens * min(1, size[1] / size[0], size[0] / size[1])
    return (lo + hi) / 2, (hi - lo).length * margin / fov


# ---------- looking before modelling ----------
def torso_ring(z, hw, f, b, flat=.62, cy=0.0):
    """10-sided torso/hip ring. flat = share of the front that stays a flat panel
    (about .6 for a body, .8 for a boxy shirt that carries pockets)."""
    return mirror_ring([(0, cy - f, z), (flat * hw, cy - f * .94, z), (hw, cy - f * .42, z),
                        (hw, cy + b * .42, z), (.6 * hw, cy + b * .94, z), (0, cy + b, z)])


def _posed(body):
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh()
    P = [ev.matrix_world @ v.co for v in em.vertices]; ev.to_mesh_clear()
    names = {g.index: g.name for g in body.vertex_groups}
    dom = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices]
    return P, dom


def measure(body, region, heights):
    """Slice the posed body at each height -> {z: (cx, cy, half_width, front, back)}.
    region = regex on the dominant bone. For limbs name one side, e.g. r"(Upper|Lower)Leg_L"."""
    P, dom = _posed(body); out = {}
    for z in heights:
        pts = []
        for p in body.data.polygons:
            if not any(re.search(region, dom[i]) for i in p.vertices): continue
            vs = list(p.vertices)
            for i, j in zip(vs, vs[1:] + vs[:1]):
                a, b = P[i], P[j]
                if (a.z - z) * (b.z - z) < 0: pts.append(a.lerp(b, (z - a.z) / (b.z - a.z)))
        if pts:
            x0, x1 = min(q.x for q in pts), max(q.x for q in pts); y0, y1 = min(q.y for q in pts), max(q.y for q in pts)
            cy = (y0 + y1) / 2
            out[z] = tuple(round(v, 4) for v in ((x0 + x1) / 2, cy, (x1 - x0) / 2, cy - y0, y1 - cy))
    return out


def swatches(body):
    """UV islands by position -> face count, height range. Shows which swatch is eyes, brows, lips, skin."""
    P, _ = _posed(body); uv = body.data.uv_layers[0].data; d = {}
    for p in body.data.polygons:
        t = uv[p.loop_start].uv; z = [P[i].z for i in p.vertices]
        e = d.setdefault((round(t.x, 2), round(t.y, 2)), [0, 9, -9]); e[0] += 1; e[1] = min(e[1], *z); e[2] = max(e[2], *z)
    return {k: (n, round(a, 3), round(b, 3)) for k, (n, a, b) in sorted(d.items(), key=lambda t: -t[1][0])}


def crop(src, box, out, k=5, gain=1.0, probes=()):
    """Enlarge box=(x0, y0, x1, y1) (pixels, origin top-left) of an image into out (PNG).
    probes = [(x, y), ...] -> list of sRGB colours averaged around those pixels."""
    import numpy as np
    im = bpy.data.images.load(src, check_existing=False); w, h = im.size
    a = np.array(im.pixels[:]).reshape(h, w, 4); bpy.data.images.remove(im)
    x0, y0, x1, y1 = box; c = a[max(0, h - y1):h - y0, x0:x1].copy()
    c[..., :3] = np.clip(c[..., :3] * gain, 0, 1); c = np.repeat(np.repeat(c, k, 0), k, 1)
    i = bpy.data.images.new("_crop", c.shape[1], c.shape[0]); i.pixels = c.ravel()
    i.filepath_raw = out; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
    return [[round(float(v) * 255) for v in a[h - y - 3:h - y + 3, x - 3:x + 3, :3].mean((0, 1))] for x, y in probes]


def _pixels(src):
    """Image as rows from the top, RGB over white."""
    import numpy as np
    im = bpy.data.images.load(src, check_existing=False); w, h = im.size
    a = np.array(im.pixels[:]).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im)
    return a[..., :3] * a[..., 3:] + 1 - a[..., 3:]


def _write(a, path):
    import numpy as np
    o = np.ones(a.shape[:2] + (4,)); o[..., :3] = a
    i = bpy.data.images.new("_out", a.shape[1], a.shape[0]); i.pixels = o[::-1].ravel()
    i.filepath_raw = path; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)


def straighten(src, p0, p1, out, half=50, span=None, k=5):
    """Turn a tilted picture so the line p0 -> p1 (pixels, origin top-left) runs left to right, enlarged k times.
    Red ticks every 10 source pixels, long every 50. Reading: along = x / k + span[0], across = y / k - half.
    Measure a model in these numbers and keep them in the script."""
    import numpy as np
    a = _pixels(src); h, w = a.shape[:2]; p0 = np.array(p0, float); d = np.array(p1, float) - p0
    n = np.hypot(*d); d /= n; s0, s1 = span or (-20, n + 20)
    S, T = np.meshgrid(np.arange(s0, s1, 1 / k), np.arange(-half, half, 1 / k))
    X = (p0[0] + d[0] * S - d[1] * T).round().astype(int); Y = (p0[1] + d[1] * S + d[0] * T).round().astype(int)
    ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
    c = np.where(ok[..., None], a[Y.clip(0, h - 1), X.clip(0, w - 1)], 1)
    for q in range(int(math.ceil(s0 / 10)) * 10, int(s1), 10): c[:10 if q % 50 else 25, int((q - s0) * k)] = (1, 0, 0)
    for q in range(-int(half // 10) * 10, int(half), 10): c[int((q + half) * k), :10 if q % 50 else 25] = (1, 0, 0)
    _write(c, out); return float(n)


def compare(scene, src, p0, p1, px, hand, out, k=2, white=False, beside=False, yaw=0, mix=False):
    """Render the model at the reference's own angle and scale, stacked under the reference.
    For models standing along +Z and seen from the front: p0 -> p1 is bottom -> top in the picture,
    px = metres per pixel, hand = distance along p0 -> p1 (pixels) that sits at the origin.
    white=True puts the model on white: use it for clear materials, which take on the backdrop's colour.
    beside=True sets the pictures side by side, for tall references.
    yaw turns the camera round Z: 0 front, -90 seen from -X (vehicle front to the right), 90 seen from +X (front to the left).
    mix=True adds a third picture with both blended, which shows every misplaced part at once."""
    import numpy as np, os, tempfile
    a = _pixels(src); h, w = a.shape[:2]; p0 = np.array(p0, float); d = np.array(p1, float) - p0; d /= np.hypot(*d)
    m = np.array((w / 2, h / 2)) - p0; s, t = m @ d, m @ np.array((-d[1], d[0]))
    right, up = Vector((-d[1], 0, d[0])), Vector((-d[0], 0, -d[1])); back = right.cross(up)
    M = Matrix((right, up, back)).transposed().to_4x4(); M.translation = Vector((t * px, 0, (s - hand) * px)) + back * 5
    M = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ M
    cam, r = scene.camera, scene.render
    old = (r.resolution_x, r.resolution_y, r.filepath, cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale)
    cam.matrix_world = M; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h) * px
    film, r.film_transparent = r.film_transparent, white
    r.resolution_x, r.resolution_y, r.filepath = w * k, h * k, os.path.join(tempfile.gettempdir(), "_compare.png")
    bpy.ops.render.render(write_still=True, scene=scene.name)
    big, got = np.repeat(np.repeat(a, k, 0), k, 1), _pixels(r.filepath)
    _write(np.concatenate([big, got] + ([(big + got) / 2] if mix else []), 1 if beside else 0), out)
    r.film_transparent = film
    r.resolution_x, r.resolution_y, r.filepath, cam.matrix_world, cam.data.type, cam.data.ortho_scale = old


# ---------- checking afterwards ----------
def audit(name, budget=9000):
    """Defects the eye misses: inside-out shells, unweighted vertices, hidden parts, triangle budget."""
    rep, total = [], 0
    for o in bpy.data.collections[name].objects:
        if o.type != 'MESH': continue
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); total += n
        if o.hide_render: rep.append(f"{o.name}: hidden in render")
        rigged = any(m.type == 'ARMATURE' for m in o.modifiers)
        loose = rigged and sum(1 for v in o.data.vertices if not v.groups)
        if loose: rep.append(f"{o.name}: {loose} vertices follow no bone")
        bm = bmesh.new(); bm.from_mesh(o.data); seen, bad = set(), 0
        for f in bm.faces:
            if f in seen: continue
            stack, grp = [f], []; seen.add(f)
            while stack:
                x = stack.pop(); grp.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y not in seen: seen.add(y); stack.append(y)
            if all(len(e.link_faces) == 2 for x in grp for e in x.edges):
                vol = 0
                for x in grp:
                    c = [v.co for v in x.verts]
                    vol += sum(c[0].dot(c[i].cross(c[i + 1])) for i in range(1, len(c) - 1))
                bad += vol < 0
        bm.free()
        if bad: rep.append(f"{o.name}: {bad} shell(s) inside out, invisible in a game engine")
    if total > budget: rep.append(f"{total} triangles is over the budget of {budget}")
    print(f"AUDIT {name}: {total} triangles;", "; ".join(rep) if rep else "no problems found")
    return rep


def variant(name, new_name, colors, offset=(0, 0, 0)):
    """Recoloured copy of a finished model, e.g. variant("Truck", "Truck_Army", dict(paint=(76, 81, 56))).
    Shapes, pivots and parts stay the same. Give an area its own palette name if it should ever change by itself."""
    src = bpy.data.collections[name]; root = bpy.data.objects[name + "_Root"]; pal = {k: list(v) for k, v in root["palette"].items()}
    for c in colors:
        same = [k for k in pal if k not in colors and max(abs(a - b) for a, b in zip(pal[k], pal[c])) < 2]
        if same: raise ValueError(f"'{c}' has the same colour as {same}, so they cannot be told apart; change one by 2 or more")
    old = bpy.data.collections.get(new_name)
    if old:
        for o in list(old.objects):
            d = o.data; bpy.data.objects.remove(o)
            if d and d.users == 0: bpy.data.meshes.remove(d)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(new_name); twin = {}
    for sc in bpy.data.scenes:
        if name in sc.collection.children: sc.collection.children.link(col)
    for o in src.objects:
        c = o.copy(); c.name = o.name.replace(name, new_name, 1); col.objects.link(c); twin[o] = c
        if o.type != 'MESH': continue
        c.data = o.data.copy(); c.data.name = c.name
        for x in c.data.color_attributes["Col"].data:
            rgb = [v * 255 for v in x.color_srgb]
            for k, n in colors.items():
                if max(abs(u - v) for u, v in zip(rgb, pal[k])) < 1: x.color_srgb = [v / 255 for v in n[:3]] + [rgb[3] / 255]; break
    for o, c in twin.items():
        if o.parent in twin: c.parent = twin[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for m in c.modifiers:
            if getattr(m, "object", None) in twin: m.object = twin[m.object]
    twin[root].location = root.location + Vector(offset); twin[root]["palette"] = {**pal, **{k: list(v[:3]) for k, v in colors.items()}}
    return col


def save_scene(scene, path):
    """Write only this scene to its own .blend. The user's open file is neither saved nor changed."""
    bpy.data.libraries.write(path, {scene}, fake_user=False)
