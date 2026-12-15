"""Shared by the baseline's own tools: baseline.toml and the per-user folder.

The tools here run from the baseline repo (or a release copy of it), never from
a plugin, so locating the repo from this file's path is correct for them.
"""
import os
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def setup_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def load_baseline(root=REPO):
    with open(Path(root) / "baseline.toml", "rb") as f:
        return tomllib.load(f)


def install_repo(cfg=None):
    """GitHub owner/repo that projects install the plugins from: the release
    repo when baseline.toml names one, else the marketplace (development) repo."""
    cfg = cfg or load_baseline()
    return cfg.get("release", {}).get("repo") or cfg["marketplace"]["repo"]


def config_dir(cfg=None):
    """The per-user folder: projects.toml (registry) and private.toml live here.

    Order: $AGENTIC_CONFIG_DIR, [registry] dir in baseline.toml, then the
    platform's per-user config folder. Never inside the repo: the registry
    lists one person's projects and paths, which a shared baseline must not carry.
    """
    env = os.environ.get("AGENTIC_CONFIG_DIR")
    if env:
        return Path(env).expanduser()
    cfg = cfg or load_baseline()
    explicit = cfg.get("registry", {}).get("dir", "")
    if explicit:
        return Path(explicit).expanduser()
    name = cfg["baseline"]["name"]
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / name
    xdg = os.environ.get("XDG_CONFIG_HOME")
    return (Path(xdg) if xdg else Path.home() / ".config") / name


def load_private(cfg=None):
    """private.toml in the per-user folder, or {} when absent."""
    p = config_dir(cfg) / "private.toml"
    if not p.exists():
        return {}
    with open(p, "rb") as f:
        return tomllib.load(f)
