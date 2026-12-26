#!/usr/bin/env python3
"""Private-information scanner for the reproduction kit.

Fails (exit 1) when any scanned file contains material that must not be public:

  hard rules (every file, text or binary; compressed members are opened)
    private-term       a private name, handle or host name supplied at run time (KIT_PRIVATE_TERMS or a local terms
                       file outside the repository, see below); nothing about these terms is stored in the repository
    host-name          a tailnet host (*.ts.net), or "tailscale"/"tailnet"
    ipv6               a global IPv6 address
    session-path       agent session paths: dash-joined home paths (var-home-...), scratchpad/, session ids, UUID dirs
    private-layout     names of the private workspace (directories, worktrees, repositories, branches, session ids)
                       supplied at run time as "layout:" lines of the private terms file; code must resolve paths
                       from the repository root, arguments, environment or config
    error-page         saved HTTP error pages ("client information", "too many requests")
    image-metadata     any EXIF (GPS, make, model), XMP, IPTC, ICC, text chunk, comment, or data after the image end
    content-type       file bytes do not match the extension (e.g. an HTML page saved as .jpg)
    email              any e-mail address, any case, any TLD (lower-cased before the allowlist check)
    home-path          /home/<x>, /var/home/<x>, /Users/<x>, C:\\Users\\<x>, ~/..., agent scratch dirs
    private-ip         RFC1918 / CGNAT addresses
    token              GitHub / OpenAI / Google / HF / Slack / AWS style keys, "Bearer <value>", private keys
    secret-assign      password/secret/token/api_key assigned a literal value
    private-link       Drive/Docs links (except the public ledger sheet), gdrive: remotes, links into
                       the private source repository (pinned commits, issues, pulls, wiki, other repos)
    account-handle     the GitHub account handle outside the public repo URL
    secret-file        files such as .env, *.token, *.pem, id_rsa

  prose rules (Markdown/text/YAML/HTML, code comments and docstrings, long free-text strings in JSON/CSV)
    profanity          profanity and chat slang (lol, wtf, ...)
    chat-contraction   apostrophe-less contractions (dont, im, cant, ...) on an English-looking line
    first-person       first-person wishes/opinions ("I want", "I think", "my idea", ...)
    quote-attribution  a quoted span attributed to a person ("he said", "his words", "verbatim", owner ...)
    lowercase-chat     a lowercase-initial English sentence line outside code (chat-message style)
    high-entropy       long random-looking strings in code/prose (possible credentials)

Fail-closed: nothing is skipped silently.
  * Hard-rule matches are suppressed only by kit_tools/scan_allowed_strings.tsv:
        rule<TAB>exact|url<TAB>string<TAB>scope (comma globs, !negation, *)<TAB>reason
    The candidate is lower-cased (URLs lose their scheme) and must equal the string ("exact"), or equal it or
    continue it with "/" or "#" ("url"), inside the scope. Rows without a reason are rejected.
  * Heuristic (prose, entropy) findings can be accepted after review in kit_tools/scan_allowlist.tsv:
        path<TAB>rule<TAB>line_sha16 or *<TAB>reviewer note
    line_sha16 is the first 16 hex chars of sha256 of the stripped line, so the allowlist never repeats the text.
    These rows never suppress a hard rule.
  * Binary files, every hard rule: PNG chunks other than IDAT (text chunks decompressed) plus anything after
    IEND or after a malformed chunk; JPEG files completely as printable runs, plus images embedded in APPn
    segments (recursively); .npy headers and string/object payloads; every other binary as printable runs.
    PNG IDAT and numeric .npy payloads are counted and reported in the summary.
  * Archives (.zip, .npz, .docx, .xlsx, .gz) are opened; members are scanned as "<archive>!/<member>", so path
    scopes and allowlists are checked against the outer path.

Usage:
    python3 kit_tools/scan_private.py                 # scan the whole kit (git-tracked + untracked, minus .git)
    python3 kit_tools/scan_private.py path [path...]  # scan given files/dirs
    python3 kit_tools/scan_private.py --json out.json --summary
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import math
import os
import re
import sys
import tokenize
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Private terms (names, handles, host names) and private layout names are NOT stored in this repository in any
# form. They are loaded at run time from the environment variable KIT_PRIVATE_TERMS (entries separated by commas
# or new lines), or from the file named by KIT_PRIVATE_TERMS_FILE, or from private-terms.txt in the user's
# configuration directory ($XDG_CONFIG_HOME, default .config in the home directory) under voynich-export/, or from
# the git-ignored file kit_tools/private_terms.local.
# File syntax, one entry per line:  term                 substring match, any case (also inside identifiers)
#                                   word:term            whole-word match, any case
#                                   layout:text          a private layout name (rule private-layout); may be
#                                                        combined with word: (layout:word:text)
#                                   ... => repl          replacement used by kit_tools/scrub.py (optional)
# Without terms the scanner still runs every generic rule and says that the private-term rule is inactive.
PRIVATE_TERMS_FILE = ROOT / "kit_tools" / "private_terms.local"


def _user_terms_file() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "voynich-export" / "private-terms.txt"


def _raw_term_lines():
    if "KIT_PRIVATE_TERMS" in os.environ:          # set (even empty): the only source
        return re.split(r"[,\n]", os.environ["KIT_PRIVATE_TERMS"])
    named = os.environ.get("KIT_PRIVATE_TERMS_FILE")
    for f in ([named] if named else [_user_terms_file(), PRIVATE_TERMS_FILE]):
        if Path(f).is_file():
            return Path(f).read_text().splitlines()
    return []


def load_private_entries():
    """[(text, whole_word, replacement, kind)]; kind is "term" (names, handles, hosts) or "layout" (private
    directory, worktree, repository, branch or session names: lines starting with "layout:")."""
    out = []
    for ln in _raw_term_lines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        repl = None
        if "=>" in ln:
            ln, repl = (x.strip() for x in ln.split("=>", 1))
        kind = "term"
        if ln.startswith("layout:"):
            kind, ln = "layout", ln[len("layout:"):].strip()
        whole = ln.startswith("word:")
        text = ln[5:].strip() if whole else ln
        if text:
            out.append((text.lower(), whole, repl, kind))
    return out


def load_private_terms():
    """[(term, whole_word, replacement)] for names, handles and host names; [] when none is supplied."""
    return [(t, w, r) for t, w, r, k in load_private_entries() if k == "term"]


def load_private_layout():
    return [(t, w, r) for t, w, r, k in load_private_entries() if k == "layout"]


PRIVATE_TERMS = load_private_terms()
PRIVATE_LAYOUT = load_private_layout()


def _terms_regex(terms):
    if not terms:
        return None
    parts = []
    for t, whole, _ in sorted(terms, key=lambda x: -len(x[0])):
        e = re.escape(t)
        parts.append(rf"(?<![a-z0-9]){e}(?![a-z0-9])" if whole else e)
    return re.compile("(?i)" + "|".join(parts))


PRIVATE_RX = _terms_regex(PRIVATE_TERMS)
LAYOUT_RX = _terms_regex(PRIVATE_LAYOUT)


def private_term_hits(text: str) -> int:
    return len(PRIVATE_RX.findall(text)) if PRIVATE_RX is not None else 0


ALLOWED_STRINGS = ROOT / "kit_tools" / "scan_allowed_strings.tsv"
HARD_RULES = {"private-layout", "private-term", "host-name", "ipv6", "session-path", "error-page", "image-metadata", "content-type", "email", "home-path", "private-ip", "token", "secret-assign",
              "private-link", "account-handle", "secret-file"}

TEXT_EXT = {".md", ".txt", ".py", ".json", ".jsonl", ".csv", ".tsv", ".yaml", ".yml", ".toml", ".html",
            ".shtml", ".htm", ".js", ".ts", ".svelte", ".rs", ".sh", ".css", ".svg", ".xml", ".log", ".out",
            ".fea", ".patch", ".ini", ".cfg", ".lock", ".rst", ".r", ".ipynb", ".tex", ".bib", ".mjs", ".cjs"}
PROSE_EXT = {".md", ".txt", ".rst", ".yaml", ".yml", ".html", ".htm", ".shtml", ".tex"}
DATA_EXT = {".json", ".jsonl", ".csv", ".tsv", ".svg", ".xml", ".log", ".out", ".ipynb"}
CODE_COMMENT_EXT = {".js", ".ts", ".svelte", ".rs", ".sh", ".css", ".mjs", ".cjs", ".toml", ".ini", ".cfg"}
SKIP_DIRS = {".git", "node_modules", "target", "__pycache__", ".venv", "dist"}
SECRET_FILE_RX = re.compile(r"(^|/)(\.env(\..*)?|.*\.token|.*\.pem|id_rsa.*|id_ed25519.*|\.netrc|credentials\.json|.*\.key)$")

HARD = [
    # boundary-aware; any case; any TLD (letters, 2+); the candidate is lower-cased before the allowlist check
    ("email", re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*\.[A-Za-z]{2,}(?![A-Za-z0-9-])")),
    ("home-path", re.compile(r"(?:/var/home|/home|/Users)/[A-Za-z0-9._-]+|[Cc]:\\\\?Users\\\\?[A-Za-z0-9._-]+|(?<![\w/~.$])~/[A-Za-z0-9._-]+|tmpdir/claude-\d+|/run/user/\d+")),
    ("private-ip", re.compile(r"(?<![\d.])(?:100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])|192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(?![\d.])")),
    ("host-name", re.compile(r"(?i)\b[\w-]+\.[\w-]+\.ts\.net\b|\btail(?:scale|net)\b")),
    ("token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}|\bsk-[A-Za-z0-9_-]{20,}|\bAIza[0-9A-Za-z_-]{30,}|\bya29\.[0-9A-Za-z_-]{20,}|\bhf_[A-Za-z0-9]{20,}|\bxox[abprs]-[A-Za-z0-9-]{10,}|\bAKIA[0-9A-Z]{16}\b|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:bearer\s+[A-Za-z0-9._~+/-]{16,})")),
    ("secret-assign", re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|auth[_-]?token|access[_-]?token)\b\s*[:=]\s*['\"][^'\"\s{}$<]{8,}['\"]")),
    ("private-link", re.compile(r"(?i)drive\.google\.com/[^\s)\"'>]*|docs\.google\.com/[^\s)\"'>]*|\bgdrive:[^\s\"'`]*|deucebucket/voynich-[a-z]+|voynich\.wiki|github\.com/deucebucket/voynich/(?:blob|tree|commit|issues|pull|wiki|compare|releases)/[^\s)\"'>]*|github\.com/deucebucket/(?!voynich\b)[\w.-]+")),
    ("ipv6", re.compile(r"(?i)(?<![\w:.])(?:[23][0-9a-f]{3}(?::[0-9a-f]{0,4}){3,7})(?![\w:])")),
    ("session-path", re.compile(r"(?i)var-home-[\w.-]+|(?<![\w])-home-[a-z0-9_.]+-|scratchpad/|claude\.ai/code/session|\bsession_01[A-Za-z0-9]{8,}|(?:^|[/\\\"'\s])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}[/\\]")),
    ("error-page", re.compile(r"(?i)client information|too many requests|sensitive client")),
    ("account-handle", re.compile(r"(?i)(?:https?://)?(?:[\w.-]+/)?[\w.@-]*deucebucket[\w./#-]*")),
]

PROFANITY = re.compile(r"(?i)\b(?:fuck\w*|bullshit|goddamn\w*|asshole|wtf|lmao|motherf\w*)\b")
# ambiguous words (also EVA transliteration words such as "lol" or "shol"): flagged only on English-looking lines
PROFANITY_CTX = re.compile(r"(?i)\b(?:shit\w*|damn(?:ed|it)?|crap(?:py)?|lol|omg|idiot\w*|stupid|dumb)\b")
CONTRACTION = re.compile(r"\b(?:im|dont|cant|wont|didnt|doesnt|isnt|wasnt|arent|ive|youre|thats|whats|gonna|wanna|gotta|kinda|sorta|idk|tbh|imo|pls|plz|thx|ur)\b")
FIRST_PERSON = re.compile(r"\bI(?:'m| am| was)? (?:want|wanted|think|thought|need|wonder|guess|feel|bet|believe|noticed|reckon|suspect|figured|swear|like|hate|mean)\b|\b(?:my|mine) (?:idea|theory|hunch|guess|thought|thinking|labels?|eye|eyes|gut|take|opinion|sense|bet|money)\b|\bi (?:think|want|feel|guess|need|wonder)\b")
QUOTE_ATTR = re.compile(r"(?i)\b(?:he|owner|project owner)(?:'s)? (?:said|says|wrote|asked|words|put it|insists|noted|suggested|proposed)\b|\bin his (?:own )?words\b|\bhis words\b|\bverbatim\b|\bquoted?\b|\bowner'?s? (?:quote|words|message|hypothesis|idea|note)")
QUOTED_SPAN = re.compile(r"[\"\u201c\u2018']([^\"\u201d\u2019']{12,})[\"\u201d\u2019']|^>\s*\S")
STOP = {"the", "and", "to", "of", "it", "is", "this", "that", "we", "you", "i", "a", "in", "for", "with", "be", "on",
        "not", "but", "so", "if", "just", "like", "what", "are", "was", "have", "they", "there", "do", "all", "can", "me", "my"}
ENTROPY_RX = re.compile(r"[A-Za-z0-9+/_=-]{32,}")
HEX_RX = re.compile(r"^[0-9a-fA-F]+$")




def _entropy(s: str) -> float:
    c = Counter(s)
    n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())


PREFILTER = {
    "email": lambda l, low: "@" in l,
    "home-path": lambda l, low: "/home/" in l or "/Users/" in l or "~/" in l or "tmpdir/" in l or "/run/user" in l or "users\\" in low,
    "private-ip": lambda l, low: ("10." in l or "100." in l or "172." in l or "192.168" in l),
    "host-name": lambda l, low: "ts.net" in low or "tail" in low,
    "token": lambda l, low: any(k in l for k in ("gh", "github_pat", "sk-", "AIza", "ya29", "hf_", "xox", "AKIA", "BEGIN")) or "bearer" in low,
    "secret-assign": lambda l, low: any(k in low for k in ("password", "passwd", "secret", "api_key", "api-key", "apikey", "token")),
    "private-link": lambda l, low: "google.com" in low or "gdrive:" in low or "deucebucket/voynich-" in low or "voynich.wiki" in low or "github.com/deucebucket" in low,
    "account-handle": lambda l, low: "deucebucket" in low,
    "ipv6": lambda l, low: ":" in l,
    "session-path": lambda l, low: "home-" in low or "scratchpad/" in low or "session" in low or "-" in l,
    "error-page": lambda l, low: "client information" in low or "too many requests" in low or "sensitive client" in low,
}


def _key(rule: str, s: str) -> str:
    """Normalised candidate used for the allowed-strings check (lower case; URLs without scheme)."""
    k = s.lower()
    if rule in ("account-handle", "private-link"):
        k = re.sub(r"^https?://", "", k).rstrip(".,;:)]'\"")
    return k


_URL_RX = re.compile(r"https?://[^\s\"'<>\\)]+")
_UUID_SEG = re.compile(r"(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
_AGENT_HOSTS = ("claude.ai", "anthropic.com", "claude.com")


def _uuid_in_public_url(line: str, m) -> bool:
    """True when a session-path match is only a UUID path segment of a web address (a library's IIIF or
    catalogue record id), which is not a local session directory. Addresses of the agent service stay flagged."""
    s = m.group(0)
    if not _UUID_SEG.search(s) or "scratchpad" in s.lower() or "session" in s.lower():
        return False
    for u in _URL_RX.finditer(line):
        if u.start() < m.start() + 1 and m.end() - 1 <= u.end():
            host = u.group(0).split("/", 3)[2].lower()
            return not any(host == h or host.endswith("." + h) for h in _AGENT_HOSTS)
    return False


def hard_findings(line: str):
    """[(rule, display, key)] for every hard-rule match on the line. Suppression happens only through
    kit_tools/scan_allowed_strings.tsv (exact strings, path scope, reason), with one built-in exception: a UUID
    that is a path segment of a public web address is not a session path (see _uuid_in_public_url)."""
    out = []
    if PRIVATE_RX is not None:
        for _ in PRIVATE_RX.finditer(line):
            out.append(("private-term", "<private term>", "<private term>"))
    if LAYOUT_RX is not None:
        for _ in LAYOUT_RX.finditer(line):
            out.append(("private-layout", "<private layout name>", "<private layout name>"))
    low = line.lower()
    for name, rx in HARD:
        if not PREFILTER[name](line, low):
            continue
        for m in rx.finditer(line):
            s = m.group(0)
            if name == "session-path" and _uuid_in_public_url(line, m):
                continue
            shown = s if name not in ("token", "secret-assign") else s[:6] + "..."
            out.append((name, shown, _key(name, s)))
    return out


def load_allowed_strings(path: Path = ALLOWED_STRINGS):
    rows = []
    if path.exists():
        for ln in path.read_text().splitlines():
            if not ln.strip() or ln.startswith("#"):
                continue
            p = ln.split("\t")
            if len(p) < 5 or not p[4].strip():
                raise SystemExit(f"scan_allowed_strings.tsv: every row needs rule, match, string, scope, reason: {ln!r}")
            rows.append(dict(rule=p[0], match=p[1], string=p[2].lower(), scope=p[3], reason=p[4]))
    return rows


def _in_scope(rel: str, scope: str) -> bool:
    import fnmatch
    inc = [g for g in scope.split(",") if g and not g.startswith("!")]
    exc = [g[1:] for g in scope.split(",") if g.startswith("!")]
    ok = (not inc) or any(g == "*" or fnmatch.fnmatchcase(rel, g) for g in inc)
    return ok and not any(fnmatch.fnmatchcase(rel, g) for g in exc)


def string_allowed(rule: str, key: str, rel: str, allowed) -> bool:
    if rel == "kit_tools/scan_allowed_strings.tsv" and "!/" not in rel:
        # the reviewed list necessarily contains its own strings; nothing else is allowed in it
        return any(a["rule"] == rule and (key == a["string"] or key in a["string"]) for a in allowed)
    for a in allowed:
        if a["rule"] != rule or not _in_scope(rel, a["scope"]):
            continue
        if a["match"] == "exact" and key == a["string"]:
            return True
        if a["match"] == "url" and (key == a["string"] or key.startswith(a["string"] + "/") or key.startswith(a["string"] + "#")):
            return True
    return False


_ALLOWED_CACHE = None


def _allowed():
    global _ALLOWED_CACHE
    if _ALLOWED_CACHE is None:
        _ALLOWED_CACHE = load_allowed_strings()
    return _ALLOWED_CACHE


def _english(line: str) -> int:
    words = re.findall(r"[A-Za-z']+", line.lower())
    return sum(1 for w in words if w in STOP)


def prose_findings(line: str, *, markdown: bool):
    out = []
    s = line.strip()
    if not s:
        return out
    plain = re.sub(r"`[^`]*`", " ", s)  # ignore inline code (EVA words etc.)
    if PROFANITY.search(plain):
        out.append(("profanity", PROFANITY.search(plain).group(0)))
    elif PROFANITY_CTX.search(plain) and _english(plain) >= 2:
        out.append(("profanity", PROFANITY_CTX.search(plain).group(0)))
    if _english(plain) >= 3:
        m = CONTRACTION.search(plain)
        if m:
            out.append(("chat-contraction", m.group(0)))
    m = FIRST_PERSON.search(plain)
    if m:
        out.append(("first-person", m.group(0)))
    if QUOTE_ATTR.search(plain) and QUOTED_SPAN.search(plain):
        out.append(("quote-attribution", QUOTE_ATTR.search(plain).group(0)))
    if markdown:
        body = re.sub(r"^(?:>\s*|[-*+]\s+|\d+\.\s+)+", "", plain)
        if (len(body) > 40 and body[:1].islower() and not body.startswith(("http", "e.g", "i.e", "vs", "cf."))
                and _english(body) >= 4 and "|" not in body and "=" not in body):
            out.append(("lowercase-chat", body[:20]))
    return out


def entropy_findings(line: str):
    out = []
    for m in ENTROPY_RX.finditer(line):
        s = m.group(0)
        if HEX_RX.match(s) or "/" in s or re.search(r"_[A-Z0-9]+_|\.[a-z]{1,5}$", s) or s.count("_") >= 2:
            continue  # hashes, paths, file names and identifiers
        if re.fullmatch(r"[A-Za-z_]+", s) or re.fullmatch(r"[a-z0-9_-]+", s):
            continue
        if _entropy(s) > 4.6 and sum(ch.isdigit() for ch in s) >= 3:
            out.append(("high-entropy", s[:6] + "..."))
    return out


# ---------------------------------------------------------------- file handling

def _py_prose_lines(text: str):
    """Yield (lineno, text) for comments and string literals of a Python file."""
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        for i, ln in enumerate(text.splitlines(), 1):
            if "#" in ln or '"""' in ln or "'''" in ln:
                yield i, ln
        return
    for t in toks:
        if t.type == tokenize.COMMENT:
            yield t.start[0], t.string
        elif t.type == tokenize.STRING and (" " in t.string):
            for k, ln in enumerate(t.string.splitlines()):
                yield t.start[0] + k, ln
        elif getattr(tokenize, "FSTRING_MIDDLE", -1) == t.type and " " in t.string:
            yield t.start[0], t.string


