"""Flag code whose output can change from run to run (issues #684, #694).

Rules (AST based, stdlib only):

  DET001  builtin hash() call.  hash() of str/bytes is salted per process (PYTHONHASHSEED).
          Use lib_r10.fixhash (stable_hash / stable_bit / stable_mod / stable_seed / stable_rng).
  DET002  set / frozenset iteration order reaching an RNG or a split.  Heuristic: a set expression
          (set literal, set comprehension, set()/frozenset() call, set operators and union/
          intersection/... on those, or a name assigned from one in the same function/module scope)
          that is (a) the first argument of an RNG call (shuffle/choice/sample/permutation...), or
          (b) iterated by a for loop / comprehension, or wrapped in list()/tuple(), inside a scope
          that also makes an RNG call.  sorted(...) around the set clears it (it is never matched).
  DET003  unseeded RNG: random.<func>() with no earlier random.seed(...), random.Random() with no
          argument, np.random.default_rng() / RandomState() with no argument, legacy np.random.<func>
          without an earlier np.random.seed(...).

Suppress one line with an inline comment:  # det: ok (reason)

    python3 -m tools.check_determinism               # only added/changed lines vs origin/main
    python3 -m tools.check_determinism PATH ...      # scan these files / directories fully
    python3 -m tools.check_determinism --all         # every tracked *.py
    python3 -m tools.check_determinism --summary     # counts per rule per top-level directory

Exit 0 when nothing is flagged, 1 otherwise.  Legacy hits are tolerated by default because only new
or changed lines are checked; use --all to see them.
"""
from __future__ import annotations

import ast
import re
import subprocess
import sys
import warnings
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = ("vendor/", "var/")
SUPPRESS = re.compile(r"#\s*det:\s*ok\b")

RNG_FUNCS = {
    "random", "uniform", "randint", "randrange", "choice", "choices", "sample", "shuffle", "gauss",
    "normalvariate", "betavariate", "expovariate", "triangular", "getrandbits", "randbytes",
}
NP_LEGACY = RNG_FUNCS | {
    "rand", "randn", "random_sample", "ranf", "permutation", "normal", "binomial", "poisson",
    "beta", "gamma", "exponential", "integers", "bytes", "random_integers", "standard_normal",
}
RNG_METHODS = RNG_FUNCS | NP_LEGACY | {"permuted", "rand", "randn"}
SET_METHODS = {"union", "intersection", "difference", "symmetric_difference", "copy"}
MSG = {
    "DET001": "salted builtin hash() depends on PYTHONHASHSEED; use lib_r10.fixhash.stable_hash/stable_bit/stable_mod",
    "DET002": "set iteration order is not stable across runs and feeds an RNG/split; use sorted(...) first",
    "DET003": "unseeded RNG; seed explicitly (random.Random(seed), np.random.default_rng(seed), lib_r10.fixhash.stable_rng)",
}


def _aliases(tree):
    amap = {}
    shadow = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                amap[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            for a in n.names:
                amap[a.asname or a.name] = f"{n.module}.{a.name}"
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == "hash":
            shadow.add("hash")
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == "hash":
            shadow.add("hash")
    if "hash" in amap:
        shadow.add("hash")
    return amap, shadow


def _dotted(node, amap):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return None
    root = amap.get(node.id, node.id)
    return ".".join([root] + parts[::-1])


def _is_set_expr(node, names):
    if isinstance(node, (ast.Set, ast.SetComp)):
        return True
    if isinstance(node, ast.Name):
        return node.id in names
    if isinstance(node, ast.Call):
        f = node.func
        if isinstance(f, ast.Name) and f.id in ("set", "frozenset"):
            return True
        if isinstance(f, ast.Attribute) and f.attr in SET_METHODS:
            return _is_set_expr(f.value, names)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.BitOr, ast.BitAnd, ast.Sub, ast.BitXor)):
        return _is_set_expr(node.left, names) or _is_set_expr(node.right, names)
    return False


