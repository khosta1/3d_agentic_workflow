"""Shared shell for the generated views (roadmap, charts, architecture).

Every view is one self-contained HTML file in docs/views/ (gitignored): no
server, no network, no script library. It opens from a file manager on any
machine, and it is rebuilt rather than edited — so every page carries a
provenance footer saying what it was built from, when, at which commit. A
view that cannot say where it came from is a stale doc with better styling.
"""
import datetime
import html
from pathlib import Path

from _common import git

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#e9eef1);
--mute:light-dark(#4a5560,#a9b6bf);--red:light-dark(#e3120b,#ff5a4f);--slate:light-dark(#2e6f8e,#7fb8d4);
--panel:light-dark(#e3ecf0,#18262e);--rule:light-dark(#c9d4da,#2c3b44);--ok:light-dark(#2e7d4f,#6cc596);
--warn:light-dark(#a35a00,#f0b35a)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:clamp(20px,4vw,48px) max(5vw,16px)}
h1,h2,h3{font-family:Georgia,"Source Serif 4",serif;font-weight:600;line-height:1.1;margin:0 0 .45em}
h1{font-size:clamp(28px,4.5vw,44px)}h2{font-size:clamp(22px,3vw,30px);margin-top:1.6em}h3{font-size:19px;margin-top:1.2em}
.tab{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:13px;padding:3px 9px}
.note,small{font-size:13.5px;color:var(--mute)}
p,li{max-width:75ch}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:8px 12px 8px 0;border-top:1px solid var(--rule)}
th{border-top:2px solid var(--ink)}
code{font:13.5px/1.5 ui-monospace,Consolas,monospace;overflow-wrap:anywhere}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));border-top:2px solid var(--ink);margin:20px 0}
.figs div{padding:10px 14px 4px 0}.figs b{display:block;font:600 36px/1 Georgia,serif}
.tag{display:inline-block;font-size:12.5px;font-weight:600;padding:0 6px;margin:1px 2px 1px 0;white-space:nowrap;border:1px solid var(--rule)}
.t-done{background:var(--ok);color:#fff;border-color:var(--ok)}.t-ask{background:var(--red);color:#fff;border-color:var(--red)}
.t-plan{background:var(--slate);color:#fff;border-color:var(--slate)}.t-bug{background:var(--warn);color:#fff;border-color:var(--warn)}
.panel{background:var(--panel);padding:14px 18px}
svg{display:block;max-width:100%;height:auto}
footer{margin-top:48px;border-top:1px solid var(--rule);padding-top:10px}
a{color:var(--slate)}
"""


def provenance(root, sources, tool):
    head = (git(root, "rev-parse", "--short", "HEAD") or "no git").strip()
    dirty = " + uncommitted changes" if git(root, "status", "--porcelain") else ""
    when = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    src = ", ".join(sources) if sources else "nothing"
    return (f"Built by <code>{html.escape(tool)}</code> on {when} from {html.escape(src)} "
            f"at commit <code>{html.escape(head)}</code>{dirty}. Generated: rebuild it, never edit it.")


def page(title, tab, body, root, sources, tool, css=""):
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        f"<title>{html.escape(title)}</title><style>{CSS}{css}</style></head><body><main>"
        f"<span class=\"tab\">{html.escape(tab)}</span>\n<h1>{html.escape(title)}</h1>\n{body}\n"
        f"<footer class=\"note\">{provenance(root, sources, tool)}</footer></main></body></html>\n"
    )


def write(root, name, text):
    out = Path(root) / "docs" / "views" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return out


def esc(s):
    return html.escape(str(s))