def _comment_lines(text: str):
    for i, ln in enumerate(text.splitlines(), 1):
        m = re.search(r"(//|/\*|\*|#|<!--)\s?(.*)", ln)
        if m and len(m.group(2)) > 10:
            yield i, m.group(2)


STR_RX = re.compile(r'"((?:[^"\\\n]|\\.){20,})"')


def _data_prose_lines(text: str):
    for i, ln in enumerate(text.splitlines(), 1):
        for m in STR_RX.finditer(ln):
            v = m.group(1)
            if v.count(" ") >= 3:
                yield i, v
        if "\t" in ln or ("," in ln and '"' not in ln):
            for cell in re.split(r"\t|,(?=(?:[^\"]*\"[^\"]*\")*[^\"]*$)", ln):
                if cell.count(" ") >= 3 and len(cell) >= 20:
                    yield i, cell


def scan_text(rel: str, text: str):
    ext = Path(rel).suffix.lower()
    findings = []
    lines = text.splitlines()
    for i, ln in enumerate(lines, 1):
        for rule, m, key in hard_findings(ln):
            if string_allowed(rule, key, rel, _allowed()):
                continue
            findings.append((rel, i, rule, m, ln))
    prose_iter = []
    if ext in PROSE_EXT:
        in_code = False
        prev = ""
        for i, ln in enumerate(lines, 1):
            if ln.lstrip().startswith("```"):
                in_code = not in_code
                prev = ""
                continue
            if not in_code:
                # the lowercase-chat rule applies only where a paragraph, list item or quote starts,
                # not to wrapped continuation lines
                starts = (not prev.strip()) or bool(re.match(r"\s*(?:>|[-*+]\s|\d+\.\s)", ln))
                prose_iter.append((i, ln, ext == ".md" and starts))
            prev = ln
    elif ext == ".py":
        prose_iter = [(i, ln, False) for i, ln in _py_prose_lines(text)]
    elif ext in CODE_COMMENT_EXT:
        prose_iter = [(i, ln, False) for i, ln in _comment_lines(text)]
    elif ext in DATA_EXT:
        prose_iter = [(i, ln, False) for i, ln in _data_prose_lines(text)]
    for i, ln, md in prose_iter:
        for rule, m in prose_findings(ln, markdown=md):
            findings.append((rel, i, rule, m, lines[i - 1] if 0 < i <= len(lines) else ln))
    if ext in PROSE_EXT | {".py"} | CODE_COMMENT_EXT:
        for i, ln in enumerate(lines, 1):
            for rule, m in entropy_findings(ln):
                findings.append((rel, i, rule, m, ln))
    return findings


