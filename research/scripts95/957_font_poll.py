#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 7: keep the font in step with Owner's ratings and repairs.

Every CYCLE seconds (default 15 min) for up to HOURS: read the workshop's font votes and font repairs (agent API,
127.0.0.1:8461).  When either changed since the last successful batch (or the last batch failed part-way):
  955 collect (lock +1, resolve picks, record -1 rebuilds) -> 956 apply (hand repairs) -> 952 build (six families)
  -> 953 sheets -> 955 pack + publish (statuses, version + 1 for rebuilt / repaired glyphs)
  -> one PR with results95/font_v3 + scripts95 (merge) -> dashboard sync -> check that the manuscript font's sha256
  equals the built VoynichWorkshop_dashboard.ttf.
Connection errors (the workshop restarting during a deploy) are retried with backoff (1, 2, 4 ... 15 min); a batch
that fails part-way is redone whole on the next try.  State: results95/work/poll_state.json; log: --log.
Usage: python3 scripts95/957_font_poll.py --pr-tree DIR --ws-tree DIR --main DIR [--hours 72] [--cycle 900] [--once]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get, require  # noqa: E402  (portability: no hard-coded paths)
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
STATE = BASE / "results95" / "work" / "poll_state.json"
API = require("workshop_url")


def log(msg):
    line = time.strftime("%Y-%m-%dT%H:%M:%S ") + msg
    print(line, flush=True)


