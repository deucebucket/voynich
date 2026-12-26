"""Small helpers shared by the 14x run scripts."""
import functools
import time

from . import nulls, profile

PROFILE_KINDS = ["within_line", "within_page", "within_paragraph", "same_line_position"]
KEEP = ("real", "null_mean", "null_sd", "z")
PC_POS = ("P_first", "PL1_rest", "P_last", "L_first_nonpi", "L_middle", "L_last", "ALL")


def slim(res, positions=None):
    """{kind: {name: {real, null_mean, null_sd, z}}}, optionally only some positions."""
    out = {}
    for kind, d in res.items():
        out[kind] = {k: {f: v[f] for f in KEEP} for k, v in d.items()
                     if positions is None or k.split("|")[1] in positions}
    return out


def run_profile(tokens, pool, subsets=(), table=False, kinds=PROFILE_KINDS, positions=None):
    fn = functools.partial(profile.profile_stat, subsets=tuple(subsets), table=table)
    return slim(nulls.against(fn, tokens, kinds, pool), positions)


def z_of(res, key):
    """{kind: z} for one statistic of a slim result."""
    return {kind: (d[key]["z"] if key in d else None) for kind, d in res.items()}


class Clock:
    def __init__(self):
        self.t0 = time.time()

    def __call__(self, msg):
        print(f"[{time.time() - self.t0:7.1f}s] {msg}", flush=True)