PRINTABLE = re.compile(rb"[\x20-\x7e]{6,}")
STRUCT_SKIPS = Counter()  # format-defined binary payloads not text-scanned (reported in the summary)


def _png_segments(data: bytes):
    """Yield every PNG chunk payload except IDAT (deflate-compressed pixel data); text chunks are decompressed.
    Bytes after IEND, and everything from a malformed chunk on, are yielded raw (scanned, not skipped)."""
    import zlib
    pos = 8
    while pos + 8 <= len(data):
        n = int.from_bytes(data[pos:pos + 4], "big")
        typ = data[pos + 4:pos + 8]
        if pos + 12 + n > len(data) or not typ.isalpha():
            yield data[pos:]
            return
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if typ == b"IDAT":
            STRUCT_SKIPS["png-pixel-data"] += 1
            continue
        if typ == b"zTXt":
            k, _, rest = body.partition(b"\x00")
            try:
                body = k + b" " + zlib.decompress(rest[1:])
            except Exception:
                pass
        elif typ == b"iTXt":
            parts = body.split(b"\x00", 2)
            if len(parts) == 3 and len(parts[1]) >= 1 and parts[1][:1] == b"\x01":
                try:
                    body = parts[0] + b" " + zlib.decompress(parts[2].split(b"\x00", 2)[-1])
                except Exception:
                    pass
        yield body
        if typ == b"IEND":
            if pos < len(data):
                yield data[pos:]  # anything appended after the image
            return
    yield data[pos:]


