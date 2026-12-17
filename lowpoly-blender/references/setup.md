# Setup

## What is needed
1. Blender, open, with the Blender MCP add-on running.
2. The MCP server registered in the app you are working in.
3. Ordinary Python is useful for `new_model.py` but not required.

Only one app should drive Blender at a time. Two agents working in the same Blender overwrite each other's scene.

## Registering the server
The skill was developed with `mcp-for-blender`, started by `uvx`. Any server that can run Python in Blender works.
Changing an app's configuration is the user's decision: show them the entry, and add it only if they agree.

Easiest: the user runs `uvx mcp-for-blender setup` in a terminal. It registers the server in the apps they pick and installs the
Blender add-on. By hand, the entries are:

Codex, in `~/.codex/config.toml`:
```toml
[mcp_servers.blender]
command = "uvx"
args = ["mcp-for-blender"]
```
Antigravity, in `~/.gemini/config/mcp_config.json`, and Claude Desktop, in `claude_desktop_config.json`:
```json
{ "mcpServers": { "blender": { "command": "uvx", "args": ["mcp-for-blender"] } } }
```
Claude Code: `claude mcp add blender -- uvx mcp-for-blender`

Restart the app afterwards. On Windows, give the full path to `uvx.exe` if the app cannot find it.

## Tool names
Tools are named differently in each app. You need these two abilities:
- **Run Python in Blender:** usually `execute_blender_code`. Everything else in this skill goes through it.
- **View an image file:** whichever tool opens a PNG from disk in this app. If there is none, use the MCP server's own screenshot or
  look tool. If you can see no images at all, tell the user, show them the renders and ask them to judge; do not claim it looks right.

Check the connection by running `import bpy; print(bpy.app.version_string, [s.name for s in bpy.data.scenes])`.

## Problems
| Problem | Fix |
|---|---|
| Not connected | Ask the user to open Blender and start the MCP add-on, then try again |
| File not found inside Blender | Blender needs an absolute path on the machine it runs on. Use `r"..."` strings on Windows |
| The sandbox blocks writing files | Write inside the project folder, or ask for permission. Do not work around it |
| A render call times out | Render fewer views or smaller sizes per call |
| `No module named lowpoly_kit` | `lowpoly_kit.py` must lie beside the model script |
| An enum or input name is missing | The Blender version differs from 5.3. Read the valid names from `bpy` and adjust the project's copy of the kit |
