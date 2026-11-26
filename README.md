# Blender MCP for Blender 2.93

An unofficial port of [blender-mcp](https://github.com/ahujasid/blender-mcp) by Siddharth Ahuja that runs on **Blender 2.93 LTS**.

The upstream addon requires Blender 3.0 or newer. Blender 2.93 ships Python 3.9, so the upstream file fails to load at all. This port fixes that and patches the few Blender API calls that changed after 2.93, so Claude (or any MCP client) can drive Blender 2.93 on older hardware.

Based on upstream addon version 2.0 (protocol 16). Use it with the `blender-mcp` server version **2.0.0**.

## What changed from upstream

| Area | Upstream | This port |
| --- | --- | --- |
| Python syntax | `match` statements (Python 3.10+) | Rewritten as `if/elif` for Python 3.9 |
| Minimum Blender | 3.0 | 2.93 |
| glTF / FBX export | Passes options newer exporters have | Only passes options the running exporter supports |
| Viewport screenshot | `GPUOffScreen.texture_color`, `context.temp_override` (3.x) | Falls back to `bgl` readback and old style context override dicts |
| Self-update | Downloads the latest upstream `addon.py` | Disabled, because upstream builds do not run on 2.93 |

Every change in `blender_mcp.py` is marked with a `[2.93 compat]` or `[2.93 port]` comment.

## Install

### 1. Install the addon in Blender

1. Download `blender_mcp.py` from this repo.
2. In Blender 2.93 open **Edit > Preferences > Add-ons > Install...** and pick the file.
3. Enable **Interface: MCP for Blender**.
4. In the 3D Viewport press **N**, open the **BlenderMCP** tab and click **Connect to Claude**.

### 2. Install uv

The MCP server runs through `uvx`. On Windows:

```powershell
winget install --id astral-sh.uv -e
```

On macOS / Linux see the [uv install guide](https://docs.astral.sh/uv/getting-started/installation/).

> Windows tip: if `uv` comes from a pyenv shim, it fails with "No global/local python version has been set". Install the standalone uv above and use the full path to `uvx.exe`.

### 3. Add the MCP server to your client

Claude Code:

```bash
claude mcp add blender --scope user -- uvx blender-mcp==2.0.0
```

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp==2.0.0"]
    }
  }
}
```

Pinning `2.0.0` matters: a newer server may expect a newer addon protocol than this port provides.

## Compatibility

Tested on Blender 2.93.0, Windows 11.

| Feature | Status |
| --- | --- |
| Addon loads, registers, unregisters | Tested |
| Scene info, object info, world snapshot, scene item listing | Tested |
| Run Python code in Blender | Tested |
| Node type descriptions, bpy API lookup | Tested |
| Export scene to GLB and FBX | Tested |
| Poly Haven: categories, search, previews, HDRIs, textures, models, apply texture | Tested |
| Sidebar panel, start / stop server, Claude connection | Tested in the GUI |
| Viewport screenshot, click to pick object | Tested in the GUI |
| Hyper3D Rodin, Hunyuan3D, Tripo, Meshy, Sketchfab, Poly Pizza | Not tested (need API keys). They import results as glTF / OBJ, which work on 2.93 |
| World Labs (Gaussian splats) | Not supported. Needs a newer Blender; the addon reports this instead of failing |
| Premium features | Not tested |

If something breaks on 2.93, please open an issue with the Blender console output.

## Running the tests

The socket server cannot start in background mode, so the tests call the addon's command handlers directly in a headless Blender:

```bash
blender -b --factory-startup --python tests/run_tests.py
blender -b --factory-startup --python tests/run_tests.py -- --online   # also tests Poly Haven
blender -b --factory-startup --python tests/audit_api.py               # checks API calls against this Blender
```

## Credits and license

All original work is by [Siddharth Ahuja](https://github.com/ahujasid) and the blender-mcp contributors. This port only adds Blender 2.93 compatibility. It is not affiliated with or endorsed by the upstream project or the Blender Foundation.

MIT License, see [LICENSE](LICENSE).
