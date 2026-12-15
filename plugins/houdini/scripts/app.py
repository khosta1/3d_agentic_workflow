"""Houdini, as seen by the shared mcp_server.py."""
NAME = "houdini"
LABEL = "Houdini"
START_HINT = ("In Houdini, use the menu Claude > Start MCP bridge (or, headless: "
              "hython -c \"import claude_bridge; claude_bridge.serve()\"), then try again.")
RUN_NAMESPACE_NOTE = "`hou` is already imported."
STATUS_CODE = "'Bridge OK. Houdini %s, hip: %s, UI: %s' % (hou.applicationVersionString(), hou.hipFile.path(), hou.isUIAvailable())"
INSTRUCTIONS = ("Controls the user's Houdini session. If a tool says the bridge is not running, ask the "
                "user to choose Claude > Start MCP bridge in Houdini. Read houdini_scene before editing; "
                "lay out new nodes (node.moveToGoodPosition()); each call is one undo step. Cooking "
                "heavy networks blocks Houdini until it finishes.")

SCENE_CODE = r'''
import json as _json
def _node(n, parms):
    d = {"path": n.path(), "type": n.type().nameWithCategory(),
         "inputs": [i.path() if i else None for i in n.inputs()]}
    try:
        d["flags"] = {"display": n.isDisplayFlagSet(), "render": n.isRenderFlagSet(), "bypass": n.isBypassed()}
    except AttributeError:
        pass
    if n.errors():
        d["errors"] = list(n.errors())
    if parms:
        d["parms"] = {p.name(): p.valueAsData() if hasattr(p, "valueAsData") else str(p.eval())
                      for p in n.parms() if not p.isAtDefault() and not p.isHidden()}
    return d
_root = hou.node(%(root)r) or hou.node("/obj")
_nodes = list(_root.allSubChildren()) if %(recursive)r else list(_root.children())
_json.dumps({"hip": hou.hipFile.path(), "frame": hou.frame(), "fps": hou.fps(),
             "range": list(hou.playbar.frameRange()), "root": _root.path(),
             "nodes": [_node(n, %(parms)r) for n in _nodes[:%(limit)d]],
             "truncated": len(_nodes) > %(limit)d}, default=str)
'''

TOOLS = [{
    "name": "houdini_scene",
    "description": ("Describe the Houdini scene under a network path (default /obj): hip file, frame, "
                    "and each node with its type, inputs, flags, errors and non-default parameters. "
                    "Read this before editing."),
    "inputSchema": {"type": "object", "properties": {
        "root": {"type": "string", "description": "Network path to list, e.g. /obj/geo1 or /stage. Default /obj."},
        "recursive": {"type": "boolean", "description": "Include every node below, not only direct children. Default false."},
        "include_parms": {"type": "boolean", "description": "Include non-default parameter values. Default true."},
        "limit": {"type": "integer", "description": "Maximum nodes returned. Default 300."}}},
    "code": lambda a: SCENE_CODE % {"root": a.get("root") or "/obj", "recursive": bool(a.get("recursive", False)),
                                    "parms": bool(a.get("include_parms", True)), "limit": int(a.get("limit") or 300)},
}]
