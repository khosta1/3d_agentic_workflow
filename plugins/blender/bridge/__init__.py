"""Claude MCP bridge for Blender (an add-on): the Blender side of the blender plugin's MCP server.

Installed into Blender's user add-ons folder as the package claude_mcp_bridge
by the plugin's install_bridge.py. Adds a Claude menu to the top bar.

Blender's Python API may only be used on the main thread, so requests from
the socket thread are queued and run by a timer (every 50 ms) on the main
thread, each followed by an undo push named "Claude". In background mode
(blender -b) there is no timer loop: serve() blocks and runs them itself.
"""
import contextlib
import queue
import threading

import bpy

from . import bridge_core

bl_info = {
    "name": "Claude MCP bridge",
    "description": "Lets Claude Code read and edit this Blender session over a local MCP bridge",
    "author": "the blender plugin of the baseline",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "Top bar > Claude",
    "category": "Development",
}

_jobs = queue.Queue()


def _main(fn, *args):
    if threading.current_thread() is threading.main_thread():
        return fn(*args)
    done, box = threading.Event(), {}
    _jobs.put((fn, args, done, box))
    done.wait()
    return box["result"]


def _pump():
    while not _jobs.empty():
        fn, args, done, box = _jobs.get()
        try:
            box["result"] = fn(*args)
        except Exception as e:  # run_code already catches; this is the last guard
            box["result"] = {"ok": False, "stdout": "", "result": None, "error": repr(e)}
        done.set()
    return 0.05


@contextlib.contextmanager
def _undo():
    yield
    try:
        bpy.ops.ed.undo_push(message="Claude")
    except Exception:
        pass  # no undo stack in background mode


def _namespace():
    import bmesh
    import mathutils
    return {"bpy": bpy, "bmesh": bmesh, "mathutils": mathutils, "C": bpy.context, "D": bpy.data}


BRIDGE = bridge_core.Bridge("blender", 54412, _main, _undo, _namespace())


def start():
    if BRIDGE.start() and not bpy.app.timers.is_registered(_pump):
        bpy.app.timers.register(_pump, persistent=True)


def stop():
    BRIDGE.stop()
    if bpy.app.timers.is_registered(_pump):
        bpy.app.timers.unregister(_pump)


def serve():
    """blender -b --python-expr "import claude_mcp_bridge as b; b.serve()": block until Ctrl+C."""
    if not BRIDGE.start():
        return
    try:
        while True:
            try:
                fn, args, done, box = _jobs.get(timeout=1)
            except queue.Empty:
                continue
            box["result"] = fn(*args)
            done.set()
    except KeyboardInterrupt:
        pass
    finally:
        BRIDGE.stop()


class CLAUDE_OT_start(bpy.types.Operator):
    bl_idname = "claude.mcp_start"
    bl_label = "Start MCP bridge"

    def execute(self, context):
        start()
        self.report({"INFO"}, "Claude MCP bridge: " + BRIDGE.status_text())
        return {"FINISHED"}


class CLAUDE_OT_stop(bpy.types.Operator):
    bl_idname = "claude.mcp_stop"
    bl_label = "Stop MCP bridge"

    def execute(self, context):
        stop()
        self.report({"INFO"}, "Claude MCP bridge: stopped")
        return {"FINISHED"}


class CLAUDE_MT_menu(bpy.types.Menu):
    bl_idname = "CLAUDE_MT_menu"
    bl_label = "Claude"

    def draw(self, context):
        self.layout.operator(CLAUDE_OT_start.bl_idname)
        self.layout.operator(CLAUDE_OT_stop.bl_idname)
        self.layout.label(text="Bridge: " + BRIDGE.status_text())


def _draw_topbar(self, context):
    self.layout.menu(CLAUDE_MT_menu.bl_idname)


_classes = (CLAUDE_OT_start, CLAUDE_OT_stop, CLAUDE_MT_menu)


def register():
    for c in _classes:
        bpy.utils.register_class(c)
    bpy.types.TOPBAR_MT_editor_menus.append(_draw_topbar)


def unregister():
    stop()
    bpy.types.TOPBAR_MT_editor_menus.remove(_draw_topbar)
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)
