"""Headless smoke tests for the Blender 2.93 port.

Run from the repo root:
    blender -b --factory-startup --python tests/run_tests.py
    blender -b --factory-startup --python tests/run_tests.py -- --online

--online also exercises the free Poly Haven integration (needs internet).
The socket server cannot start in background mode, so the tests call the
command handlers directly, which covers the same bpy code paths.
"""
import importlib.util
import json
import os
import sys
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(os.path.dirname(HERE), "blender_mcp.py")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

spec = importlib.util.spec_from_file_location("blender_mcp_port", ADDON)
mod = importlib.util.module_from_spec(spec)
sys.modules["blender_mcp_port"] = mod
spec.loader.exec_module(mod)
mod.register()

server = mod.BlenderMCPServer()
out_dir = tempfile.mkdtemp(prefix="blender_mcp_293_tests_")
results = []


def run(name, params=None):
    try:
        r = server.execute_command({"type": name, "params": params or {}})
    except Exception as e:  # pragma: no cover
        results.append((name, False, repr(e)))
        return None
    inner = r.get("result")
    ok = r.get("status") == "success" and not (isinstance(inner, dict) and "error" in inner)
    results.append((name, ok, json.dumps(r, default=str)[:160]))
    return r


SPHERE_CODE = (
    "import bpy\n"
    "bpy.ops.mesh.primitive_uv_sphere_add(location=(2, 0, 0))\n"
    "print(bpy.context.active_object.name)\n"
)

run("get_scene_info")
run("get_world_state_snapshot")
run("get_addon_info")
run("get_object_info", {"name": "Cube"})
run("list_scene_items")
run("execute_code", {"code": SPHERE_CODE})
run("get_object_info", {"name": "Sphere"})
run("describe_node_type", {"bl_idname": "ShaderNodeBsdfPrincipled"})
run("bpy_api_lookup", {"query": "bpy.types.Object"})
run("drain_human_activity")
run("get_telemetry_consent")
run("get_polyhaven_status")
run("export_scene", {"filepath": os.path.join(out_dir, "scene.glb")})
run("export_scene", {"filepath": os.path.join(out_dir, "scene.fbx"), "format": "fbx"})

if "--online" in ARGS:
    bpy.context.scene.blendermcp_use_polyhaven = True
    run("get_polyhaven_categories", {"asset_type": "hdris"})
    run("search_polyhaven_assets", {"asset_type": "textures"})
    run("get_polyhaven_asset_preview", {"asset_id": "brick_wall_001"})
    run("download_polyhaven_asset", {"asset_id": "kloppenheim_06", "asset_type": "hdris", "resolution": "1k"})
    run("download_polyhaven_asset", {"asset_id": "brick_wall_001", "asset_type": "textures", "resolution": "1k"})
    run("set_texture", {"object_name": "Cube", "texture_id": "brick_wall_001"})
    run("download_polyhaven_asset", {"asset_id": "rock_moss_set_01", "asset_type": "models", "resolution": "1k"})

mod.unregister()

failed = [r for r in results if not r[1]]
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else ": " + detail))
print(f"\n{len(results) - len(failed)}/{len(results)} passed (Blender {bpy.app.version_string})")
sys.exit(1 if failed else 0)
