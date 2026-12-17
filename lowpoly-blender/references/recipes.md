# Recipes

Numbers suit a 1.8 m base and are starting points; `measure()` and the reference decide. Working code for
each recipe is in the named example.

## Contents
Torso and shirts - Collar - Pockets - Sleeves and epaulettes - Trousers and belt - Skirt and torn cloth -
Boots and shoes - Hands - Face - Glasses - Hair - Hats - Vest and pouches - Stripes and rips - Blood

## Torso and shirts (officer)
- Keep 1.5-2 cm of ease. Deepest front at the chest, then taper quickly from about z 1.40 to the neck.
- Tucked in and bloused: widest ring just above the belt, then a narrow ring under it.
- Worn outside: last ring flares, with a smaller ring just inside it to give the hem thickness.

## Collar (officer)
Four pieces: a stand round the neck, two lapels, two larger leaves, and a fall closing round the nape. Lift
the flaps about 7 mm off the shirt. Use the lighter cloth colour on the leaves. Check from behind.

## Pockets (officer)
`hit()` the shirt, halve `n.x` so the pocket follows the chest without twisting, then stack: body 2 cm thick,
flap 3 cm thick with a slightly pointed lower edge, button. Pockets need a flat front, so use `flat=.8`.

## Sleeves and epaulettes (officer)
Start the sleeve well inside the shoulder (x about .14), bulge at the cap, narrow above the elbow, bulge at the
elbow, flare at the cuff and turn the end in. An epaulette is a `strap` over the shoulder in three lengths.

## Trousers and belt (officer, template)
- Two leg lofts plus a pelvis that only fills the gap between them.
- Shift the lower leg backwards as it descends; the base calf sits 2-4 cm behind the thigh.
- Bring the knee ring forward and pinch just below it. Vary rings so the legs do not look like pipes.
- Tucked into boots: widest at z .26, then a small ring turned inwards.

## Skirt and torn cloth (zombie)
Hoop loft (`wrap=True`) with an inner wall 8-10 mm inside, darker within. Zigzag the hem heights by 6-8 cm with
no regular rhythm. Delete the base's hips beneath it.

## Boots and shoes (officer, zombie)
Horizontal rings: sole slab in its own colour, foot outline, then rings whose front edge retreats quickly to the
ankle. The base foot is centred near x .115 and runs from y -.12 to .09. A cuff is a small zigzag hoop. Lacing
is a dark strap up the front between two raised ridges.

## Hands
Keep the base hands. Curl the finger joints by about 28, 42 and 34 degrees; flat spread fingers look lifeless.

## Face (officer, zombie)
- Recolour the base's own eyes and brows through their swatches.
- Moustache: one plate, middle raised, ends dropping, 2 cm thick.
- Open mouth: `paint` a dark octagon, `sink` it 3 cm, add two small tooth slabs inside.
- Blank or monster eyes: paint a dark socket, then a small white plate tilted with the surface normal.

## Glasses (zombie)
Each frame is a hoop loft of an 8-sided outline (round) or a 6-sided one (square), curving back by 15% of x.
Keep the top rim below the brows. Arms are straps ending behind the ears.

## Hair (zombie)
Think in solid masses. Skull cap, bangs as an arc with a zigzag lower edge, and one thick curtain round the
sides and back, widest at the jaw, with uneven tips. Keep hair outside the ears.

## Hats (officer, zombie)
Rings of 12 points. Raise or drop individual points for character. Brims are hoops: keep them nearly flat with
an uneven wave and darken the underside. Tip the whole hat with one matrix. A beret is rings whose centre slides
sideways. Delete the skull beneath.

## Vest and pouches
Front and back plates with clipped top corners, a wrap round the ribs, and wide straps over the shoulders.
Pouch, about 8 cm wide: body 4 cm deep, lid 5.5 cm deep and slightly wider, buckle tab, button. Turn the outer
pouches 20-25 degrees to follow the torso. Everything rigid on one spine bone.

## Stripes and rips (zombie)
Stripes: `bands()`. On a sleeve, use long thin `paint()` strips from the side. Rips in tights: paint
skin-coloured polygons, one large over the knee and one or two small.

## Blood (zombie)
- Tell one story: a main source (mouth to throat to chest), soaked hems, hands and boots, and few marks elsewhere.
- Build big stains from overlapping wedges with broken edges. A clean outline looks like a garment.
- Let the spikes share a direction and the drips run down. Evenly radiating spikes look like cartoon stars.
- Use two reds: a bright one, and a dark one in recesses.
