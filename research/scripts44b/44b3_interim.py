#!/usr/bin/env python3
"""Round 44b INTERIM summary (not the verdict, not a preregistered statistic): rank variant,
Voynich + noise + Timm, the core block only (latin, nahuatl + hebrew, italian, german).
Calibrated advantage here is against the mean of the 4 other core sources, not the
preregistered 9.  Out: results44b/interim_core.md
"""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("a44b", HERE / "44b2_analyze.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
CORE = ["latin", "nahuatl", "hebrew", "italian", "german"]
A.SRC = CORE

R = A.load()
sv = A.complete_seeds(R, ["voynich", "noise", "timm"], "rank")
G = {t: A.gains(R, t, "rank", sv) for t in ("voynich", "noise", "timm")}
D = {"noise": {L: G["voynich"][L] - G["noise"][L] for L in CORE},
     "timm": {L: G["voynich"][L] - G["timm"][L] for L in CORE}}
out = ["# Round 44b INTERIM (core block, rank variant) - not the verdict", "",
       "Seeds complete: %d. Sources: %s. Calibrated advantage = DiD minus mean DiD of the other 4 core sources "
       "(the preregistered statistic uses all 9 others and comes with the full run)." % (len(sv), ", ".join(CORE)), "",
       "| source | gain Voynich | gain noise | gain Timm | DiD noise | DiD Timm |", "|---|---|---|---|---|---|"]
for L in CORE:
    out.append("| %s | %s | %s | %s | %s | %s |" % (L, A.cis(A.ci(G["voynich"][L])), A.cis(A.ci(G["noise"][L])),
                                                    A.cis(A.ci(G["timm"][L])), A.cis(A.ci(D["noise"][L]), True),
                                                    A.cis(A.ci(D["timm"][L]), True)))
out += ["", "| test | CA [95% CI] | one-sided sign-flip p |", "|---|---|---|"]
p = {}
for c in ("noise", "timm"):
    for L in CORE:
        a = A.advantage(D[c], L)
        p["%s|%s" % (c, L)] = A.signflip(a)
        out.append("| %s %s | %s | %.3g |" % (c, L, A.cis(A.ci(a), True), p["%s|%s" % (c, L)]))
h = A.holm({k: v for k, v in p.items() if k.split("|")[1] in ("latin", "nahuatl")})
out += ["", "Holm over the 4 lead tests (interim comparison set): " +
        ", ".join("%s %s" % (k, "pass" if v["pass"] else "fail") for k, v in h.items())]
lvn = D["noise"]["latin"] - D["noise"]["nahuatl"]
out.append("Latin minus Nahuatl (DiD noise): %s, two-sided p %.3g" % (A.cis(A.ci(lvn), True), A.signflip(lvn, True)))
txt = "\n".join(out) + "\n"
(A.B.RES / "interim_core.md").write_text(txt)
print(txt)
