"""Locations and public link helpers for the reproduction kit."""
import subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
RESEARCH = KIT / "research"
ROUNDS = KIT / "rounds"
OUT_DIR = KIT / "ledger_tool" / "out"
GH = "https://github.com/deucebucket/voynich"


def git_ref(kit=KIT):
    """The kit's current commit (full SHA) when the kit is a git checkout, else 'main'."""
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=kit, stderr=subprocess.DEVNULL, timeout=20)
        sha = out.decode().strip()
        return sha if len(sha) >= 40 else "main"
    except Exception:
        return "main"


def blob(ref, path):
    return f"{GH}/blob/{ref}/{path}"


def tree(ref, path):
    return f"{GH}/tree/{ref}/{path}"
