"""Gates: every named control is evaluated on its own, every run is recorded, nothing is picked.

    from lib_r10.gates import GateSet
    G = GateSet("r14r")
    G.record("NC latin_bede |z|<4", passed=abs(z) < 4, value=z, threshold="|z| < 4", run="zl/glyph/all")
    G.record("PC titles 25%", passed=rate >= 0.9, value=rate, threshold=">= 0.90 of 30 seeds", run="seed-set A")
    G.verdict()      # {"all_passed": bool, "failed": [...], "gates": {...}, "runs": [...]}

Rules enforced (README method rule 10):
  * No k-of-n.  A gate passes only if every recorded run of it passed; the set passes only if every gate
    passed.  There is no threshold count: GateSet(k=...), GateSet(min_pass=...) and any_of() raise.
  * Every run is kept, in order, including failures and reruns; verdict() reports each failed run.
  * No best-run selection: best_run(), select_best(), pick() raise BestRunSelection.  A rerun of the same
    gate does not replace the earlier run; both stay, and the gate passes only if both passed.
  * A gate declared with expect() but never recorded counts as failed ("not run").
"""
import time


class BestRunSelection(RuntimeError):
    """Raised when code asks the gate set to choose among runs."""


class KofN(ValueError):
    """Raised when code asks for a k-of-n rule."""


class GateSet:
    def __init__(self, name="", **kw):
        bad = {k for k in kw if k in ("k", "min_pass", "k_of_n", "quorum", "majority")}
        if bad:
            raise KofN(f"k-of-n gates are not allowed (method rule 10): {sorted(bad)}")
        if kw:
            raise TypeError(f"unexpected arguments {sorted(kw)}")
        self.name = name
        self.runs = []
        self.expected = []

    def expect(self, *gate_names):
        """Declare gates up front (prereg); any not recorded fails as 'not run'."""
        for g in gate_names:
            if g not in self.expected:
                self.expected.append(g)
        return self

    def record(self, gate, passed, value=None, threshold=None, run=None, detail=None):
        if not isinstance(passed, (bool,)) and passed not in (0, 1):
            raise TypeError("passed must be a bool")
        self.runs.append({"gate": gate, "passed": bool(passed), "value": value, "threshold": threshold,
                          "run": run, "detail": detail, "order": len(self.runs), "t": time.time()})
        if gate not in self.expected:
            self.expected.append(gate)
        return bool(passed)

    def gate(self, gate):
        runs = [r for r in self.runs if r["gate"] == gate]
        return {"gate": gate, "n_runs": len(runs), "passed": bool(runs) and all(r["passed"] for r in runs),
                "status": "not run" if not runs else ("pass" if all(r["passed"] for r in runs) else "fail"),
                "failed_runs": [r["run"] for r in runs if not r["passed"]],
                "values": [r["value"] for r in runs], "threshold": runs[0]["threshold"] if runs else None}

    def verdict(self):
        gates = {g: self.gate(g) for g in self.expected}
        failed = [g for g, v in gates.items() if not v["passed"]]
        return {"name": self.name, "rule": "every named gate must pass on every run; no k-of-n; no best-run",
                "all_passed": not failed and bool(gates), "n_gates": len(gates), "failed": failed,
                "gates": gates, "runs": [{k: v for k, v in r.items() if k != "t"} for r in self.runs]}

    # ---- refused operations
    def best_run(self, *a, **k):
        raise BestRunSelection("best-run selection is not allowed (method rule 10): report every run")

    select_best = pick = best_run

    def any_of(self, *a, **k):
        raise KofN("any_of / k-of-n is not allowed (method rule 10): every named control passes on its own")

    k_of_n = any_of