def api(path, tok):
    req = urllib.request.Request(API + path, headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


def sig(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def run(cmd, cwd, env=None, retries=1):
    for i in range(retries):
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, shell=isinstance(cmd, str))
        tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
        log(f"  {cmd if isinstance(cmd, str) else ' '.join(cmd)[:120]} -> {p.returncode} {' | '.join(t[:160] for t in tail)}")
        if p.returncode == 0:
            return p.stdout
        if i + 1 < retries:
            time.sleep(min(900, 60 * 2 ** i))
    raise RuntimeError(f"failed: {cmd}")


def borrowed_chars(slug):
    """characters (ASCII EVA letters and PUA code points the font maps) whose glyph is not this hand's own master."""
    from fontTools.ttLib import TTFont
    br = json.loads((BASE / "results95/font_v3/build_report.json").read_text())["families"][slug]
    hand = br["hand"]
    f = TTFont(str(BASE / f"results95/font_v3/fonts/{slug}/{slug}.ttf"))
    out = []
    for cp, g in sorted(f.getBestCmap().items()):
        src = br["sources"].get(g)
        if src is None:
            continue                                # spaces, digits, markup
        if f"hand-{hand}" not in str(src) and (cp < 0xF0000):
            out.append(chr(cp))
    return "".join(out)


def publish_variants(tok):
    """every family as a workshop font variant (default = unified, hand_1..hand_5), each hand font with the characters
    it borrows (the workshop tints them in 'read as one scribe' mode)."""
    import urllib.parse
    for slug, var, hand in [("VoynichWorkshop", "default", None)] + [(f"VoynichWorkshop-Hand{h}", f"hand_{h}", h) for h in "12345"]:
        data = (BASE / f"results95/font_v3/fonts/{slug}/{slug}_dashboard.ttf").read_bytes()
        q = dict(variant=var, label=("Voynich Workshop v3 (unified)" if not hand else f"Voynich Workshop v3 Hand {hand}"),
                 family=("Voynich Workshop" + (f" Hand {hand}" if hand else "")))
        if hand:
            q["hand"] = hand
            b = borrowed_chars(slug)
            while len(b.encode()) > 2000:
                b = b[:-1]
            q["borrowed"] = b
        req = urllib.request.Request(API + "/api/manuscripts/voynich/font?" + urllib.parse.urlencode(q), data=data, method="PUT",
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": "font/ttf"})
        with urllib.request.urlopen(req, timeout=60) as r:
            r.read()
        log(f"  font variant {var}: {len(data)} bytes" + (f", {len(q.get('borrowed', ''))} borrowed chars" if hand else ""))


def batch(n, a, tok, env):
    py = [sys.executable]
    nice = ["nice", "-n", "10"]
    run(nice + py + ["scripts95/955_vote_pack.py", "collect"], BASE, env, retries=4)
    run(nice + py + ["scripts95/956_repairs.py", "apply"], BASE, env, retries=4)
    run(nice + py + ["scripts95/952_build_fonts.py", "build"], BASE, env)
    run(nice + py + ["scripts95/958_source_audit.py", "fill"], BASE, env)          # references for cards with < 3 sources
    run(nice + py + ["scripts95/959_trace_rare.py", "coverage"], BASE, env)
    run(nice + py + ["scripts95/953_sheets.py"], BASE, env)
    run(nice + py + ["scripts95/955_vote_pack.py", "pack", "publish"], BASE, env, retries=4)
    # one PR per batch
    pr = Path(a.pr_tree)
    br = f"font/v3-ratings-{time.strftime('%Y%m%d-%H%M')}"
    run(["git", "fetch", "-q", "origin"], pr, retries=3)
    run(["git", "checkout", "-q", "-B", br, "origin/main"], pr)
    run(["rsync", "-a", "--delete", "--exclude", "local_model_review*", str(BASE / "results95/font_v3") + "/", "results95/font_v3/"], pr)
    for f in (BASE / "scripts95").glob("*"):
        if f.is_file():
            shutil.copy2(f, pr / "scripts95" / f.name)
    st = run(["git", "status", "--porcelain", "results95/font_v3", "scripts95"], pr)
    if st.strip():
        run(["git", "add", "results95/font_v3", "scripts95"], pr)
        run(["git", "commit", "-q", "-m", f"font v3: ratings and repairs batch {n} applied (#181)\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
             "Claude-Session: [removed]"], pr)
        run(["git", "push", "-q", "-u", "origin", br], pr, retries=3)
        v = json.loads((BASE / "results95/font_v3/votes.json").read_text())
        body = (f"Owner's ratings and hand repairs from the workshop Rate glyphs screen, applied by scripts95/957_font_poll.py "
                f"(955 collect, 956 apply, 952 build, 953 sheets, 955 publish). Votes {v['n_votes']}; core unrated {len(v['core_unrated'])}. "
                "Logs: results95/font_v3/votes.json, rebuilds.json, repairs.json, build_report.json.\n\n"
                "🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\n[removed]")
        url = run(["gh", "pr", "create", "--base", "main", "--head", br, "--title", f"font v3: ratings and repairs batch {n} (#181)", "--body", body], pr, retries=3).strip().splitlines()[-1]
        run(["gh", "pr", "merge", url, "--merge"], pr, retries=3)
    # dashboard
    main = Path(a.main)
    run(["git", "fetch", "-q", "origin"], main, retries=3)
    sync = Path(a.sync_tree) if a.sync_tree else main        # tree the dashboard sync reads (a detached origin/main checkout)
    if a.sync_tree:
        run(["git", "-C", str(sync), "checkout", "-q", "--detach", "origin/main"], main)
    ws = Path(a.ws_tree)
    run(["git", "fetch", "-q", "origin"], ws, retries=3)
    run(["git", "checkout", "-q", "--detach", "origin/the workshop source"], ws)
    run(nice + py + ["-m", "tools.workshop_sync", "--root", str(sync), "--token-file", env["WS_TOKEN_FILE"]], ws, retries=4)
    publish_variants(tok)
    built = hashlib.sha256((BASE / "results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop_dashboard.ttf").read_bytes()).hexdigest()
    live = api("/api/manuscripts/voynich/font/info", tok)["data"]["sha256"]
    log(f"  dashboard font {'MATCHES' if live == built else 'DIFFERS FROM'} the build: live {live[:12]} built {built[:12]}")
    if live != built:
        raise RuntimeError("dashboard font sha differs")
    return built


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr-tree", required=True)
    ap.add_argument("--ws-tree", required=True)
    ap.add_argument("--main", required=True)
    ap.add_argument("--sync-tree", default=get("sync_tree"), help="detached origin/main tree for the dashboard sync (default: --main)")
    ap.add_argument("--hours", type=float, default=72)
    ap.add_argument("--cycle", type=int, default=900)
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    env = dict(os.environ, VOYNICH_ROOT=os.environ.get("VOYNICH_ROOT") or a.main, WS_TOKEN_FILE=os.environ.get("WS_TOKEN_FILE") or str(Path(a.main) / "var/workshop-sync.token"))
    tok = Path(env["WS_TOKEN_FILE"]).read_text().strip()
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    end = time.time() + a.hours * 3600
    n = state.get("batches", 0)
    backoff = 60
    while time.time() < end:
        try:
            votes = api("/api/manuscripts/voynich/font-votes", tok)
            reps = api("/api/manuscripts/voynich/font-repairs", tok)
            s_v = sig([(r.get("key"), r.get("ts_ms"), (r.get("data") or {}).get("value"), (r.get("data") or {}).get("version")) for r in votes])
            s_r = sig([(r.get("key"), r.get("ts_ms")) for r in reps])
            if s_v != state.get("votes_sig") or s_r != state.get("repairs_sig") or state.get("pending"):
                n += 1
                log(f"batch {n}: {len(votes)} votes, {len(reps)} repairs (pending={state.get('pending', False)})")
                state.update(pending=True, batches=n)
                STATE.write_text(json.dumps(state))
                sha = batch(n, a, tok, env)
                state.update(votes_sig=s_v, repairs_sig=s_r, pending=False, last_ok=time.time(), font_sha=sha)
                STATE.write_text(json.dumps(state))
                log(f"batch {n} done")
            backoff = 60
            if a.once:
                break
            time.sleep(a.cycle)
        except Exception as ex:                    # workshop down (deploy), GitHub hiccup, ...: retry with backoff
            log(f"error: {str(ex)[:200]}; retry in {backoff} s")
            time.sleep(backoff)
            backoff = min(900, backoff * 2)


if __name__ == "__main__":
    main()
