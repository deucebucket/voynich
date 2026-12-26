#!/usr/bin/env python3
"""Build the two missing standard controls (and the within-page shuffled Voynich) as data10-compatible
corpora in data_r10/.  Does NOT touch data10/.

    python3 -m lib_r10.build_controls            # from the repo root
    python3 lib_r10/build_controls.py            # from anywhere

Writes
    data_r10/controls_r10.json   {"meta": {...}, "corpora": {name: {"tokens": [...]}}}, the format of
                                 data10/corpora10b.json, so the same loading code works.  Gitignored (large);
                                 rebuild with this script.  Corpora (the conventions of scripts102/lib102.py
                                 and corpora2, made explicit):
        latin_encrypted   lib10.substitution_encrypt(data10 latin_bede, seed=1)  (old round-10 skeleton,
                          N = 34,873, the same skeleton as the other data10 controls)
        timm_generated    sf23.nulls.timm_tokens(corpus-10b voynich_running, seed=8)   (N = 35,070)
        voynich_shuffled  lib10.shuffle_tokens(corpus-10b voynich_running, "within_page", 20261117)
    data_r10/manifest_r10.json   tracked: sha256 of every stored corpus, the substitution key, seeds, token
                                 counts, and the digest of the matched control set that controls.load_set()
                                 builds for every available transcription (running view, split spaces, the
                                 standard carving where it applies, raw otherwise), so a later rebuild can be
                                 checked for identity.
"""
import json
import pathlib
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    __package__ = "lib_r10"

from lib_r10 import paths, controls as K, transcriptions as T  # noqa: E402


def build_stored():
    L = paths.ensure_lib10()
    bede = L.load_corpus("latin_bede")
    enc, key = K.encrypt(bede, K.ENCRYPT_SEED)
    voy = L.load_corpus("voynich_running", version="10b")
    corpora = {
        "latin_encrypted": enc,
        "timm_generated": K.timm(voy, K.TIMM_SEED),
        "voynich_shuffled": K.shuffled(voy, K.SHUFFLE_SEED),
    }
    meta = {
        "token_format": "see scripts10/lib10.py module docstring",
        "built_by": "lib_r10/build_controls.py",
        "latin_encrypted": {"source": "data10 latin_bede (corpora10.json)", "function": "lib10.substitution_encrypt",
                            "seed": K.ENCRYPT_SEED, "key": key, "tokens": len(enc)},
        "timm_generated": {"source": "data10 corpora10b.json voynich_running", "function": "scripts23/sf23/nulls.timm_tokens",
                           "seed": K.TIMM_SEED, "tokens": len(corpora["timm_generated"])},
        "voynich_shuffled": {"source": "data10 corpora10b.json voynich_running", "function": "lib10.shuffle_tokens",
                             "kind": K.SHUFFLE_KIND, "seed": K.SHUFFLE_SEED, "tokens": len(corpora["voynich_shuffled"])},
    }
    return meta, corpora, key


def matched_digests():
    out = {}
    for tid in T.available():
        carving = "glyph" if T.alphabet_of(tid) == "eva" else "raw"
        sets = K.load_set(tid, carving)
        out[tid] = {"carving": carving, "view": "running", "spaces": "split",
                    "corpora": {n: {"tokens": len(t), "sha256": K.digest(t)} for n, t in sets.items()}}
    return out


def main():
    meta, corpora, key = build_stored()
    paths.DATA_R10.mkdir(exist_ok=True)
    with open(paths.CONTROLS_FILE, "w") as f:
        json.dump({"meta": meta, "corpora": {n: {"tokens": t} for n, t in corpora.items()}}, f, ensure_ascii=False)
    manifest = {
        "stored_file": "data_r10/controls_r10.json (gitignored; python3 -m lib_r10.build_controls)",
        "stored": {n: {"tokens": len(t), "sha256": K.digest(t)} for n, t in corpora.items()},
        "substitution_key_seed1": key,
        "seeds": {"substitution": K.ENCRYPT_SEED, "timm": K.TIMM_SEED, "shuffle": K.SHUFFLE_SEED,
                  "skeleton": K.SKELETON_SEEDS},
        "matched_sets": matched_digests(),
    }
    with open(paths.MANIFEST_FILE, "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
    for n, t in corpora.items():
        print(f"{n}: {len(t)} tokens  sha256 {manifest['stored'][n]['sha256'][:16]}")
    print(f"wrote {paths.CONTROLS_FILE} and {paths.MANIFEST_FILE}")


if __name__ == "__main__":
    main()
