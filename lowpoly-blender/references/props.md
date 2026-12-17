# Weapons and other props

Measured from nine low-poly game weapons (pistol, sword, axe, spear, three water guns, bow, crossbow). The method
should carry over to tools and furniture. Crates, cases, boxes and straps: see the cargo section of `vehicles.md` and `examples/cargo.py`.

## Contents
Build order - Shape - Edges - Detail - Colour - Clear things - Pivots and moving parts - Budgets - By type

## Build order
1. Trace the **side silhouette** in metres. Most props are recognised by this outline alone.
2. `slab()` for flat bodies, `lathe()` for anything turned, `strap()` for guards and bands. Overlap the pieces;
   they need not be welded, and hidden ends may simply sit inside another part.
3. Compare the plain silhouette with the reference before adding any detail. For a side or front picture, measure it with
   `straighten()`, keep those pixel numbers in the script, and check with `compare()`: it exposes mirrored or shifted
   parts that look fine in an ordinary render.
4. Secondary shapes, then small accents. Check from the three-quarter view, because thickness is wrong far more
   often than the outline.

## Shape
- **Exaggerate thickness and the working end.** A sword blade is 6-9 cm thick where a real one is under 1 cm,
  and an axe head 10 cm. Muzzles, tanks, guards and pommels are oversized too. Realistic thickness looks like paper.
  Guns are the exception: bodies stay 4-6 cm thick, and 12 cm only at the bulkiest toy.
- Taper and bend. Grips lean back and flare at the base, limbs of a bow thin towards the tips, and outlines
  alternate long straight runs with short angled ones.
- Handmade or magical things are uneven on purpose: icing lines wobble and a spear twists. Machines stay straight.

## Edges
- Chamfer nearly every visible long edge at about 45 degrees. The bevel is a **visible plane**, not a rounding:
  3-7 mm on a pistol, 6-10 mm on bigger weapons, roughly a tenth to a fifth of the part's thickness.
- On a ridged blade the cutting bevel must be steeper than the main slope, or the edge folds inwards (about 40 and 25 degrees).
- One bevel segment only. Tiny parts and hidden edges stay square.
- Shade flat. (The originals store this as split edges, which looks the same.)

## Detail
- Leave big panels as one empty plane. Spend the triangles on the outline, the ends and the joins.
- Detail has real depth: raised grip panels, recessed slots, ribs. Repeat a feature 3 or 4 times at equal
  spacing (slide grooves, rails, grip wraps); that rhythm reads as "mechanical" at any size.
- Round things have 8 sides, small ones 6: tanks, barrels, gems, bolts. Strings and wires have 4.
- Cylinders are stepped: collar, barrel, collar, nozzle. Close tanks with one chamfer ring, not a dome.
- A muzzle is a ring, a short bore and a dark end.
- Gems are a short cone with a flat top, sitting in a larger pale rim.
- Wraps are separate raised bands a little wider than the grip and slightly tilted.

## Colour
- 3 to 5 colours on a plain weapon. One covers 40-65%, a second 20-40%, and accents stay under 10%.
- Give the parts a hand or eye goes to (trigger, nozzle, pump, tank) their own colour.
- **Drawn shading.** A 2D reference often paints one side of a ridge darker. Build the ridge first. If even light still
  washes it out and the contrast is part of the design, use two close tones of the same colour that meet exactly on the
  ridge (blade halves, the hand-side of a guard). Mirror them on the back. This differs from random per-face variation,
  because the border always follows a real edge.
- Flat colour per plane is the default. Two weapons used more: sparse darker flecks on gingerbread, and a smooth
  gradient along the magic spear. Reach for those only if the reference shows them.

## Clear things: bottles, glass, potions (`examples/water_bottle.py`)
- Give the palette colour a fourth number, opacity in percent, and name the part in `build(clear=(...))`.
- Use **one skin**, not a liquid inside a container. Two nested clear shells sort wrongly in engines and double the
  triangles. Tint the skin below the liquid level more strongly and add a single flat face as the liquid surface.
- Start near 40% opacity for empty glass and 50-60% for water. Higher looks like coloured plastic.
- If the colour deepens downwards, keep neighbouring tones close, or each band looks like a separate part.
- Everything behind shows through: a neck under a cap needs a real open mouth, and hidden overlaps become visible.
  Make the skin one connected mesh instead of overlapping shells.
- Judge it with `compare(..., white=True)` if the picture has a white background; a grey stage makes clear parts look dirty.

## Round objects with ribs
- 10 sides suit a hand-sized bottle. Widen the rings by about 3%, since a polygon is narrower across its flats.
- Use fewer, deeper ribs than the real object. Each rib is a groove ring and two crest rings.
- For a spiral, shift each row upwards round the circumference, let two or more grooves climb side by side, and merge
  the ends into the straight rings above and below.

## Pivots and moving parts
- The origin of a weapon or tool is **where the hand holds it**: in the grip, not at the centre or base. Engines attach it there.
- Things that stand on the ground or a table have their origin under the base.
- Guns point to -Y with +Z up. Swords, axes and spears stand along +Z with the flat face towards -Y.
- Every moving part is its own object: slide, magazine, trigger, pump, tank. Pass `pivots={part: point}` to
  `build()` so a trigger turns about its hinge. Finish the surface behind a part that can come off.
- Bows bend, so they need bones: a root, one for the string and three along each limb, with at most two
  influences per vertex. The kit does not build new armatures; write that step for the model.

## Budgets
Triangles: simple pistol 450, bow 550, crossbow 700, spear 800, sword 900, axe and water guns 1,000,
detailed pistol with decorations 1,900. Aim for 500-1,000 and pass it only for visible reasons.

## By type
| Type | Length | Construction |
|---|---|---|
| Pistol | 25-30 cm | Body slab, angled grip slab, raised grip panel, strap guard, separate trigger and slide |
| Big toy gun | 55-95 cm | Body slab, barrel and nozzle by lathe, oversized 8-sided tank, contrasting pump |
| Greatsword | 150 cm | `relief` blade 9 cm wide and 5 cm thick, swept guard, grip of 32 cm with crossing straps (`examples/greatsword.py`) |
| Sword | 75 cm | Thick blade slab, curved guard with end knobs, 6-8-sided grip, flared pommel |
| Axe | 110 cm | Crescent slab, chamfered block on the shaft, 8-sided shaft |
| Spear | 250 cm | Thin shaft broken by 3 wraps, asymmetric head of hooked blades |
| Bow | 145 cm | Loft along a curve, grip with 4 raised wraps, 4-sided string |
| Crossbow | 110 cm long, 90 cm wide | Wooden stock slab, curved metal limbs, stirrup, 4-sided string |
