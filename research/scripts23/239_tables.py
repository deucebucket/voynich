"""Markdown tables for the report from results23/controls.json and voynich.json.
Writes results23/tables.md."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23.paths import RESULTS

ctrl = json.load(open(RESULTS / "controls.json"))
voy = json.load(open(RESULTS / "voynich.json")) if (RESULTS / "voynich.json").exists() else None
L = []
f = lambda x, d=2: "n/a" if x is None else f"{x:+.{d}f}"
mark = lambda ok: "yes" if ok else "no"
LET = {"fit": "F", "frame": "C", "stability": "S", "gold": "G", "drop": "D"}


def lang_cell(v):
    t, c = v["tests"], v["checks"]
    sat = lambda k: " (sat.)" if t[k].get("saturated") else ""
    return (f"{f(t['fit_vs_shuffle']['z'], 1)} / {f(t['frame_vs_shuffle']['z'], 1)}{sat('frame_vs_shuffle')} / "
            f"{f(t['stab_vs_shuffle']['z'], 1)}{sat('stab_vs_shuffle')}"), "".join(
        LET[k] if ok else "-" for k, ok in c.items())


L += ["## Controls: method pass rule per variant", "",
      "z = real against the within-line shuffle, in pooled sd (fit / frame completeness / stability). "
      "Checks: F fit (z >= 3 and above baseline), C frame completeness (z >= 3 and above baseline), S stability (z >= 3), "
      "G gold-POS agreement above baseline (word units only; counted as met for sub-word units). A dash is a failed check. "
      "Split H1 = random half of documents; HB = block split (stands in for H2, H3, H4).", "",
      "| Variant | Split | Latin z | Latin | Italian z | Italian | English z | English | Languages passing | Method |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for name, c in ctrl["cells"].items():
    row = [name.split("@")[0], c["split"]]
    for lang in ("la", "it", "en"):
        row += list(lang_cell(c["languages"][lang])) if lang in c["languages"] else ["n/a", "n/a"]
    row += [str(c["languages_passing"]), "**pass**" if c["method_pass"] else "fail"]
    L.append("| " + " | ".join(row) + " |")

L += ["", "## Controls: held-out numbers (mean over 30 seeds)", "",
      "Held-out gain in bits per unit (real / shuffled / baseline), frame completeness (real / shuffled / baseline), "
      "stability ARI (real / shuffled), gold ARI (real / baseline).", "",
      "| Variant | Split | Lang | Gain | Frame | Stability | Gold ARI | Fit - held drop |", "|---|---|---|---|---|---|---|---|"]
g = lambda s, m, d=3: "n/a" if s[m][0] is None else f"{s[m][0]:.{d}f}"
for name, c in ctrl["cells"].items():
    for lang, v in c["languages"].items():
        r, w, b = v["real"], v["shuffle_within_line"], v["baseline"]
        L.append(f"| {name.split('@')[0]} | {c['split']} | {lang} | {g(r,'held')} / {g(w,'held')} / {g(b,'held')} | "
                 f"{g(r,'frame')} / {g(w,'frame')} / {g(b,'frame')} | {g(r,'stab')} / {g(w,'stab')} | "
                 f"{g(r,'gold_ari')} / {g(b,'gold_ari')} | {g(r,'drop')} |")

diag = [(n, lang, v["diagnostic_word_shuffle"]) for n, c in ctrl["cells"].items() for lang, v in c["languages"].items()
        if "diagnostic_word_shuffle" in v]
if diag:
    L += ["", "## Controls: sub-word units against the whole-word shuffle (diagnostic, not part of the pass rule)", "",
          "| Variant | Lang | Fit z | Frame z | Stability z |", "|---|---|---|---|---|"]
    for n, lang, d in diag:
        L.append(f"| {n.split('@')[0]} | {lang} | {f(d['fit']['z'],1)} | {f(d['frame']['z'],1)} | {f(d['stab']['z'],1)} |")

if voy and voy["cells"]:
    L += ["", "## Voynich: variants whose method passed", "",
          "z against within-line shuffle / within-page shuffle / Timm-style fake.", "",
          "| Variant | Gain (real) | Fit z | Frame (real) | Frame z | Stability (real) | Stability z | Drop (cap) | Checks | Holds |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for name, c in voy["cells"].items():
        t = c["tests"]
        zs = lambda k: " / ".join(f(t[k][n]["z"], 1) + (" (sat.)" if t[k][n].get("saturated") else "") for n in ("within_line", "within_page", "timm"))
        L.append(f"| {name} | {g(c['real'],'held')} | {zs('fit')} | {g(c['real'],'frame')} | {zs('frame')} | {g(c['real'],'stab')} | "
                 f"{zs('stability')} | {c['drop']:.3f} ({c['largest_control_drop']:.3f}) | "
                 f"{''.join(LET[k] if ok else '-' for k, ok in c['checks'].items())} | {'**yes**' if c['holds'] else 'no'} |")
    L += ["", "## Voynich: reading across splits", "", "| Variant | H1 | H2 section | H3 Currier | H4 hand | Reading |", "|---|---|---|---|---|---|"]
    hh = lambda v: "not run" if v is None else mark(v)
    for n, r in voy["reading"].items():
        L.append(f"| {n} | {hh(r['holds']['H1'])} | {hh(r['holds']['H2'])} | {hh(r['holds']['H3'])} | {hh(r['holds']['H4'])} | {r['reading']} |")
(RESULTS / "tables.md").write_text("\n".join(L) + "\n")
print(len(L), "lines")
