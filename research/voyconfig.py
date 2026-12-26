"""Path-agnostic locations and deployment settings for every script in this repo.

Nothing machine-specific lives in code.  Resolution order for each value:
  1. environment variable (VOYNICH_<KEY>, upper case)
  2. config/local.toml (git-ignored; copy config/local.example.toml), or the file named by VOYNICH_CONFIG
  3. a path-derived default (repo root from this file, main checkout from the git worktree link)

Typical use in a script (any depth; the bootstrap finds this file by walking up from __file__):

    import sys, pathlib
    sys.path.append(str(next(q for q in pathlib.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
    from voyconfig import repo_root, main_root

Roots
  repo_root()  the checkout this file lives in (tracked code, tracked data, results written by scripts)
  code_root()  where tracked code is read from; repo_root() unless VOYNICH_CODE_ROOT is set
  main_root()  the checkout that holds git-ignored inputs (library/, var/, data10/corpora10.json ...).
               VOYNICH_MAIN, else config main_root, else the main checkout when this is a linked git
               worktree (found from the .git link file), else repo_root().
Settings (get / require): workshop_url, workshop_token_file, images_dir, sources_dir, scratch_dir,
  gdrive_remote, gdrive_dossier_remote, router_url, bonsai_url, public_repo_url, r108_root,
  textura_svg_dir.  See config/local.example.toml.
"""
from __future__ import annotations

import os
import pathlib

try:  # Python 3.11+
    import tomllib as _toml
except ImportError:  # pragma: no cover
    _toml = None

_ROOT = pathlib.Path(__file__).resolve().parent
_LEGACY_MAIN_ENV = ("VOYNICH_MAIN", "VOYNICH_ROOT", "VOYNICH_DATA_ROOT", "VOY_MAIN")
_cache: dict = {}


def repo_root() -> pathlib.Path:
    return _ROOT


def code_root() -> pathlib.Path:
    v = os.environ.get("VOYNICH_CODE_ROOT")
    return pathlib.Path(v) if v else _ROOT


def _worktree_main(root: pathlib.Path):
    """Main checkout of a linked worktree, read from the .git link file (no subprocess)."""
    g = root / ".git"
    if not g.is_file():
        return None
    try:
        line = g.read_text().strip()
        if not line.startswith("gitdir:"):
            return None
        gd = pathlib.Path(line[7:].strip())
        if not gd.is_absolute():
            gd = (root / gd).resolve()
        # <main>/.git/worktrees/<name>
        if gd.parent.name == "worktrees" and gd.parent.parent.name == ".git":
            return gd.parent.parent.parent
    except OSError:
        pass
    return None


def _config() -> dict:
    if "cfg" in _cache:
        return _cache["cfg"]
    cands = []
    if os.environ.get("VOYNICH_CONFIG"):
        cands.append(pathlib.Path(os.environ["VOYNICH_CONFIG"]))
    cands.append(_ROOT / "config" / "local.toml")
    wm = _worktree_main(_ROOT)
    if wm:
        cands.append(wm / "config" / "local.toml")
    cfg: dict = {}
    for p in cands:
        if p.is_file() and _toml is not None:
            with open(p, "rb") as f:
                cfg = _toml.load(f)
            break
    _cache["cfg"] = cfg
    return cfg


def get(key: str, default=None):
    """Environment VOYNICH_<KEY>, then config/local.toml, then default."""
    v = os.environ.get("VOYNICH_" + key.upper())
    if v:
        return v
    v = _config().get(key)
    return default if v in (None, "") else v


def require(key: str):
    v = get(key)
    if v is None:
        raise SystemExit(f"setting '{key}' is not configured: set VOYNICH_{key.upper()} or add `{key}` to "
                         "config/local.toml (copy config/local.example.toml)")
    return v


def get_path(key: str, default=None):
    v = get(key, default)
    return None if v is None else pathlib.Path(str(v)).expanduser()


def main_root() -> pathlib.Path:
    for k in _LEGACY_MAIN_ENV:
        if os.environ.get(k):
            return pathlib.Path(os.environ[k])
    v = _config().get("main_root")
    if v:
        return pathlib.Path(v).expanduser()
    return _worktree_main(_ROOT) or _ROOT


def images_dir() -> pathlib.Path:
    """Manuscript page images (not in git)."""
    return get_path("images_dir") or main_root() / "library" / "manuscripts" / "voynich" / "source"


def scratch_dir() -> pathlib.Path:
    """Disposable work area, git-ignored (var/ in the main checkout)."""
    return get_path("scratch_dir") or main_root() / "var" / "scratch"