def _jpeg_app_segments(data: bytes):
    """Marker segments before the scan data (APPn: EXIF, XMP, ICC; COM; tables)."""
    pos = 2
    while pos + 4 <= len(data) and data[pos] == 0xFF:
        marker = data[pos + 1]
        if marker == 0xDA:
            return
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        n = int.from_bytes(data[pos + 2:pos + 4], "big")
        yield marker, data[pos + 4:pos + 2 + n]
        pos += 2 + n


def _npy_segments(data: bytes):
    """Yield the .npy header and, for string/object arrays, the payload; numeric payloads are skipped."""
    if not data.startswith(b"\x93NUMPY"):
        yield data
        return
    major = data[6]
    hl = int.from_bytes(data[8:10], "little") if major == 1 else int.from_bytes(data[8:12], "little")
    off = 10 if major == 1 else 12
    header = data[off:off + hl]
    yield header
    m = re.search(rb"'descr':\s*'([^']*)'", header)
    kind = m.group(1)[1:2] if m else b"?"
    if kind in (b"U", b"S", b"O", b"V", b"?") or b"|O" in header:
        payload = data[off + hl:]
        if kind == b"U":
            try:
                yield payload.decode("utf-32-le", "ignore").encode("utf-8", "ignore")
                return
            except Exception:
                pass
        yield payload
    else:
        STRUCT_SKIPS["numeric-array-payload"] += 1


