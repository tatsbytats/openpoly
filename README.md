# OpenPoly

A skill that teaches AI agents to build **low-poly 3D game models in Blender**: weapons, props, vehicles and characters.
Give it a picture, and it measures the shape, builds the model with clean flat colours, checks it from several sides and saves a `.blend` file.

Works with **Claude Code, Codex and Antigravity**. The skill itself is called `lowpoly-blender`.

## What you need

- [Blender](https://www.blender.org/download/) (the skill was tested on 5.3)
- [Python 3](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads)
- At least one of: Claude Code, Codex, Antigravity
- For characters only: a rigged base body in your Blender file

## Install from the terminal

### 1. Install the skill

**Windows (PowerShell)**
```powershell
git clone https://github.com/tatsbytats/openpoly.git
cd openpoly
python install.py
```

**macOS or Linux**
```bash
git clone https://github.com/tatsbytats/openpoly.git
cd openpoly
python3 install.py
```

The installer finds which of the three apps you use and copies the skill to each:

| App | Skill folder |
|---|---|
| Claude Code | `~/.claude/skills/lowpoly-blender` |
| Codex | `~/.agents/skills/lowpoly-blender` |
| Antigravity | `~/.gemini/config/skills/lowpoly-blender` |

Other options:

```
python install.py claude                  only one app (claude, codex or antigravity)
python install.py --project my-game       only for one project folder
python install.py --remove                uninstall
```

### 2. Connect your agent to Blender

The skill controls Blender through [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), a separate free project.
Skip this step if your agent can already use Blender.

**Windows (PowerShell).** Install uv, then **open a new terminal** for the second command:
```powershell
winget install --id=astral-sh.uv -e
```
```powershell
uvx mcp-for-blender setup
```

**macOS.** The same with Homebrew:
```bash
brew install uv
uvx mcp-for-blender setup
```

**Linux.** [Install uv](https://docs.astral.sh/uv/getting-started/installation/), then run `uvx mcp-for-blender setup`.

The setup lets you pick your AI apps and installs the Blender add-on.

### 3. Check that it works

1. Open Blender. Press `N` in the 3D view, open the **MCP for Blender** tab, and click **Start MCP Server** if it is not running.
2. Fully quit and reopen your AI app.
3. Open a terminal in your project folder, start your agent with `claude`, `codex` or `agy`, and send:

```
Is Blender connected? List the scenes in my open file. Do not change anything.
```

If it lists your scenes, you are ready.

## Use it

Start your message with the skill's name, describe the model, and attach a picture if you have one.

| App | Start with |
|---|---|
| Claude Code | `/lowpoly-blender` |
| Codex | `$lowpoly-blender` |
| Antigravity | `/lowpoly-blender` |

You can also just ask for a low-poly model. Naming the skill is safer, because apps with many skills installed may not pick it by themselves.

### Example prompts

These use the Claude Code and Antigravity form. **In Codex, type `$` instead of `/`.**

**A weapon from a picture**
```
/lowpoly-blender Make the sword in this picture. Keep it under 1,000 triangles.
```

**A prop without a picture**
```
/lowpoly-blender Make a flare gun with an orange body and black grip. The barrel should tip open so I can animate reloading.
```

**A vehicle**
```
/lowpoly-blender Make a white delivery van with a blue stripe for my Unity game. The wheels must be separate so I can spin them.
```

**A character** (open your base body in Blender first)
```
/lowpoly-blender Use the base body in my open Blender file and dress it as the police officer in this picture.
```

**Fixing a model**
```
/lowpoly-blender The van's wheels are too small and the cabin looks like a plain box. Fix both and show me a before and after.
```

### Tips for better results

- **Send several photos.** One side view hides the width and the far side. For vehicles, add a front and a rear three-quarter photo.
- **Say what must move**, such as wheels, doors, a trigger or a lid, so it becomes a separate part.
- **Expect two or three rounds.** Say what looks wrong in plain words: "the handle is too thin", "the rust looks like camouflage".
- **Use one agent at a time.** Two agents in the same Blender overwrite each other.
- **Save your Blender file first.** The skill works in its own scene, but a saved file is always safer.

## What you get

For each model, in your project folder:

- `<Model>.blend`, the finished model
- `<Model>.py`, a script that rebuilds it, so changes are quick
- `lowpoly_kit.py`, the helper the script needs

| Model | Typical triangles |
|---|---|
| Prop or weapon | 500-1,000 |
| Car, truck, quad | 2,500-6,000 |
| Detailed motorcycle | 8,000-12,000 |
| Character | 1,500-5,000 |

Colours are stored on the mesh, not in textures. In a game engine, use a material that shows **vertex colours**.

## Update

```
cd openpoly
git pull
python install.py
```
Then start a new chat. To change the skill yourself, edit the files in `lowpoly-blender/` and run the installer again. Do not edit the
installed copies, because the installer replaces them.

## Problems

| Problem | Fix |
|---|---|
| `python` is not found | Try `py install.py` on Windows, or `python3 install.py` on macOS and Linux |
| `uvx` is not found | Close the terminal and open a new one |
| The agent ignores the skill | Start a new chat and begin with the skill's name. In Antigravity, installing with `--project` also helps |
| Blender is not connected | Open Blender, start the server in the **MCP for Blender** tab, then restart your AI app |
| "None of the three apps was found" | Name yours, for example `python install.py codex` |
| The model looks grey in your engine | Use a material that shows vertex colours |

More help is in [setup.md](lowpoly-blender/references/setup.md).

## Good to know

- The models were checked in Blender. Importing them into Unity, Unreal or Godot has not been tested yet.
- Car interiors, boats, aircraft and buildings were not part of the training, so expect more correction rounds there.
- This is an independent project. It is not connected to Blender or the makers of the three apps.
