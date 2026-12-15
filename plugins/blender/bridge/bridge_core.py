"""Claude MCP bridge, the part that runs inside the app (shared by every app).

Started and stopped by hand from the app's menu. While running it listens on
127.0.0.1 only and needs the random token it writes to
~/.claude-bridges/<app>.json (readable only by this user, new each start). The
MCP server (scripts/mcp_server.py of the app's plugin) reads that file.

Protocol: one JSON line in  {"token": str, "code": str}
          one JSON line out {"ok": bool, "stdout": str, "result": str|None, "error": str|None}

The app adapter (claude_bridge.py) supplies what differs per app: how to run
a function on the app's main thread, the undo grouping, the names put in the
namespace, how to show a message. Source: shared/bridge/ of the baseline;
this copy is overwritten by tools/sync_shared.py.
"""
import ast
import contextlib
import io
import json
import os
import secrets
import socketserver
import threading
import traceback

HOST = "127.0.0.1"
MAX_REQUEST = 16 * 1024 * 1024


def info_path(app):
    return os.path.join(os.path.expanduser("~"), ".claude-bridges", app + ".json")


class Bridge:
    def __init__(self, app, port, run_in_main, undo, namespace, notify=print):
        self.app = app
        self.port = int(os.environ.get(app.upper() + "_CLAUDE_BRIDGE_PORT", port))
        self.run_in_main = run_in_main      # fn(callable, *args) -> result, on the app's main thread
        self.undo = undo                    # () -> context manager grouping one undo step
        self.namespace = dict(namespace)    # names available to the code, kept between calls
        self.notify = notify
        self.server = None
        self.token = None

    # -- running code -----------------------------------------------------
    def run_code(self, code):
        """Like the app's script editor: the value of a final expression is returned."""
        out = io.StringIO()
        result = None
        try:
            tree = ast.parse(code, "<claude>", "exec")
            last = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last = ast.Expression(tree.body.pop().value)
            with self.undo():
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                    exec(compile(tree, "<claude>", "exec"), self.namespace)
                    if last is not None:
                        value = eval(compile(last, "<claude>", "eval"), self.namespace)
                        if value is not None:
                            result = value if isinstance(value, str) else repr(value)
        except Exception:
            return {"ok": False, "stdout": out.getvalue(), "result": None,
                    "error": traceback.format_exc()}
        return {"ok": True, "stdout": out.getvalue(), "result": result, "error": None}

    def handle_line(self, line):
        try:
            req = json.loads(line)
        except ValueError:
            return {"ok": False, "error": "bad request (expected one JSON line)"}
        if not isinstance(req, dict) or not secrets.compare_digest(
                str(req.get("token", "")), self.token or ""):
            return {"ok": False, "error": "bad token"}
        return self.run_in_main(self.run_code, str(req.get("code", "")))

    # -- server -------------------------------------------------------------
    def is_running(self):
        return self.server is not None

    def start(self):
        if self.server is not None:
            self.notify("Claude MCP bridge is already running on port %d." % self.port)
            return False
        bridge = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                reply = bridge.handle_line(self.rfile.readline(MAX_REQUEST))
                self.wfile.write((json.dumps(reply) + "\n").encode("utf-8"))

        class Server(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True

        self.token = secrets.token_hex(24)
        try:
            self.server = Server((HOST, self.port), Handler)
        except OSError as e:
            self.server = None
            self.notify("Claude MCP bridge could not start on port %d:\n%s\n"
                        "Another session may run it; set %s_CLAUDE_BRIDGE_PORT to use another port."
                        % (self.port, e, self.app.upper()))
            return False
        path = info_path(self.app)
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump({"host": HOST, "port": self.port, "token": self.token, "pid": os.getpid()}, f)
        threading.Thread(target=self.server.serve_forever, name="claude_bridge", daemon=True).start()
        print("Claude MCP bridge: listening on %s:%d" % (HOST, self.port))
        return True

    def stop(self):
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.token = None
        try:
            os.remove(info_path(self.app))
        except OSError:
            pass
        print("Claude MCP bridge: stopped")

    def status_text(self):
        return ("running on port %d" % self.port) if self.is_running() else "stopped"