def _printable_findings(rel: str, blob: bytes, out: list):
    for m in PRINTABLE.finditer(blob):
        txt = m.group(0).decode("ascii", "replace")
        for rule, mm, key in hard_findings(txt):
            if string_allowed(rule, key, rel, _allowed()):
                continue
            out.append((rel, 0, rule, mm, txt[:200]))


MAGIC = {
    ".png": (b"\x89PNG\r\n\x1a\n",), ".jpg": (b"\xff\xd8\xff",), ".jpeg": (b"\xff\xd8\xff",),
    ".gif": (b"GIF87a", b"GIF89a"), ".pdf": (b"%PDF",), ".gz": (b"\x1f\x8b",), ".npy": (b"\x93NUMPY",),
    ".zip": (b"PK\x03\x04", b"PK\x05\x06"), ".npz": (b"PK\x03\x04", b"PK\x05\x06"),
    ".docx": (b"PK\x03\x04",), ".xlsx": (b"PK\x03\x04",), ".woff2": (b"wOF2",), ".woff": (b"wOFF",),
    ".ttf": (b"\x00\x01\x00\x00", b"true"), ".otf": (b"OTTO",),
}
PNG_KEEP = {b"IHDR", b"PLTE", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"sBIT", b"bKGD", b"pHYs", b"IDAT", b"IEND"}


