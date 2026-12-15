"""Claude MCP bridge for Nuke: the Nuke side of the nuke plugin's MCP server.

Installed into ~/.nuke/claude_mcp_bridge/ by the plugin's install_bridge.py,
loaded from ~/.nuke/menu.py, which adds Claude > Start / Stop MCP bridge.
Each request runs in Nuke's main thread as one undo step named "Claude".
"""
import contextlib

import nuke

from bridge_core import Bridge


def _main(fn, *args):
    return nuke.executeInMainThreadWithResult(fn, args)


@contextlib.contextmanager
def _undo():
    nuke.Undo.begin("Claude")
    try:
        yield
    finally:
        nuke.Undo.end()


def _namespace():
    ns = {"nuke": nuke}
    try:
        import nukescripts
        ns["nukescripts"] = nukescripts
    except ImportError:
        pass
    return ns


BRIDGE = Bridge("nuke", 54410, _main, _undo, _namespace(), notify=nuke.message)
start, stop, is_running = BRIDGE.start, BRIDGE.stop, BRIDGE.is_running


def add_menu():
    m = nuke.menu("Nuke").addMenu("Claude")
    m.addCommand("Start MCP bridge", "import claude_bridge; claude_bridge.start()")
    m.addCommand("Stop MCP bridge", "import claude_bridge; claude_bridge.stop()")
    m.addCommand("MCP bridge status",
                 "import claude_bridge; nuke.message('Claude MCP bridge: ' + claude_bridge.BRIDGE.status_text())")
    import atexit
    atexit.register(stop)  # removes the token file when Nuke quits
