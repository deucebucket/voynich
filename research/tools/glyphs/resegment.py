"""Second pass over the glyph candidates: apply a valley cut only where it helps recognition.

Pass 1 gives candidates separated by white gaps ("atoms").  Many are single glyphs; some are two
or three glyphs written touching.  The shapes that occur often as stand-alone atoms define what a
glyph looks like here: micro-clusters with at least `min_count` members, most of them uncut
atoms ("known shapes").  For an atom with possible cuts, every subset of its (at most `max_cuts`
most confident) cuts is tried, and each piece is scored

    fit(piece) = distance to the nearest known micro-cluster centre / that cluster's typical
                 member distance      (about 1 for an ordinary member)

A "good split" is an option with at least one cut whose pieces all have fit <= tau.

Decisions are made per shape, not per atom, so that the same written shape is always treated the
same way:
  * a known shape most of whose members (>= compound_share) have a good split is a COMPOUND:
    its members are cut at their best good split;
  * any other known shape is left whole, always;
  * an atom of no known shape (rare blob) takes the cheapest of all its options,
        cost = worst piece fit + lam * number of cuts          (no cut = the atom's own fit).
The applied cuts keep their valley confidence as boundary confidence.
"""
import itertools
import numpy as np
from . import segment, describe, cluster


def resegment(atoms, glyphs=None, max_cuts=4, lam=0.15, tau=1.6, compound_share=0.35, min_count=None,
              n_micro=None, seed=0):
    """atoms: pass-1 candidates.  glyphs: the current segmentation the shape model is fitted on
    (default: the atoms).  Returns (new glyph list, stats)."""
    glyphs = atoms if glyphs is None else glyphs
    _, X = describe.describe(glyphs)
    model = cluster.fit(X, n_micro=n_micro, seed=seed)
    m_g, _ = cluster._nearest(model.embed(X), model.centres)
    del X
    N = len(glyphs)
    min_count = min_count or max(4, int(0.0004 * N))
    whole = np.array([not g.get("piece", False) for g in glyphs])
    n_whole = np.bincount(m_g[whole], minlength=len(model.centres))
    known = (model.counts >= min_count) & (n_whole >= 0.5 * model.counts)
    kidx = np.nonzero(known)[0]
    C, scale = model.centres[known], model.scale[known]

    # the atoms' own shapes
    am = np.zeros(len(atoms), int)
    afit = np.zeros(len(atoms), np.float32)
    for a in range(0, len(atoms), 16384):
        _, X = describe.describe(atoms[a:a + 16384])
        j, d = cluster._nearest(model.embed(X), C)
        am[a:a + 16384], afit[a:a + 16384] = j, d / scale[j]

    options, pieces = [], []
    for gi, g in enumerate(atoms):
        if not g["cuts"]:
            continue
        cs = [c for c, _ in sorted(g["cuts"], key=lambda t: -t[1])[:max_cuts]]
        for r in range(1, len(cs) + 1):
            for sub in itertools.combinations(cs, r):
                ps = segment.split(g, list(sub))
                for q in ps:
                    q["piece"] = True
                options.append((gi, sub, len(pieces), len(ps)))
                pieces += ps
    if not options:
        return list(atoms), dict(n_in=len(atoms), n_out=len(atoms), n_cut=0, n_with_cuts=0)
    fit = np.zeros(len(pieces), np.float32)
    for a in range(0, len(pieces), 16384):         # in chunks: the raw feature matrix is large
        _, X = describe.describe(pieces[a:a + 16384])
        j, d = cluster._nearest(model.embed(X), C)
        fit[a:a + 16384] = d / scale[j]
    best_good, best_any = {}, {}
    for gi, sub, a, n in options:
        worst = float(fit[a:a + n].max())
        cost = worst + lam * len(sub)
        if worst <= tau and (gi not in best_good or cost < best_good[gi][0]):
            best_good[gi] = (cost, sub, a, n)
        if gi not in best_any or cost < best_any[gi][0]:
            best_any[gi] = (cost, sub, a, n)
    is_known_atom = afit <= tau
    n_mem = np.bincount(am[is_known_atom], minlength=len(C)).astype(float)
    n_good = np.bincount([am[gi] for gi in best_good if is_known_atom[gi]], minlength=len(C)).astype(float)
    compound = (n_mem > 0) & (n_good >= compound_share * np.maximum(n_mem, 1))
    out, n_cut, n_cut_compound = [], 0, 0
    for gi, g in enumerate(atoms):
        choice = None
        if is_known_atom[gi]:
            if compound[am[gi]] and gi in best_good:
                choice = best_good[gi]
                n_cut_compound += 1
        elif gi in best_any and best_any[gi][0] < float(afit[gi]):
            choice = best_any[gi]
        if choice is not None:
            out += pieces[choice[2]:choice[2] + choice[3]]
            n_cut += 1
        else:
            out.append(g)
    key, k = None, 0
    for g in out:                                  # renumber inside each word
        kk = (g["page"], g["line"], g["word"])
        k = k + 1 if kk == key else 0
        key = kk
        g["k"] = k
    return out, dict(n_in=len(atoms), n_out=len(out), n_cut=n_cut, n_cut_compound=n_cut_compound,
                     n_with_cuts=len(best_any), min_count=int(min_count), n_known_shapes=int(known.sum()),
                     n_compound_shapes=int(compound.sum()), share_atoms_known=float(is_known_atom.mean()))