def _jpeg_meta_problems(data: bytes):
    """Metadata segments that must not ship: any APPn except JFIF APP0 and Adobe APP14, any COM, data after EOI."""
    out = []
    for marker, seg in _jpeg_app_segments(data):
        if marker == 0xE0 and seg[:5] in (b"JFIF\x00", b"JFXX\x00"):
            continue
        if marker == 0xEE and seg[:5] == b"Adobe":
            continue
        if 0xE0 <= marker <= 0xEF:
            kind = "EXIF" if seg[:4] == b"Exif" else "XMP" if b"ns.adobe.com/xap" in seg[:64] else \
                   "ICC" if seg[:11] == b"ICC_PROFILE" else "IPTC" if b"Photoshop" in seg[:16] else f"APP{marker - 0xE0}"
            out.append(kind)
        elif marker == 0xFE:
            out.append("COM")
    eoi = data.rfind(b"\xff\xd9")
    if eoi != -1 and len(data[eoi + 2:].strip(b"\x00")) > 0:
        out.append("data-after-EOI")
    return out


def _png_meta_problems(data: bytes):
    out, pos = [], 8
    while pos + 8 <= len(data):
        n = int.from_bytes(data[pos:pos + 4], "big")
        typ = data[pos + 4:pos + 8]
        pos += 12 + n
        if typ not in PNG_KEEP:
            out.append(typ.decode("latin-1"))
        if typ == b"IEND":
            if data[pos:].strip(b"\x00"):
                out.append("data-after-IEND")
            break
    return out


