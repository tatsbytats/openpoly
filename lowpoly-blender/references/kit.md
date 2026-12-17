# lowpoly_kit helpers

Front is -Y, up is +Z, metres. Colours are palette names. Geometry collects in named parts and only
becomes objects at `build()`.

## Contents
Looking - Base body - Shapes - Rings - Surface colour - Finishing

## Looking
| Call | Use |
|---|---|
| `crop(src, (x0,y0,x1,y1), out, k=5, gain=1, probes=[(x,y)])` | Enlarge part of an image; returns sRGB at the probes |
| `straighten(src, p0, p1, out, half, span, k)` | Turns a tilted reference level, enlarges it and adds a pixel ruler |
| `compare(scene, src, p0, p1, px, hand, out)` | Model rendered at the reference's own angle and scale, stacked under it |
| `compare(..., yaw=-90, mix=True)` | Side views of vehicles, plus a blended picture that exposes misplaced parts |
| `swatches(body)` | UV swatch -> face count and height range |
| `measure(body, region, heights)` | `{z: (cx, cy, half_width, front, back)}`. For limbs name one side: `r"(Upper\|Lower)Leg_L"` |
| `sheet(scene, path, views, target, dist, lens, size)` | Several directions in one PNG. Views point from target to camera: `(0,-1,.1)` is front. Close-up: `target=(0,0,1.5), dist=3` |
| `audit(name, budget)` | Reports defects that are not visible in Blender |

## Base body
- `prepare_base(scene, body, rig, prefix, arm_drop=80, curl=(28,42,34))` copies both and lowers the arms. Returns `(body, rig)`.
  For other skeletons pass `shoulder`, `forearm` and `finger` name patterns.
- `K.dress_body(body, rig, swatches, default, keep)` adds the recoloured base after `build()`.
  `keep(centre, bone)` returns True for skin that stays visible. Use it when skin needs no painting.
- `K.add_body(part, body, swatches, default, keep)` adds the base **before** `build()` as an editable part,
  so it can be recoloured as tights or painted. Do not combine it with `dress_body`.
- `rotate_bone(rig, name, axis, deg)` turns a bone about a world axis. On a hanging limb, -X swings it forward.
  Rotate parents before children.

## Shapes
All take a part name and a colour. Each call makes its own closed shell; overlap shells freely.
- `loft(part, rings, color, wrap=False)`: skin through equal-length rings. `wrap=True` joins last to first:
  brims, frames, hollow skirts, cuffs.
- `plate(part, outline, origin, color, n, t, bevel)`: chamfered slab, outline in (right, up), facing `n`.
- `slab(part, outline, color, t, bevel, origin, u, v)`: a profile (concave allowed) with thickness and an even chamfer on
  both faces. Default plane is side view: `(y, z)`. Gun bodies, blades, grips, triggers.
- `lathe(part, [(distance, radius), ...], color, n=8, origin, axis, bore)`: turned parts. Default axis is -Y, the muzzle direction.
- `relief(part, levels, links, color, colors, cap)`: two-sided form rising from an outline to a ridge or plateau: blades, guards,
  pommels, emblems. `colors` sets one colour per slope. See `examples/greatsword.py`.
- `wrap(part, center, r, width, color, tilt)`: raised band round a grip; tilt it for crossing leather straps.
- `slab` also takes `t` as a function of (u, v), for a cabin that narrows towards the roof.
- `wheel(part, center, radius, width, tyre, rim, dark, side)`: complete wheel with its axle along X.
- `hoop(part, center, [(along, radius), ...], color, n, axis)`: open ring with any cross-section: tyres, rims, brake discs, bezels.
- `mirror(part, pred)`: copies the +X shells to the other side. Call it after the one-sided pieces.
- `lash(part, over, a, b, width, t, color)`: strap pulled tight over the parts in `over`, from anchor a to anchor b. Finds its own
  corners and adds hooks. Also ropes over a sack, a belt round a bundle, a tarp tie.
- `stamp(src, part, at, yaw, scale)`: places a copy of a helper part modelled at the origin. `drop(src)` afterwards removes the helper.
- `strap(part, path, side, width, t, color)`: flat band along a path; width may be a list.
- `tube(part, path, r, color, n=5)`: cables, antennas, handles; r may be a list.
- `text(part, body, origin, size, color)`: raised lettering facing the front.
- `add(part, verts, faces, color)`: anything else.

## Rings
- `torso_ring(z, hw, f, b, flat=.62)`: 10 sides. `flat=.8` for a boxy shirt with pockets.
- `oct_ring(cx, cy, z, hw, f, b, tilt)`: 8-sided limb. For the right side multiply x by -1.
- `mirror_ring(half)`: half outline from front centre to back centre.
- `rect(hw, v0, v1, c)`: outline for `plate`, with clipped corners if `c` is set.

## Surface colour
- `hit(part, origin, direction)` returns `(point, normal)` on a part. Start the ray outside the body.
- `paint(part, shape, at, color, d, depth)` cuts a **convex** shape into the surface. Build ragged shapes from several.
- `bands(part, [(lo, hi), ...], color, axis)`: stripes.
- `recolor(part, color, pred)`: whole faces by position and normal, e.g. a darker underside.
- `sink(part, faces, offset, color)`: push painted faces in to make a hole.
- `splat(part, at, r, color, d, spikes, drips, specks, drip_len)`: liquid or mud.

## Finishing
`K.build(scene, rig, body, regions)` with one entry per part:
- `"=Head"`: rigid on one bone. Hats, glasses, hair, badges, pouches.
- `r"Hips|Spine"`: cloth, weighted from the nearest skin among those bones. Restricting the bones stops a
  shirt from following the arms.

`K.build(scene, clear=("Bottle",))` draws those parts with the see-through material; palette colours take an opacity in
percent as a fourth number. `compare()` has `white=True` for clear models and `beside=True` for tall pictures.

Props need no rig: `K.build(scene, pivots={"Trigger": (x, y, z)})` gives a moving part its own pivot.
`build(..., parents={"Wheel_f": "Steering"})` makes one part follow another. `build(..., cull=True)` deletes faces buried inside other
shells; it saved 8% on the motorcycle without changing a pixel. Use it for models made of many overlapping parts.
Use `{"Bars": (point, axis)}` if the part turns about a tilted axis.

`K.build(scene, glow=("lamp",))` makes those palette colours emissive. `variant(name, new_name, {"paint": rgb}, offset)` copies a
finished model in other colours.

`fit(name, size=...)` returns the target and distance for `sheet()`; pass the same `size` to both.

`save_scene(scene, path)` writes one scene to its own file without saving the user's.
