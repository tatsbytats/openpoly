# Vehicles

Measured from one low-poly game vehicle (a quad bike: static and engine versions, cargo, four colour textures), plus a pickup
and a loaded rack built with this kit, and a motorcycle built from photos. Car interiors,
boats and aircraft have not been studied. Read `props.md` too: edges, colour and round parts work the same way.

## Contents
Build order - Proportions - Wheels - Body - Detail - Cargo - Motorcycles - Colour - Lights and liveries - Parts and pivots - Budget - Checks

**Working from a side photo:** write every position in photo pixels through one helper, `V(x, px, py)`, with metres per pixel taken
from the wheelbase. Nothing has to be converted by hand and the first build already lines up. Check it with
`compare(..., yaw=-90, mix=True)`: the third picture blends both, so any misplaced part shows as a double image. Widths and the far
side cannot be read from a side view. Ask for a front and a rear three-quarter photo before mirroring, because real machines differ left to right.

## Build order
1. Place the wheels from the reference first: axle positions, radius, track. Everything else is judged against them.
2. Side profile with the wheel arches cut out of it. Compare this silhouette before going on.
3. A dark block inside, so the arches look hollow and nobody sees through the vehicle.
4. Cabin, bonnet, seat. Then flares, bumpers, lights, racks.
5. Model the +X half and finish with `mirror()`. Pieces across the middle come after it.

## Proportions
- Front is -Y, so the driver's left is +X. The origin is on the ground in the middle, with tyres touching z = 0.
- **Oversized wheels make it a toy in a good way.** The quad's wheels are 61 cm, over a quarter of its 2.2 m length, and
  28 cm wide, nearly half their own diameter. Cars take smaller ones, about a fifth of the length; still go a bit big.
- Leave a clear dark gap between tyre and arch, roughly a quarter of the wheel radius.
- Size the seat and controls against the user's character if it will be driven: seat about 80 cm high on the quad.

## Wheels
- 12 sides, about 400-460 triangles. Tyre with one chamfered shoulder and **no tread**.
- The rim is pale, a little over half the tyre's radius and deeply dished, with a hub and 5 or 6 square nuts. That contrast
  and depth do most of the work. `wheel()` makes all of it.
- `lathe()` closes both ends. A cap that lies in front of a recess hides it, so start such shapes behind the recess.

## Body
- Large flat panels with one fold, not smooth curves. A bonnet is 3 or 4 planes.
- Use `slab()` with `t` as a linear function to narrow a cabin towards the roof or a body towards the nose. A cabin
  with upright sides looks like a box on a box.
- Fenders are thick: a coloured top with a separate dark flare of 5-8 cm around the arch, kept slightly proud.
- The underside and suspension are rough dark bars and plates. Nobody looks there, but there must be something.

## Detail
- Racks, bull bars and handlebars are tubes with 4 to 6 sides and a visible kink at each bend.
- Lights are chamfered blocks set proud: pale in front, amber at the corners, red behind. A grille is a dark plate with 3 bars.
- Windows are flat dark planes cut in with `paint()`, leaving a frame of 5-10 cm. On +X the picture's right is +Y, on -X it
  is -Y, so flip the shape for the other side. Use a clear material only if the inside is modelled.

## Cargo (`examples/cargo.py`)
Cargo tells the story and breaks up the silhouette. Keep it in separate objects that can be removed.
- **Contrast the pieces:** one big hard case, low flat crates, a narrow metal box. Three or four items in two or three
  muted colours (brown, sand, olive), none as strong as the paint.
- **Slightly untidy.** On the quad the lower crate is turned about 3 degrees, the upper one is straight and 2-4 cm smaller.
  Perfectly aligned stacks look copied.
- **Seat it.** Boxes rest on the bars or sink in by about 3 mm. A visible gap reads as floating.
- **Straps run taut.** They go straight from corner to corner, bend only where they touch, and span hollows in the air.
  About 3 cm wide and 1-2 cm thick, with a small hook turned in under the rack bar. `lash()` does all of this; place the load first.
  Use two one way and one across. Draping a strap along every surface looks like tape.
