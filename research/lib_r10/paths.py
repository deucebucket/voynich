"""Repository paths used by lib_r10.  Everything is resolved from this file, so any script can import
lib_r10 from any working directory once the repo root is on sys.path:

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[N]))   # repo root
    import lib_r10 as R
"""
import os
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS10 = BASE / "scripts10"
DATA10 = BASE / "data10"
DATA_R10 = BASE / "data_r10"                      # new control corpora (this package's build script)
CONTROLS_FILE = DATA_R10 / "controls_r10.json"     # large, gitignored; rebuild with python3 -m lib_r10.build_controls
MANIFEST_FILE = DATA_R10 / "manifest_r10.json"     # small, tracked: sha256, counts, seeds, keys

# ledger/sources/ is not in git (third-party files). A worktree usually symlinks it to the main checkout.
# Override with LIB_R10_SOURCES=/path/to/voynich_nu_transliterations.
from voyconfig import get_path  # noqa: E402  (repo root is on sys.path whenever lib_r10 is importable)

_SRC_ROOT = get_path("sources_dir") or BASE / "ledger" / "sources"      # config/local.toml `sources_dir`
SOURCES = pathlib.Path(os.environ.get("LIB_R10_SOURCES") or _SRC_ROOT / "voynich_nu_transliterations")


def ensure_lib10():
    """Put scripts10/ on sys.path and return the lib10 module."""
    if str(SCRIPTS10) not in sys.path:
        sys.path.insert(0, str(SCRIPTS10))
    import lib10  # noqa: E402
    return lib10
