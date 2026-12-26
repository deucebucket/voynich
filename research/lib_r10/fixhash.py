"""Fixed, process-independent hashing.

Python's built-in hash() of str/bytes is salted per process (PYTHONHASHSEED), so any simulator or
sampler that branches on hash(x) builds a different object in every run (issue #684: scripts154
_balanced_facet_keys used hash(str) % 2).  Use these functions instead; they depend only on the
value, never on the process.

    stable_hash("sym_dry")            -> int in [0, 2**64)
    stable_bit("sym_dry")             -> 0 or 1 (stable_hash % 2)
    stable_seed("r14", "zl", 3)       -> int in [0, 2**63) to seed random.Random / numpy
    stable_rng("r14", "zl", 3)        -> random.Random seeded with stable_seed(...)

Definition (frozen; changing it changes every derived seed): BLAKE2b with an 8-byte digest over the
UTF-8 bytes of a canonical encoding, read as an unsigned little-endian integer.  The canonical
encoding of a value is its JSON with sorted keys and no whitespace (ensure_ascii=False); a str is
encoded as itself (not JSON-quoted) so stable_hash("abc") is the hash of b"abc".  Several parts are
joined with the ASCII unit separator 0x1f.
"""
import hashlib
import json
import random

_SEP = "\x1f"


def _canon(x):
    if isinstance(x, str):
        return x
    if isinstance(x, bytes):
        return x.decode("latin-1")
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def stable_hash(*parts, bits=64):
    """Unsigned integer hash of the parts, identical in every process and on every machine."""
    if not 1 <= bits <= 64:
        raise ValueError("bits must be in 1..64")
    data = _SEP.join(_canon(p) for p in parts).encode("utf-8")
    h = int.from_bytes(hashlib.blake2b(data, digest_size=8).digest(), "little")
    return h >> (64 - bits) if bits < 64 else h


def stable_bit(*parts):
    """0 or 1: the drop-in replacement for hash(x) % 2."""
    return stable_hash(*parts) % 2


def stable_mod(n, *parts):
    """The drop-in replacement for hash(x) % n."""
    return stable_hash(*parts) % n


def stable_seed(*parts):
    """A seed in [0, 2**63) derived from the parts (for random.Random, numpy default_rng)."""
    return stable_hash(*parts, bits=63)


def stable_rng(*parts):
    return random.Random(stable_seed(*parts))
