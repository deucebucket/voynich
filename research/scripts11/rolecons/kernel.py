"""ctypes wrapper for the Rust Gibbs kernel (scripts11/kernel_rs).  ctypes releases the
GIL during the call, so a ThreadPool gives real parallelism."""
import ctypes, subprocess
import numpy as np
from .paths import KERNEL_DIR
from .slots import K
from .structure import dmax_for

_LIB = None
_ip = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
_dp = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
_fp = np.ctypeslib.ndpointer(np.float32, flags="C_CONTIGUOUS")


def lib():
    global _LIB
    if _LIB is None:
        so = KERNEL_DIR / "target" / "release" / "librolecons_kernel.so"
        if not so.exists():
            subprocess.check_call(["cargo", "build", "--release", "--offline"], cwd=KERNEL_DIR,
                                  env={**__import__("os").environ, "CARGO_TARGET_DIR": str(KERNEL_DIR / "target")})
        _LIB = ctypes.CDLL(str(so))
        _LIB.rc_fit.restype = ctypes.c_int
        _LIB.rc_fit.argtypes = [ctypes.c_int] * 4 + [_ip, _ip, _ip, _ip, ctypes.c_int,
                                ctypes.c_double, ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                ctypes.c_int, ctypes.c_int, ctypes.c_int, _dp, _dp, ctypes.POINTER(ctypes.c_double),
                                ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_void_p,
                                _ip, _fp, _fp, _dp]
    return _LIB


def fit(w, V, ustart, bins, group, ng, *, rho, seed, theta=None, emit=True, sweeps=200, burn=150,
        alpha_a=0.5, alpha_p=0.5, beta=0.1, anneal_t0=1.0, nbins=5, k=K, init="type", gprior=None):
    """Run one chain.  theta=None -> the structure is learned (regime U); otherwise it is
    clamped to the given {"A","Pos","mu"} (regimes S and P).  emit=False switches the
    lexicon off (regime P: nothing ties a word across context windows)."""
    n = len(w)
    learn = theta is None
    if learn:
        A = np.full((k + 1, k), 1.0 / k)
        Pos = np.full((nbins, k), 1.0 / k)
        mu = ctypes.c_double(0.2)
    else:
        A = np.ascontiguousarray(theta["A"], dtype=np.float64).copy()
        Pos = np.ascontiguousarray(theta["Pos"], dtype=np.float64).copy()
        mu = ctypes.c_double(theta["mu"])
    gp = None
    if gprior is not None:
        gpa = np.ascontiguousarray(gprior, dtype=np.float64)
        assert gpa.shape == (ng, k)
        gp = gpa.ctypes.data_as(ctypes.c_void_p)
    z = np.zeros(n, np.int32)
    marg = np.zeros((n, k), np.float32)
    cent = np.zeros(n, np.float32)
    trace = np.zeros(sweeps, np.float64)
    c = lambda x: np.ascontiguousarray(x, dtype=np.int32)
    # init="type": every token of a type starts in the same random slot (a corpus-consistent
    # start, identical protocol for every context size); init="group": random slot per group.
    zi = None
    if init == "type":
        zinit = c(np.random.default_rng(seed).integers(k, size=V)[w])
        zi = zinit.ctypes.data_as(ctypes.c_void_p)
    lib().rc_fit(n, V, k, nbins, c(w), c(ustart), c(bins), c(group), ng, rho, dmax_for(rho),
                 alpha_a, alpha_p, beta, int(learn), int(learn), int(emit), A, Pos, ctypes.byref(mu),
                 sweeps, burn, anneal_t0, seed, zi, gp, z, marg, cent, trace)
    return {"z": z, "marg": marg, "cent": cent, "trace": trace,
            "theta": {"A": A, "Pos": Pos, "mu": mu.value, "rho": rho}}