def _walk_scope(node):
    """Yield nodes of a scope without descending into nested function/class definitions."""
    stack = list(ast.iter_child_nodes(node))
    while stack:
        n = stack.pop()
        yield n
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            stack.extend(ast.iter_child_nodes(n))


def _is_rng_call(n, amap):
    if not isinstance(n, ast.Call):
        return False
    f = n.func
    if isinstance(f, ast.Attribute) and f.attr in RNG_METHODS:
        return True
    d = _dotted(f, amap)
    return bool(d) and (d.startswith("random.") or d.startswith("numpy.random.")) or \
        (isinstance(f, ast.Name) and amap.get(f.id, "").startswith(("random.", "numpy.random.")))


def _det002(tree, amap):
    hits = []
    mod_names = set()
    scopes = [(tree, set())]
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scopes.append((n, None))

    def assigned_sets(scope, seed):
        names = set(seed)
        for _ in range(2):                     # one extra pass for set-from-set-name chains
            for n in _walk_scope(scope):
                tgt = val = None
                if isinstance(n, ast.Assign) and len(n.targets) == 1:
                    tgt, val = n.targets[0], n.value
                elif isinstance(n, ast.AnnAssign) and n.value is not None:
                    tgt, val = n.target, n.value
                if isinstance(tgt, ast.Name) and val is not None and _is_set_expr(val, names):
                    names.add(tgt.id)
        return names

    mod_names = assigned_sets(tree, set())
    for scope, _ in scopes:
        names = mod_names if scope is tree else assigned_sets(scope, mod_names)
        nodes = list(_walk_scope(scope))
        has_rng = any(_is_rng_call(n, amap) for n in nodes)
        for n in nodes:
            if isinstance(n, ast.Call):
                f = n.func
                if isinstance(f, ast.Attribute) and f.attr in RNG_METHODS and n.args:
                    a0 = n.args[0]
                    inner = a0.args[0] if (isinstance(a0, ast.Call) and isinstance(a0.func, ast.Name)
                                           and a0.func.id in ("list", "tuple") and a0.args) else a0
                    if _is_set_expr(inner, names):
                        hits.append((n, "DET002"))
                        continue
                if has_rng and isinstance(f, ast.Name) and f.id in ("list", "tuple") and n.args \
                        and _is_set_expr(n.args[0], names):
                    hits.append((n, "DET002"))
            elif has_rng and isinstance(n, (ast.For, ast.AsyncFor)) and _is_set_expr(n.iter, names):
                hits.append((n.iter, "DET002"))
            elif has_rng and isinstance(n, (ast.ListComp, ast.GeneratorExp, ast.DictComp)):
                if any(_is_set_expr(g.iter, names) for g in n.generators):
                    hits.append((n, "DET002"))
    return hits


