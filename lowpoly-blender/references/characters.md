# Characters

Learned from building three characters on low-poly base bodies. `recipes.md` has shapes and numbers for each garment.

## Contents
Base body - Clothing rules - Steps - Order of parts - Checks - Defects - Weights

## Base body
- **Dress the user's body.** Keep its head, hands and any bare or tightly covered skin, and model only what sits on top. It already has
  the right proportions and weights; a new body throws both away.
- Find the body and armature in the open scene. If there are several, pick by build and say which. If there is none, ask for one.
- The starter expects the names in its CONFIG block. Set `SRC_BODY` and `SRC_RIG` to what is really in the file. For bone names
  that do not follow `Shoulder_L`, `Elbow_L`, `UpperLeg_L`, pass your own patterns to `prepare_base()` and `measure()`.
- `prepare_base()` works on copies, so the original stays untouched.

## Clothing rules
1. Clothes are overlapping shells: short sleeve over elbow over cuff, hem over trousers, trousers over boots. Each layer is visibly
   wider than the one it covers.
2. Limbs have 6-8 sides, torsos about 10. Add rings only at joints and folds. Vary radius and depth from ring to ring: even tubes look
   like pipes, uneven ones look like cloth.
3. Use a slightly lighter and a slightly darker version of a cloth for flaps and collars.

## Steps
1. From the picture, list the layers from the skin outwards, then the pieces that give the character its identity (hat, glasses, moustache,
   name patch). Those deserve the most care.
2. Convert picture pixels to metres using the body height. Note where hems, belts and pockets fall.
3. Run the starter unchanged. It measures the body and fits a shirt, trousers and shoes.
4. Run `swatches(body)` to see which UV swatch is eyes, brows, lips and skin.
5. Replace garments one at a time.

## Order of parts
Torso, legs, arms, feet, head dressing, then gear. Read the matching entry in `recipes.md` before each piece.

## Checks
- Whole body from front, three-quarter, side and back. Close-ups of the face, the chest, **and the collar from behind**.
- A pose: one leg forward, one knee bent, one arm raised. Clothing that looks right at rest can tear here. Reset it afterwards.

## Defects
| You see | Cause | Fix |
|---|---|---|
| Nappy-like flap at the crotch | Pelvis deeper than the thighs | Keep pelvis rings behind the thigh fronts |
| Skin at the nape | Collar open at the back | Close the collar behind; drop neck faces below it |
| Gap under an epaulette or strap | Notch between torso and sleeve | Widen the torso at the shoulder, start the sleeve inside it |
| Head or body vanishes on a re-run | A copy inherits "hidden" from its source | Unhide the copy (the kit does this) |
| All skin takes a wrong colour | Two UV swatches closer than `tol` | Remove that key or lower `tol` |
| Eyes lost in shadow | Brim slopes down, or frames cover the brows | Flatten the brim, lower the glasses |

## Weights
Pass one region per part to `build()`: `"=Head"` for rigid gear, a pattern such as `r"Hips|Spine"` for cloth. Details are in `kit.md`.
For mobile games or crowds, suggest a texture instead of cut-in blood.
