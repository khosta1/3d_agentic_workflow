"""Blender, as seen by the shared mcp_server.py."""
NAME = "blender"
LABEL = "Blender"
START_HINT = "In Blender, use the menu Claude > Start MCP bridge (top bar), then try again."
RUN_NAMESPACE_NOTE = "`bpy`, `mathutils` and `bmesh` are already imported."
STATUS_CODE = "'Bridge OK. Blender %s, file: %s' % (bpy.app.version_string, bpy.data.filepath or '(unsaved)')"
INSTRUCTIONS = ("Controls the user's open Blender session. If a tool says the bridge is not running, ask "
                "the user to choose Claude > Start MCP bridge in Blender's top bar. Read blender_scene "
                "before editing; prefer bpy.data over bpy.ops (operators depend on the UI context); "
                "each call is one undo step.")

SCENE_CODE = r'''
import json as _json
_s = bpy.context.scene
def _obj(o, props):
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
         "location": list(o.location), "rotation": list(o.rotation_euler), "scale": list(o.scale),
         "visible": o.visible_get(), "collections": [c.name for c in o.users_collection]}
    if o.data is not None and hasattr(o.data, "name"):
        d["data"] = o.data.name
    if o.type == "MESH":
        d["verts"] = len(o.data.vertices); d["faces"] = len(o.data.polygons)
    if o.material_slots:
        d["materials"] = [m.material.name if m.material else None for m in o.material_slots]
    if o.modifiers:
        d["modifiers"] = [m.type + ":" + m.name for m in o.modifiers]
    if props and o.keys():
        d["props"] = {k: str(o[k]) for k in o.keys()}
    return d
_objs = [o for o in _s.objects if (not %(selected)r or o.select_get())]
_json.dumps({"file": bpy.data.filepath, "scene": _s.name, "frame": _s.frame_current,
             "range": [_s.frame_start, _s.frame_end], "render": _s.render.engine,
             "objects": [_obj(o, %(props)r) for o in _objs[:%(limit)d]],
             "truncated": len(_objs) > %(limit)d})
'''

TOOLS = [{
    "name": "blender_scene",
    "description": ("Describe the open Blender scene: file, frame range, render engine, and each object "
                    "with type, parent, transform, collections, mesh size, materials and modifiers. "
                    "Read this before editing."),
    "inputSchema": {"type": "object", "properties": {
        "selected_only": {"type": "boolean", "description": "Only selected objects. Default false."},
        "include_props": {"type": "boolean", "description": "Include custom properties. Default false."},
        "limit": {"type": "integer", "description": "Maximum objects returned. Default 300."}}},
    "code": lambda a: SCENE_CODE % {"selected": bool(a.get("selected_only", False)),
                                    "props": bool(a.get("include_props", False)), "limit": int(a.get("limit") or 300)},
}]
