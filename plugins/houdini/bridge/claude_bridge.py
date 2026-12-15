"""Claude MCP bridge for Houdini: the Houdini side of the houdini plugin's MCP server.

Installed as a Houdini package by the plugin's install_bridge.py: the package
puts this folder on PYTHONPATH and HOUDINI_PATH, so MainMenuCommon.xml here
adds Claude > Start / Stop MCP bridge to the main menu.

In the UI, each request runs on Houdini's main thread (hdefereval) as one
undo group named "Claude". In hython there is no event loop: serve() blocks
and runs requests one at a time on the calling thread.
"""
import contextlib
import threading

import hou

from bridge_core import Bridge

_lock = threading.Lock()


def _main(fn, *args):
    if hou.isUIAvailable():
        import hdefereval
        return hdefereval.executeInMainThreadWithResult(fn, *args)
    with _lock:  # hython: no main loop to defer to; one request at a time
        return fn(*args)


def _undo():
    try:
        return hou.undos.group("Claude")
    except Exception:
        return contextlib.nullcontext()


def _notify(msg):
    if hou.isUIAvailable():
        hou.ui.displayMessage(msg)
    else:
        print(msg)


BRIDGE = Bridge("houdini", 54411, _main, _undo, {"hou": hou}, notify=_notify)
start, stop, is_running = BRIDGE.start, BRIDGE.stop, BRIDGE.is_running


def serve():
    """hython: start and block until Ctrl+C."""
    import time
    if not BRIDGE.start():
        return
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        BRIDGE.stop()


def status():
    _notify("Claude MCP bridge: " + BRIDGE.status_text())


import atexit  # noqa: E402

atexit.register(BRIDGE.stop)  # removes the token file when Houdini quits