def content_type_findings(rel: str, data: bytes):
    """content-type: bytes do not match the extension; image-metadata: EXIF/GPS/XMP/IPTC/ICC/text in an image."""
    out = []
    ext = Path(rel).suffix.lower()
    if ext in MAGIC and not data.startswith(MAGIC[ext]):
        out.append((rel, 0, "content-type", f"{ext} file without {ext} signature", rel))
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        probs = _png_meta_problems(data)
    elif data[:3] == b"\xff\xd8\xff":
        probs = _jpeg_meta_problems(data)
    else:
        probs = []
    for pr in probs:
        out.append((rel, 0, "image-metadata", pr, rel))
    return out


def scan_binary(rel: str, data: bytes, depth: int = 0):
    ext = Path(rel).suffix.lower()
    out = []
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        for seg in _png_segments(data):
            _printable_findings(rel, seg, out)
    elif data[:2] == b"\xff\xd8":
        # 1. every marker segment, recursing into images embedded in APPn (EXIF thumbnails, etc.)
        k = 0
        for marker, seg in _jpeg_app_segments(data):
            j = seg.find(b"\xff\xd8\xff")
            if 0xE0 <= marker <= 0xEF and j >= 0 and depth < 3:
                k += 1
                out += scan_binary(f"{rel}!/embedded-{k}.jpg", seg[j:], depth + 1)
        # 2. the whole file as printable runs, every hard rule (covers XMP/ICC text, data after EOI, polyglots)
        _printable_findings(rel, data, out)
    elif ext == ".npy" or data.startswith(b"\x93NUMPY"):
        for seg in _npy_segments(data):
            _printable_findings(rel, seg, out)
    else:
        _printable_findings(rel, data, out)
    return out


