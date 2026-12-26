"""Manual upload of a built workbook to an existing Google Sheet through rclone. Maintainers only.

Nothing here runs automatically and nothing is configured by default: the maintainer names the rclone remote
and the existing sheet (file ID and path inside the remote) on the command line and confirms with --yes.
The upload refuses to run in CI. Before it replaces the sheet it re-runs the privacy check on the file and
confirms that the destination path resolves to exactly the file ID that was given.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path


class UploadError(RuntimeError):
    pass


def _run(args, timeout=300):
    r = subprocess.run(["rclone", *args], capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise UploadError(f"rclone {' '.join(args[:2])} failed: {r.stderr.strip()[-500:]}")
    return r.stdout


def _entries(remote, dest):
    folder, _, name = dest.rpartition("/")
    out = json.loads(_run(["lsjson", f"{remote}:{folder}"]))
    return [e for e in out if e.get("Name") == name]


def upload(xlsx, sheet_id, remote, dest, yes, say=print):
    if os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS"):
        raise UploadError("refusing to run in CI; uploads are a manual maintainer step")
    if not yes:
        raise UploadError("pass --yes to confirm that the sheet's contents should be replaced")
    remote = remote.rstrip(":")
    if not remote:
        raise UploadError("--remote must name an rclone remote you configured")
    if not shutil.which("rclone"):
        raise UploadError("rclone is not installed or not on PATH")
    xlsx = Path(xlsx)
    if not xlsx.is_file():
        raise UploadError(f"{xlsx} does not exist")
    if remote not in _run(["listremotes"]).replace(":", "").split():
        raise UploadError(f"no rclone remote named {remote!r}; configure it with `rclone config` first")
    import openpyxl
    from . import privacy as P
    P.check_workbook(openpyxl.load_workbook(xlsx))
    ids = [e.get("ID") for e in _entries(remote, dest)]
    if ids != [sheet_id]:
        raise UploadError(f"{remote}:{dest} resolves to {ids}, expected exactly [{sheet_id}]; nothing was uploaded")
    _run(["copyto", str(xlsx), f"{remote}:{dest}", "--drive-import-formats", "xlsx",
          "--drive-export-formats", "xlsx", "--ignore-times"])
    ids = [e.get("ID") for e in _entries(remote, dest)]
    if ids != [sheet_id]:
        raise UploadError(f"after upload {dest} resolves to {ids}; expected only {sheet_id}. Check the remote.")
    say("uploaded; the sheet keeps its file ID and sharing")
