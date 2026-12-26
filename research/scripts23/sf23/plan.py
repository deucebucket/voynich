"""Job lists for the control phase and the Voynich phase."""
import random
from . import variants

SEEDS = 30
LANGS = ("la", "it", "en")
PNUM = {"P1": 1, "P2": 2}


def control_jobs(seeds=SEEDS):
    jobs = set()
    for U, S, R, P in variants.method_variants():
        for H in ("H1", "HB"):
            for lang in LANGS:
                for s in range(seeds):
                    jobs.add((lang, U, S, R, PNUM[P], H, "real", s))
                    jobs.add((lang, U, S, R, PNUM[P], H, "wl", s))
                    jobs.add((lang, U, S, R, 0, H, "real", s))            # baseline, shared by P1 and P2
                    if U in ("U2", "U3") and S != "S4" and H == "H1":
                        jobs.add((lang, U, S, R, PNUM[P], H, "ww", s))    # diagnostic
    return _mixed(jobs)


def voynich_jobs(passed, seeds=SEEDS):
    """`passed` = set of (U, S, R, P, control split) whose method passed."""
    jobs = set()
    for U, S, R, P, H in variants.voynich_variants():
        if (U, S, R, P, variants.CONTROL_SPLIT[H]) not in passed:
            continue
        for s in range(seeds):
            for cond in ("real", "wl", "wp", "timm"):
                jobs.add(("voy", U, S, R, PNUM[P], H, cond, s))
            jobs.add(("voy", U, S, R, 0, H, "real", s))
            if U in ("U2", "U3") and S != "S4":
                jobs.add(("voy", U, S, R, PNUM[P], H, "ww", s))
    return _mixed(jobs)


def _mixed(jobs):
    jobs = sorted(jobs)
    random.Random(23).shuffle(jobs)
    return jobs
