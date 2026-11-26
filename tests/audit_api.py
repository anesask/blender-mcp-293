"""Static check of blender_mcp.py against the running Blender's API.

Run from the repo root:
    blender -b --factory-startup --python tests/audit_api.py

Reports bpy.ops operators, operator keyword arguments, bpy.types names and
node type names that the running Blender does not have. Calls that the addon
only makes behind a version check are listed in KNOWN_GATED and skipped.
"""
import ast
import os
import re
import sys

import bpy

ADDON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender_mcp.py")

KNOWN_GATED = {
    "bpy.types.blendermcp_server",     # attribute the addon sets at runtime
    "bpy.ops.screen.screenshot_area",  # checked with dir() before use
    "bpy.ops.wm.obj_import",           # only used on Blender 4.0+
    "bpy.ops.wm.spz_import",           # World Labs, gated by WORLDLABS_MIN_BLENDER
}


def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


tree = ast.parse(open(ADDON, encoding="utf-8").read())
issues = set()

for node in ast.walk(tree):
    if isinstance(node, ast.Call):
        d = dotted(node.func)
        if d and d.startswith("bpy.ops.") and d.count(".") == 3 and d not in KNOWN_GATED:
            _, _, group, name = d.split(".")
            ops = getattr(bpy.ops, group, None)
            if ops is None or name not in dir(ops):
                issues.add((node.lineno, "missing operator", d))
                continue
            props = set(getattr(ops, name).get_rna_type().properties.keys())
            for kw in node.keywords:
                if kw.arg and kw.arg not in props:
                    issues.add((node.lineno, "unknown operator argument", f"{d}({kw.arg}=)"))
    elif isinstance(node, ast.Attribute):
        d = dotted(node)
        if d and d.startswith("bpy.types.") and d.count(".") == 2 and d not in KNOWN_GATED:
            if not hasattr(bpy.types, d.split(".")[2]):
                issues.add((node.lineno, "missing type", d))
    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
        if re.fullmatch(r"(ShaderNode|GeometryNode|CompositorNode|TextureNode|FunctionNode|NodeSocket)\w+", node.value):
            if not hasattr(bpy.types, node.value):
                issues.add((node.lineno, "missing node type", node.value))

for lineno, kind, what in sorted(issues):
    print(f"ISSUE line {lineno}: {kind}: {what}")
print(f"{len(issues)} issue(s) found (Blender {bpy.app.version_string})")
sys.exit(1 if issues else 0)
