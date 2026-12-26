"""ctypes wrapper for scripts23/kernel23_rs (built on first use)."""
import ctypes, subprocess
import numpy as np
from .paths import KERNEL_DIR

_LIB = None
_ip = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
_dp = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
_bp = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
_c = np.ascontiguousarray


def lib():
    global _LIB
    if _LIB is None:
        so = KERNEL_DIR / "target" / "release" / "libsf23_kernel.so"
        if not so.exists():
            subprocess.check_call(["cargo", "build", "--release"], cwd=KERNEL_DIR)
        L = ctypes.CDLL(str(so))
        i, d = ctypes.c_int32, ctypes.c_double
        L.sf_fit.argtypes = [i, i, i, i, i, _ip, _ip, _ip, _ip, _bp, _dp, _dp, d, d, i, i, d, ctypes.c_uint64,
                             _ip, _dp, _dp, _dp, _dp]
        L.sf_score.argtypes = [i, i, i, i, _ip, _ip, _ip, _ip, _dp, _dp, d, _dp]
        L.sf_score.restype = d
        L.sf_frames.argtypes = [i, _ip, _ip, _ip, _dp]
        _LIB = L
    return _LIB


def fit(u, ss, se, bins, V, K, mode, a_ref, p_ref, prior_a, prior_p, sweeps, seed, burn=2, t0=1.0, min_count=2,
        restarts=1):
    """Fit one half.  Types with fewer than `min_count` tokens here are the fixed RARE class (id K).
    With restarts > 1 the run with the largest fit-half gain is kept."""
    if restarts > 1:
        runs = [fit(u, ss, se, bins, V, K, mode, a_ref, p_ref, prior_a, prior_p, sweeps, seed * 1000 + r, burn, t0,
                    min_count) for r in range(restarts)]
        return max(runs, key=lambda f: f["fit_gain"])
    K1, nb = K + 1, p_ref.shape[0]
    fixed = (np.bincount(u, minlength=V) < min_count).astype(np.uint8)
    z = np.zeros(V, np.int32)
    A, P, pi, sc = np.zeros((K1, K1)), np.zeros((nb, K1)), np.zeros(K1), np.zeros(2)
    lib().sf_fit(len(u), V, K, nb, mode, _c(u), _c(ss), _c(se), _c(bins), fixed, _c(a_ref), _c(p_ref),
                 prior_a, prior_p, sweeps, burn, t0, seed, z, A, P, pi, sc)
    return {"z": z, "A": A, "Pos": P, "pi": pi, "mu": float(sc[0]), "fit_gain": float(sc[1]),
            "n_free": int((fixed == 0).sum()), "K": K, "mode": mode}


def score(f, r, ss, se, bins):
    K1 = f["K"] + 1
    return float(lib().sf_score(len(r), K1, f["Pos"].shape[0], f["mode"], _c(r.astype(np.int32)), _c(ss), _c(se),
                                _c(bins), _c(f["A"]), _c(f["Pos"]), f["mu"], _c(f["pi"])))


def frames(r1, ss, se):
    out = np.zeros(4)
    lib().sf_frames(len(r1), _c(r1.astype(np.int32)), _c(ss), _c(se), out)
    n = max(out[0], 1.0)
    return {"n_sent": int(out[0]), "core": out[1] / n, "struct": out[2] / n, "frame": out[3] / n}
