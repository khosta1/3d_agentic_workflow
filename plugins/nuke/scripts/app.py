"""Nuke, as seen by the shared mcp_server.py."""
NAME = "nuke"
LABEL = "Nuke"
START_HINT = "In Nuke, use the menu Claude > Start MCP bridge, then try again."
RUN_NAMESPACE_NOTE = "`nuke` and `nukescripts` are already imported."
STATUS_CODE = "'Bridge OK. Nuke %s, script: %s' % (nuke.NUKE_VERSION_STRING, nuke.root().name())"
INSTRUCTIONS = ("Controls the user's open Nuke session. If a tool says the bridge is not running, "
                "ask the user to choose Claude > Start MCP bridge in Nuke. Read nuke_graph before "
                "editing; place new nodes near related ones; each call is one undo step.")

GRAPH_CODE = r'''
import json as _json
def _graph(group, selected_only, knobs):
    out = []
    with group:
        nodes = nuke.selectedNodes() if selected_only else nuke.allNodes()
    for n in nodes:
        d = {"name": n.fullName(), "class": n.Class(),
             "inputs": [(n.input(i).fullName() if n.input(i) else None) for i in range(n.inputs())],
             "pos": [n.xpos(), n.ypos()]}
        if n.knob("disable") is not None and n["disable"].value():
            d["disabled"] = True
        if knobs:
            d["knobs"] = n.writeKnobs(nuke.WRITE_NON_DEFAULT_ONLY | nuke.TO_SCRIPT | nuke.TO_VALUE).strip()
        out.append(d)
    return out
_root = nuke.root()
_json.dumps({
    "script": _root.name(),
    "frame_range": [_root.firstFrame(), _root.lastFrame()],
    "current_frame": nuke.frame(),
    "format": _root.format().name() or "%%dx%%d" %% (_root.format().width(), _root.format().height()),
    "nodes": _graph(nuke.toNode(%(group)r) if %(group)r else _root, %(selected)r, %(knobs)r),
})
'''

TOOLS = [{
    "name": "nuke_graph",
    "description": ("Describe the open Nuke script: path, frame range, format, and every node with "
                    "its class, inputs (by input number), position and non-default knob values. "
                    "Read this before editing the script."),
    "inputSchema": {"type": "object", "properties": {
        "selected_only": {"type": "boolean", "description": "Only the selected nodes. Default false."},
        "include_knobs": {"type": "boolean", "description": "Include non-default knob values. Default true."},
        "group": {"type": "string", "description": "Full name of a Group/gizmo to list inside, instead of the root."}}},
    "code": lambda a: GRAPH_CODE % {"group": a.get("group") or "",
                                    "selected": bool(a.get("selected_only", False)),
                                    "knobs": bool(a.get("include_knobs", True))},
}]
