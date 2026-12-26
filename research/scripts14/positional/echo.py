"""Edge echo between lines: do the words at the same edge of lines `lag` apart share
their ending (last two units) or beginning (first unit)?  This is the rhyme detector
for the Dante positive control (terza rima: lag 2).  Lines are paired only inside one
page, and never when a `brk` flag lies in either line or between them.
"""
from .common import L

LAGS = (1, 2, 3, 4)


def echo_stat(tokens):
    lines = L.groups(tokens, "ln")
    info = []
    for idxs in lines:
        t0, t1 = tokens[idxs[0]], tokens[idxs[-1]]
        ok = t0["li"] and t1["lf"] and len(idxs) >= 2 and not any(tokens[i]["brk"] for i in idxs)
        info.append((t0["pg"], ok, tuple(t1["u"][-2:]), t0["u"][0], t1["w"]))
    out = {}
    for lag in LAGS:
        n = last2 = first1 = same = 0
        for a in range(len(info) - lag):
            span = info[a:a + lag + 1]
            if any(s[0] != span[0][0] or not s[1] for s in span):
                continue
            n += 1
            last2 += span[0][2] == span[-1][2]
            first1 += span[0][3] == span[-1][3]
            same += span[0][4] == span[-1][4]
        out[f"last2_lag{lag}"] = last2 / n if n else float("nan")
        out[f"last2_notsame_lag{lag}"] = (last2 - same) / n if n else float("nan")
        out[f"first1_lag{lag}"] = first1 / n if n else float("nan")
    return out