def scan_bytes(rel: str, data: bytes):
    if SECRET_FILE_RX.search(rel):
        return [(rel, 0, "secret-file", Path(rel).name, rel)]
    out = []
    for rule, m, key in hard_findings(rel):  # the path itself (private terms, e-mail-like or path-like names)
        if rule == "private-term" or not string_allowed(rule, key, rel, _allowed()):
            out.append((rel, 0, rule, m if rule != "private-term" else "<private term in path>", rel))
    out += content_type_findings(rel, data)
    ext = Path(rel).suffix.lower()
    if ext == ".gz":
        try:
            inner = gzip.decompress(data)
            inner_name = Path(rel).name[:-3] if rel.endswith(".gz") else Path(rel).name + ".inner"
            return out + scan_bytes(f"{rel}!/{inner_name}", inner)
        except Exception:
            pass
    if ext in (".npz", ".zip", ".docx", ".xlsx"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for n in z.namelist():
                    # members are scanned under "<archive path>!/<member>": scopes and allowlists see the outer
                    # path, and a member can never pose as an allowed file such as the allowlist itself
                    out += scan_bytes(f"{rel}!/{n}", z.read(n))
            return out
        except Exception:
            pass
    if b"\x00" not in data[:8192] and (ext in TEXT_EXT or ext == "" or len(data) < 2_000_000):
        try:
            return out + scan_text(rel, data.decode("utf-8"))
        except UnicodeDecodeError:
            pass
    return out + scan_binary(rel, data)


def load_allowlist(path: Path):
    allow = set()
    if path.exists():
        for ln in path.read_text().splitlines():
            if not ln.strip() or ln.startswith("#"):
                continue
            p = ln.split("\t")
            if len(p) >= 3:
                allow.add((p[0], p[1], p[2]))
    return allow


def line_sha(line: str) -> str:
    return hashlib.sha256(line.strip().encode()).hexdigest()[:16]


def iter_files(paths):
    for p in paths:
        p = Path(p)
        if p.is_file():
            yield p
            continue
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for f in filenames:
                yield Path(dirpath) / f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--allowlist", default=str(ROOT / "kit_tools" / "scan_allowlist.tsv"))
    ap.add_argument("--json", help="write all unallowed findings to this JSON file")
    ap.add_argument("--summary", action="store_true", help="print counts only")
    ap.add_argument("--max-print", type=int, default=200)
    ap.add_argument("--rules", help="comma list: only report these rules")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    allow = load_allowlist(Path(a.allowlist))
    only = set(a.rules.split(",")) if a.rules else None
    if a.paths:
        files = list(iter_files(a.paths))
    else:
        files = None
        try:  # whole repository: tracked and untracked-but-not-ignored files (what a commit would contain)
            import subprocess
            out = subprocess.run(["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                                 check=True, capture_output=True).stdout.decode()
            files = [root / f for f in out.split("\0") if f and (root / f).is_file()]
        except Exception:
            files = None
        if not files:
            files = list(iter_files([root]))
    bad = []
    allowed = 0
    for f in files:
        try:
            rel = str(f.resolve().relative_to(root))
        except ValueError:
            rel = str(f)
        data = f.read_bytes()
        for (r, ln, rule, m, ctx) in scan_bytes(rel, data):
            if only and rule not in only:
                continue
            # line-hash and file-wide entries may suppress heuristic (prose/entropy) rules only;
            # hard rules are suppressed only by exact strings in scan_allowed_strings.tsv
            if rule not in HARD_RULES and ((r, rule, line_sha(ctx)) in allow or (r, rule, "*") in allow):
                allowed += 1
                continue
            bad.append({"path": r, "line": ln, "rule": rule, "match": m, "line_sha16": line_sha(ctx)})
    by_rule = Counter(b["rule"] for b in bad)
    by_file = defaultdict(int)
    for b in bad:
        by_file[b["path"]] += 1
    print(f"scan_private: {len(files)} files scanned, {len(bad)} findings, {allowed} allowlisted (reviewed)")
    if PRIVATE_RX is None and LAYOUT_RX is None:
        print("  private-term and private-layout rules INACTIVE: no private terms supplied (generic rules ran)")
    else:
        print(f"  private-term rule active ({len(PRIVATE_TERMS)} terms), private-layout rule active "
              f"({len(PRIVATE_LAYOUT)} names), from the environment or a local file")
    if STRUCT_SKIPS:
        print("  format-defined binary payloads not text-scanned: " + ", ".join(f"{k} {v}" for k, v in sorted(STRUCT_SKIPS.items())))
    for rule, n in sorted(by_rule.items()):
        print(f"  {rule:18s} {n}")
    if not a.summary:
        for b in bad[: a.max_print]:
            print(f"  {b['path']}:{b['line']}: {b['rule']}: {b['match']}")
        if len(bad) > a.max_print:
            print(f"  ... {len(bad) - a.max_print} more")
    if a.json:
        Path(a.json).write_text(json.dumps(bad, indent=1))
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