- **A hard case** is a body that leans in at the bottom, a slightly wider lid with a chamfer, ribs over the lid, clipped corners
  and 2 latches per side (about 250 triangles for the box, 40 per latch). **A crate** is just a box, a thinner lid step, battens, end posts
  and a rope loop of 5-6 bends. Planks are not modelled.
- **Tools** such as a shovel hang on two small clamps on the outside, across the back.
- Model a latch or crate once at the origin, then `stamp()` it. This keeps repeats identical and the script short.

## Motorcycles (`examples/motorcycle.py`)
- Everything is visible, so it needs the most parts of any vehicle: expect 8,000-12,000 triangles with an exposed engine, and say so.
- **Tyres:** `hoop()` for tyre and rim, so you can see through, 5 spokes as slabs. Off-road tread is two rows of 20 blocks that wrap over
  the shoulder, stand 2 cm proud with gaps of about 15%, and sit nearly in step. A half-step offset closes every gap in the outline.
- **Engine:** build it in layers from the middle: dark block, then round and angular covers standing 4-6 cm out on each side in different
  metals, then a tilted stack of thin fins, then two cam covers. 5 dark and 4 pale fins are enough.
- **Wrapped exhausts:** a tube whose rings step out slightly at every turn, with only that small step in a darker tone.
- **Springs:** one lathe with a zigzag radius, 5 coils. Not a real helix.
- **Steering:** forks, clamps, lamp, bars and mudguard are one object turning about the fork's axis, and the front wheel is its child
  (`parents={"Wheel_f": "Steering"}`), so it steers with the bars and still spins on its own axle.
- Fill the space under the seat with a dark box, or daylight shows between the frame tubes.

## Colour
- **Rust and stains:** a few angular patches in a strong brown look like camouflage. Use many small pale patches close to the paint colour,
  a small darker core inside some of them, and thin tapering runs downwards. A darker underside finishes it.
- The quad is about 85% dark greys in four close tones, and one strong colour covers only 15%, on the top panels. A car
  turns that round: paint dominates and dark trim is the accent. In both cases use one paint colour.
- Keep tyre, trim and underside in different dark tones, or the lower half becomes one black blob.

## Lights and liveries
- Lamps glow: pass their palette names in `build(glow=("lamp", "amber", "red"))`. Only those faces get the emissive material.
- The quad ships in four looks on one mesh: red, blue, olive and sand. Between them only the **painted panels, racks
  and one trim tone** change; tyres, rims, metal, seat and lights stay put. The two military looks also swap the bright accent for near black.
- `variant(NAME, NEW, dict(paint=...), offset)` makes such a copy. It needs to tell areas apart by colour, so give paintable
  trim its own palette entry, at least 2 values away from any fixed grey, even if both look alike today.

## Parts and pivots
- Separate objects: each wheel, handlebar or steering wheel, and removable cargo. Add doors only if they must open.
- Give each wheel a pivot on its axle so it can spin and steer. The engine version of the quad does this, with the pivot near the
  inner face where the wheel mounts (12 cm in from the tyre's middle). Its static version leaves every pivot at the origin,
  which makes wheels swing around the whole vehicle.
- Handlebars and steering wheels turn about a tilted column: `pivots={"Bars": (point, axis)}` points the part's own Z along
  it, so steering is one rotation about local Z.
- Parent everything to the root, which `build()` does. **No skeleton is needed:** the quad's engine version has no bones or weights,
  only a body with the handlebar and four wheels parented to it. Cargo is a separate file placed at the same origin, so it fits without offsets.
- Engine names used there: `..._Wheel_fl`, `fr`, `rl`, `rr`, `..._HandleBar`, `..._Cargo_Front`. The kit writes the same wheel endings.
- That engine version faces +X and is in centimetres (Unreal). The kit faces -Y in metres. Ask which engine before exporting,
  and turn the root, not the parts.

## Budget
The quad is about 5,900 triangles without cargo: body 3,200, wheels 1,800, handlebars 800. Its cargo adds 2,500.
A simple car or pickup reads well at 2,500-4,000, a detailed motorcycle took 12,000. Spend on wheels and the front; the roof and floor need almost nothing.

## Checks
- Straight side, front, and three-quarter views from front and back, then low from the front to look into the arches.
- Turn the front wheels by about 25 degrees and spin one: nothing should cut through the body.
