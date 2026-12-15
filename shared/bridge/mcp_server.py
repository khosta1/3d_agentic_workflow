#!/usr/bin/env python3
"""MCP server (stdio, standard library only) for one app's Claude bridge.

The app is described by app.py next to this file: NAME, LABEL, START_HINT,
INSTRUCTIONS, STATUS_CODE and TOOLS (extra tools, each with a `code(args)`
function returning the Python to run in the app). Every app also gets
`<name>_run` (run Python) and `<name>_status`.

The server never starts the app or the bridge: the user starts the bridge from
the app's menu, and until then every tool answers with START_HINT, so Claude
can tell the user what to do instead of failing obscurely.

Source: shared/bridge/ of the baseline; overwritten by tools/sync_shared.py.
"""
import json
import os
import socket
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app  # noqa: E402

TIMEOUT = 300
INFO_FILE = os.path.join(os.path.expanduser("~"), ".claude-bridges", app.NAME + ".json")
NOT_RUNNING = "The %s bridge is not running. %s" % (app.LABEL, app.START_HINT)

BASE_TOOLS = [
    {
        "name": app.NAME + "_run",
        "description": (
            "Run Python inside the user's open %s session through the Claude bridge. %s "
            "Variables persist between calls. Printed output is returned, and so is the value "
            "of a final expression, like the script editor. Each call is one undo step."
            % (app.LABEL, app.RUN_NAMESPACE_NOTE)),
        "inputSchema": {"type": "object",
                        "properties": {"code": {"type": "string", "description": "Python code to run in %s." % app.LABEL}},
                        "required": ["code"]},
        "code": lambda a: a.get("code", ""),
    },
    {
        "name": app.NAME + "_status",
        "description": "Check whether the %s bridge is running, and which version and file are open." % app.LABEL,
        "inputSchema": {"type": "object", "properties": {}},
        "code": lambda a: app.STATUS_CODE,
    },
]
TOOLS = BASE_TOOLS + app.TOOLS
BY_NAME = {t["name"]: t for t in TOOLS}


def bridge(code):
    try:
        with open(INFO_FILE) as f:
            info = json.load(f)
    except (OSError, ValueError):
        return None, NOT_RUNNING
    try:
        with socket.create_connection((info["host"], info["port"]), timeout=TIMEOUT) as s:
            s.sendall((json.dumps({"token": info["token"], "code": code}) + "\n").encode("utf-8"))
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
    except ConnectionRefusedError:
        return None, NOT_RUNNING + " (%s may have closed without stopping it.)" % app.LABEL
    except socket.timeout:
        return None, ("%s did not answer within %d s: a render, a long cook or a modal dialog "
                      "is blocking its main thread." % (app.LABEL, TIMEOUT))
    except OSError as e:
        return None, "Could not reach the %s bridge: %s" % (app.LABEL, e)
    try:
        return json.loads(buf), None
    except ValueError:
        return None, "The %s bridge sent an unreadable reply." % app.LABEL


def format_reply(reply):
    parts = []
    if reply.get("stdout"):
        parts.append(reply["stdout"].rstrip("\n"))
    if reply.get("result") is not None:
        parts.append(reply["result"])
    if reply.get("error"):
        parts.append(reply["error"].rstrip("\n"))
    return "\n".join(parts) or "(done, no output)"


def call_tool(name, args):
    tool = BY_NAME.get(name)
    if tool is None:
        return "Unknown tool: %s" % name, True
    reply, err = bridge(tool["code"](args))
    if err:
        return err, True
    return format_reply(reply), not reply.get("ok", False)


def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        method, mid = msg.get("method"), msg.get("id")
        if mid is None:
            continue  # notification
        params = msg.get("params") or {}
        if method == "initialize":
            result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                      "capabilities": {"tools": {}},
                      "serverInfo": {"name": app.NAME + "-bridge", "version": "1.0"},
                      "instructions": app.INSTRUCTIONS}
        elif method == "tools/list":
            result = {"tools": [{k: v for k, v in t.items() if k != "code"} for t in TOOLS]}
        elif method == "tools/call":
            text, is_error = call_tool(params.get("name"), params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": text}], "isError": is_error}
        elif method == "ping":
            result = {}
        else:
            send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found: %s" % method}})
            continue
        send({"jsonrpc": "2.0", "id": mid, "result": result})


if __name__ == "__main__":
    main()
