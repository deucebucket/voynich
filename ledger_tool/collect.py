"""Gather everything the workbook needs from the kit: research tree, contributed rounds, controls, numbers.

All paths in the context are relative to the kit root ("research/..." or "rounds/c001/..."), which is also
how they appear in the public repository.
"""
import importlib.util
import re
from pathlib import Path

from . import contrib as CT
from . import controls as C
from . import discover as D
from . import mdtext as md
from . import numbers as N
from . import paths


def read(root, rel):
    try:
        return (Path(root) / rel).read_text(encoding="utf-8")
    except Exception:
        return ""


def load_scoreboard(research):
    path = Path(research) / "hypotheses" / "scoreboard.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location("ledger_scoreboard", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ROUND_REF = re.compile(r"(?:\b[Rr]ounds?\s+|\bR|REPORT)(\d{1,3}[a-dA-D]?)(?![\w.])")


def round_refs(text):
    out = []
    for m in ROUND_REF.finditer(text or ""):
        k = m.group(1).lower()
        if k not in out:
            out.append(k)
    return out


def _new_round():
    return {"docs": [], "results": [], "scripts": None, "report_text": "", "prereg_texts": [], "contrib": None}


def collect(kit=paths.KIT, ref=None, progress=None):
    say = progress or (lambda *_: None)
    kit = Path(kit)
    research, rounds_root = kit / "research", kit / "rounds"
    ref = ref or paths.git_ref(kit)

    rel_files = D.list_files(research) if research.exists() else []
    files = ["research/" + f for f in rel_files]
    docs = [dict(d, path="research/" + d["path"]) for d in D.discover_docs(rel_files)]

    rounds = {}
    for d in docs:
        rounds.setdefault(d["round"], _new_round())["docs"].append(d)
    for rk, info in rounds.items():
        info["results"] = ["research/" + x for x in D.results_dirs(rk, rel_files)]
        sd = D.scripts_dir(rk, rel_files)
        info["scripts"] = "research/" + sd if sd else None
    # a results directory with no report still belongs to its round (grades.tsv rows may point at it)
    for rk in {r for r in (D.round_of(f) for f in rel_files if f.startswith("results")) if r}:
        if rk not in rounds:
            rounds[rk] = _new_round()
            rounds[rk]["results"] = ["research/" + x for x in D.results_dirs(rk, rel_files)]

    contributed = []
    for key, cdir, rj in CT.load(rounds_root):
        crel = D.list_files(cdir)
        files += [f"rounds/{key}/{f}" for f in crel]
        info = _new_round()
        info["contrib"] = rj
        for name, kind in (("REPORT.md", "Report"), ("PREREG.md", "Preregistration")):
            if name in crel:
                info["docs"].append({"path": f"rounds/{key}/{name}", "round": key, "kind": kind, "name": name})
        if any(f.startswith("results/") for f in crel):
            info["results"] = [f"rounds/{key}/results"]
        if any(f.startswith("scripts/") for f in crel):
            info["scripts"] = f"rounds/{key}/scripts"
        rounds[key] = info
        docs += info["docs"]
        contributed.append(key)
    docs.sort(key=lambda d: (D.order_key(d["round"]), {"Report": 0, "Preregistration": 1, "Addendum": 2}[d["kind"]],
                             d["path"]))

    texts = {d["path"]: read(kit, d["path"]) for d in docs}
    for rk, info in rounds.items():
        reps = [d for d in info["docs"] if d["kind"] == "Report"]
        info["report_text"] = "\n\n".join(texts[d["path"]] for d in reps)
        info["prereg_texts"] = [(d["name"], texts[d["path"]]) for d in info["docs"] if d["kind"] != "Report"]
    order = sorted(rounds, key=D.order_key)
    say(f"{len(docs)} documents, {len(order)} round keys, {len(contributed)} contributed round(s)")
    return {"root": kit, "research": research, "ref": ref, "files": files, "docs": docs, "texts": texts,
            "rounds": rounds, "order": order, "contributed": contributed}


def numbers_for(ctx, rk):
    """Matched and text-only headline statistics for one round."""
    info = ctx["rounds"][rk]
    recs = N.round_records(ctx["root"], info["results"], ctx["files"])
    ments = []
    for d in info["docs"]:
        if d["kind"] in ("Report", "Addendum") and not d["name"].startswith("PREREG"):
            ments += N.z_mentions(ctx["texts"][d["path"]], d["path"])
    thr, thr_src = N.prereg_threshold(info["prereg_texts"])
    return N.match(ments, recs), thr, thr_src, len(recs)


def controls_for(ctx, rk):
    memo = ctx.setdefault("_controls", {})
    if rk not in memo:
        info = ctx["rounds"][rk]
        keys = C.round_keys(ctx["root"], info["results"], ctx["files"])
        summ = C.summarize(keys, info["report_text"])
        sent = C.positive_control_sentence(info["report_text"])
        memo[rk] = (summ, sent, C.outcome(sent), len(keys))
    return memo[rk]