def scan_source(text: str):
    """[(lineno, col, rule, message)] for one file's source (suppressions applied)."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return []
    lines = text.splitlines()
    amap, shadow = _aliases(tree)
    raw = []
    seeds = {"random": [], "numpy.random": []}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            d = _dotted(n.func, amap)
            if d in ("random.seed", "numpy.random.seed"):
                seeds[d.rsplit(".seed", 1)[0]].append(n.lineno)
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        if isinstance(f, ast.Name) and f.id == "hash" and "hash" not in shadow:
            raw.append((n, "DET001"))
            continue
        d = _dotted(f, amap)
        if not d:
            continue
        noargs = not n.args and not n.keywords or (
            len(n.args) == 1 and not n.keywords and isinstance(n.args[0], ast.Constant) and n.args[0].value is None)
        if d == "random.Random" and noargs:
            raw.append((n, "DET003"))
        elif d in ("numpy.random.default_rng", "numpy.random.RandomState") and noargs:
            raw.append((n, "DET003"))
        elif d.startswith("random.") and d[7:] in RNG_FUNCS:
            if not any(s < n.lineno for s in seeds["random"]):
                raw.append((n, "DET003"))
        elif d.startswith("numpy.random.") and d[13:] in NP_LEGACY:
            if not any(s < n.lineno for s in seeds["numpy.random"]):
                raw.append((n, "DET003"))
    raw += _det002(tree, amap)
    out = []
    seen = set()
    for n, rule in sorted(raw, key=lambda t: (t[0].lineno, t[0].col_offset, t[1])):
        if (n.lineno, rule) in seen:
            continue
        seen.add((n.lineno, rule))
        end = getattr(n, "end_lineno", n.lineno) or n.lineno
        if any(SUPPRESS.search(lines[i - 1]) for i in range(n.lineno, min(end, len(lines)) + 1)):
            continue
        out.append((n.lineno, n.col_offset, rule, MSG[rule]))
    return out


def _git(*args, root=ROOT):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def tracked_py(root: Path = ROOT):
    r = _git("ls-files", "-z", "--", "*.py", root=root)
    names = [n for n in r.stdout.split("\0") if n] if r.returncode == 0 else \
        [str(p.relative_to(root)) for p in root.rglob("*.py")]
    return [n for n in names if not n.startswith(SKIP_DIRS)]


def changed_lines(root: Path = ROOT):
    """{relpath: set(lineno) | None}; None means the whole file is new (untracked)."""
    base = "HEAD"
    mb = _git("merge-base", "HEAD", "origin/main", root=root)
    if mb.returncode == 0 and mb.stdout.strip():
        base = mb.stdout.strip()
    res = {}
    d = _git("diff", "-U0", "--no-color", base, "--", "*.py", root=root)
    cur = None
    for line in d.stdout.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            if cur is not None:
                res.setdefault(cur, set())
        elif line.startswith("@@") and cur is not None:
            m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
            if m:
                s, c = int(m.group(1)), int(m.group(2) or 1)
                res[cur].update(range(s, s + c))
    u = _git("ls-files", "-z", "--others", "--exclude-standard", "--", "*.py", root=root)
    for n in u.stdout.split("\0"):
        if n:
            res[n] = None
    return {k: v for k, v in res.items() if not k.startswith(SKIP_DIRS)}


def scan_file(path: Path, rel: str, only=None):
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    return [(rel, i, c, r, m) for i, c, r, m in scan_source(text) if only is None or i in only]


def scan(root: Path = ROOT, paths=None, all_files=False):
    found = []
    if paths:
        for p in paths:
            p = Path(p)
            ap = p if p.is_absolute() else Path.cwd() / p
            files = sorted(ap.rglob("*.py")) if ap.is_dir() else [ap]
            for f in files:
                try:
                    rel = str(f.resolve().relative_to(root))
                except ValueError:
                    rel = str(f)
                found += scan_file(f, rel)
    elif all_files:
        for rel in tracked_py(root):
            if (root / rel).is_file():
                found += scan_file(root / rel, rel)
    else:
        for rel, only in sorted(changed_lines(root).items()):
            if (root / rel).is_file():
                found += scan_file(root / rel, rel, only)
    return found


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    summary = "--summary" in argv
    all_files = "--all" in argv
    paths = [a for a in argv if not a.startswith("--")]
    found = scan(paths=paths, all_files=all_files)
    if summary:
        cnt = Counter((rel.split("/")[0] if "/" in rel else ".", r) for rel, _, _, r, _ in found)
        for (d, r), n in sorted(cnt.items()):
            print(f"{d}\t{r}\t{n}")
        tot = Counter(r for *_, r, _ in found)
        print("TOTAL\t" + "\t".join(f"{r}={tot[r]}" for r in sorted(MSG)))
    else:
        for rel, i, c, r, m in found:
            print(f"{rel}:{i}:{c} {r} {m}")
    if found:
        print(f"\n{len(found)} determinism finding(s). Fix, or add '# det: ok (reason)' on the line.", file=sys.stderr)
        return 1
    if not summary:
        print("determinism: no salted hash(), set-order-into-RNG or unseeded RNG in the checked code")
    return 0


if __name__ == "__main__":
    sys.exit(main())
