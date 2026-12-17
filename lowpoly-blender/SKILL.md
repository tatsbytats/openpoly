---
name: lowpoly-blender
description: Build flat-shaded, game-ready low-poly 3D models in Blender through a Blender MCP server, in a chunky, clean, toy-like style. Covers weapons, tools, props, crates, vehicles, motorcycles, and rigged characters with outfits and gear. Use this skill whenever the user wants a low-poly or stylised model made in Blender (gun, sword, bottle, crate, car, truck, motorcycle, soldier, zombie, NPC), sends a picture of one to recreate, or asks to fix, recolour, lighten or critique such a model, its bevels, clothing, hair, wheels, rust or damage, even if they never say low-poly or name a style.
compatibility: Needs an agent that can write files and a connected Blender MCP server that can run Python in Blender (tested on Blender 5.3 with mcp-for-blender). Characters also need a rigged base body.
---

# Low-poly models in Blender

Make a model that reads instantly from a distance, matches the reference, and works in a game engine: flat colours
stored on the mesh, one main material, no textures, few triangles.

Work from code, not viewport operators. Each model is one script in the user's project that rebuilds it completely, so a
correction is an edited number and a re-run.

If Blender tools are missing, or you are unsure how to run Python in Blender or view an image in this app, read
`references/setup.md` first.

## Pick the path

| Making | Read | Start from |
|---|---|---|
| Weapon, tool, prop, bottle, crate | `references/props.md` | `prop` |
| Car, truck, motorcycle, cargo | `references/vehicles.md`, then `props.md` for edges and round parts | `vehicle` |
| Character, outfit, worn gear | `references/characters.md`, then `recipes.md` for each garment | `character` |

`references/kit.md` lists every helper function. Finished models to copy from are in `references/examples/`:
`greatsword.py` (from a drawing), `water_bottle.py` (clear object), `cargo.py` (crates and straps), `motorcycle.py` (a machine
from photos), `officer.py` and `zombie.py` (characters). Open the closest one before modelling something similar.

## The style in five rules

1. **Silhouette first.** The outline, proportions and slightly oversized key parts (wheels, blade, hat) do most of the
   recognising. Get them right before any detail.
2. **Few, large, flat planes with one visible chamfer.** Round things have 6-12 sides. Leave big panels empty and spend triangles on
   the outline, the ends and the joins.
3. **Overlapping closed shells.** Simple pieces pushed into each other, never one sculpted mesh. The step between two layers and its
   shadow replaces a texture.
4. **One flat colour per material.** Light makes the facets. Use a close second tone for flaps, undersides and drawn shading.
   Never vary colour per face at random, because it exposes the triangles.
5. **Real depth for detail.** A pouch is a body, a thicker lid and a buckle. Two or three stacked shapes beat one detailed shape.

## Workflow

### 1. Look before touching anything
- Check the connection and list the scenes and objects. What is open belongs to the user: never edit, hide or delete their
  objects, and never save over their file. The kit works in its own scene. If their file is unsaved, say so.
- Several things in the picture? Say in one line which one you are making.

### 2. Study the reference
- Enlarge it in sections with `crop()` or `straighten()`. Clips, stripes and edges are invisible at normal size, and guessing
  them is the main cause of a poor likeness.
- **Measure, do not estimate.** Keep the picture's pixel coordinates in the script and convert them with one helper (see `V()` in
  `examples/motorcycle.py`). Take the scale from something of known size and tell the user what you assumed.
- One view hides the depth and the far side. Use extra photos if they exist. If it matters and they do not, ask once, or
  say what you invented.
- Take colours from a neutrally lit picture. Moody promo shots shift everything orange or purple.

### 3. Create the model from its starter
Run this with ordinary Python, not inside Blender. `<skill>` is the folder of this file:

```
python "<skill>/scripts/new_model.py" vehicle "<project folder>" RedVan
```

It writes `RedVan.py` and puts `lowpoly_kit.py` beside it, so the project works without this skill. Then run the model **inside
Blender**, unchanged once, to prove the setup:

```python
import runpy; runpy.run_path(r"<project folder>/RedVan.py")
```

No ordinary Python available? Copy `scripts/template_<kind>.py` and `scripts/lowpoly_kit.py` into the project yourself and change `NAME`.

### 4. Replace it part by part
Largest shapes first, following the build order in the guide for your path. Re-run and look after each group of parts, not only
at the end. Use `hit()` to seat anything that lies on a surface; guessed depths float or sink.

### 5. Look, compare, correct
- Render with `sheet()` and **open the image**. Code that runs without errors says nothing about how the model looks.
- Compare at the reference's own angle with `compare()`. For vehicles use `yaw=-90, mix=True`, which blends both pictures.
- Check front, three-quarter, side, back, and one close-up of the most important area. Move what should move: pose the
  character, steer the wheels, pull the trigger.
- Run `audit(NAME)`. It finds inside-out shells, unweighted vertices and triangle overruns, which look fine in Blender. It
  cannot see a bad shape or weak likeness, so it never replaces looking.

Expect two or three rounds. Name the differences concretely and fix the largest first: silhouette, proportions, colour, detail.

### 6. Deliver
Reset any test pose, save with `save_scene()` to the model's own .blend, and show the renders. Give the triangle count, what moves,
what you assumed, and an honest list of what still differs from the reference, so the user can choose what to fix.

## Triangle budget

| Model | Triangles |
|---|---|
| Prop or weapon | 500-1,000 |
| Car, truck, quad | 2,500-6,000 |
| Motorcycle with open engine | 8,000-12,000 |
| Character, plain outfit | 1,500-3,000 |
| Character with gear | 3,000-5,000, up to 9,000 with much blood or many stripes |

Pass these only for visible reasons, and tell the user when you do. `build(cull=True)` removes hidden faces for free.

## Common defects

| You see | Cause | Fix |
|---|---|---|
| A recess, hub or hole is missing | `lathe()` closes its ends, and a cap lies in front | Start the shape behind the recess, or use `hoop()` |
| A part is missing or far away | Tilted `plate()` with absolute heights in its outline | Put the height in `origin`, keep the outline near 0 |
| Small specks on a surface | A hidden surface just breaks through | Separate shells by 6-8 mm, or delete the covered one |
| Something floats | Guessed depth | Seat it with `hit()`, or sink it 3 mm |
| Rust or dirt looks like camouflage | Few, large, strong patches | Many small pale patches, small darker cores, thin runs |
| Paper-thin look from three-quarter view | Realistic thickness | Exaggerate it, see `props.md` |
| Leather or wood looks red or orange | Saturated colour under a warm light | Choose a browner, greyer tone than the photo suggests |
| Triangle count explodes | Too many `splat()` or `paint()` cuts | Fewer, larger cuts |

Character-specific defects are in `characters.md`.

## Learning from corrections

When the user corrects something, fix it and judge whether it concerns this model or the style. If it would apply to the next one too,
offer to add it here, so the skill keeps improving.

### Confirmed by the user
- For characters, always dress the base body they provide. Model files they send are there to learn from, not to copy into the result.
- The greatsword and the water bottle were approved as built. Use them as the quality bar for weapons and for clear, round objects.
