"""Tests for kit_tools/scan_private.py: the scanner must fail closed.

Run:  python3 -m unittest kit_tools/test_scan_private.py
Test strings that would trip the scanner are assembled at runtime so this file itself scans clean.
"""
import io
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_private as SP  # noqa: E402

AT = "@"


def rules(findings):
    return [f[2] for f in findings]


class EmailRule(unittest.TestCase):
    def scan(self, rel, text):
        return SP.scan_bytes(rel, text.encode())

    def test_uppercase_email(self):
        addr = "JOHN.DOE" + AT + "EXAMPLE.COM"
        self.assertIn("email", rules(self.scan("docs/x.md", f"contact {addr} today")))

    def test_mixed_case_allowed_string_is_still_matched_case_insensitively(self):
        addr = "NoReply" + AT + "Anthropic.COM"   # allowed address, different case: allowed after lower-casing
        self.assertNotIn("email", rules(self.scan("docs/x.md", f"by {addr}")))

    def test_unusual_tlds(self):
        for tld in ("info", "co", "us", "museum", "xyz", "Co"):
            addr = "someone" + AT + "mail-host." + tld
            self.assertIn("email", rules(self.scan("docs/x.md", f"write to {addr}.")), tld)

    def test_email_inside_json_string(self):
        addr = "a.person" + AT + "university.edu"
        doc = json.dumps({"note": "sent by " + addr, "n": 3})
        self.assertIn("email", rules(self.scan("research/results1/x.json", doc)))

    def test_email_like_file_name_is_reported(self):
        name = "score_v1map" + AT + "lm.json"     # formerly skipped silently; now reported unless allowlisted
        self.assertIn("email", rules(self.scan("research/scripts1/x.py", f"open('{name}')")))

    def test_email_in_file_path(self):
        addr = "someone" + AT + "example.org"
        f = SP.scan_bytes(f"research/data1/{addr}.txt", b"plain text")
        self.assertIn("email", rules(f))  # the path itself is scanned too

    def test_email_in_binary_png_text_chunk(self):
        addr = "Hidden.Person" + AT + "Example.Info"
        png = b"\x89PNG\r\n\x1a\n"

        def chunk(t, body):
            return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        png += chunk(b"zTXt", b"Author\x00\x00" + zlib.compress(addr.encode()))
        png += chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"")
        self.assertIn("email", rules(SP.scan_bytes("research/results1/x.png", png)))

    def test_email_in_random_binary_is_reported(self):
        blob = b"\x00\x01\x02" + ("zcS" + AT + "6.bLUH").encode() + b"\x00\xff"
        self.assertIn("email", rules(SP.scan_bytes("research/results1/x.bin", blob)))


class OtherHardRules(unittest.TestCase):
    def test_github_pat_token(self):
        tok = "github" + "_pat_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        self.assertIn("token", rules(SP.scan_bytes("docs/x.md", f"token {tok}".encode())))

    def test_home_path_runner_not_skipped(self):
        p = "/home/" + "runner/work/x"
        self.assertIn("home-path", rules(SP.scan_bytes("docs/x.md", p.encode())))

    def test_tailnet_host_any_case(self):
        h = "box.Tail1234." + "TS.NET"
        self.assertIn("host-name", rules(SP.scan_bytes("docs/x.md", h.encode())))

    def test_private_repo_link_in_research_reported(self):
        url = "https://github.com/" + "deucebucket/voynich/issues/12"
        self.assertIn("private-link", rules(SP.scan_bytes("research/REPORT.md", url.encode())))

    def test_public_repo_link_in_kit_docs_allowed(self):
        url = "https://github.com/" + "deucebucket/voynich/issues/12"
        self.assertNotIn("private-link", rules(SP.scan_bytes("docs/HOW.md", url.encode())))

    def test_other_repo_of_account_reported(self):
        url = "https://github.com/" + "deucebucket/voynich-" + "example"
        r = rules(SP.scan_bytes("docs/HOW.md", url.encode()))
        self.assertIn("private-link", r)
        self.assertIn("account-handle", r)

    def test_line_hash_allowlist_never_suppresses_hard_rules(self):
        self.assertIn("email", SP.HARD_RULES)
        self.assertIn("private-term", SP.HARD_RULES)


class Prefilter(unittest.TestCase):
    """The cheap prefilter must never hide a regex match."""
    SAMPLES = [
        "x " + "github" + "_pat_" + "A" * 30, "Bearer " + "abcdefghijklmnopqrstuvwxyz", "BOX.TAIL.TS.NET",
        "C:\\Users\\someone\\x", "~/notes", "/var/home/" + "u/x", "10.1.2.3", "100.64.0.1", "172.16.0.1",
        "192.168.1.1", "API_KEY = 'abcdefghijkl'", "drive.google" + ".com/file/d/x", "gdrive" + ":backups",
        "someone" + AT + "Example.Info",
    ]

    def test_prefilter_superset(self):
        for line in self.SAMPLES:
            low = line.lower()
            for name, rx in SP.HARD:
                if rx.search(line):
                    self.assertTrue(SP.PREFILTER[name](line, low), f"{name} prefilter hides {line!r}")


class AllowedStrings(unittest.TestCase):
    def test_rows_need_reason(self):
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as fh:
            fh.write("email\texact\tx" + AT + "y.org\t*\t\n")
        with self.assertRaises(SystemExit):
            SP.load_allowed_strings(Path(fh.name))

    def test_exact_only(self):
        allowed = [dict(rule="email", match="exact", string="a" + AT + "b.org", scope="*", reason="t")]
        self.assertTrue(SP.string_allowed("email", "a" + AT + "b.org", "x", allowed))
        self.assertFalse(SP.string_allowed("email", "aa" + AT + "b.org", "x", allowed))
        self.assertFalse(SP.string_allowed("email", "a" + AT + "b.org.evil", "x", allowed))

    def test_url_match_does_not_accept_sibling_repo(self):
        allowed = [dict(rule="account-handle", match="url", string="github.com/o/voynich", scope="*", reason="t")]
        self.assertTrue(SP.string_allowed("account-handle", "github.com/o/voynich/blob/main/x", "x", allowed))
        self.assertFalse(SP.string_allowed("account-handle", "github.com/o/voynich-example", "x", allowed))


class ArchivesAndImages(unittest.TestCase):
    def test_zip_member_named_like_allowlist_is_not_trusted(self):
        handle = "deuce" + "bucket"           # an allowed string inside the real allowlist file
        buf = io.BytesIO()
        import zipfile
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("kit_tools/scan_allowed_strings.tsv", f"contact {handle} here\n")
        f = SP.scan_bytes("research/results1/bundle.zip", buf.getvalue())
        self.assertIn("account-handle", rules(f))
        self.assertTrue(all("!/" in x[0] for x in f if x[2] == "account-handle"))

    def test_zip_member_path_scoped_to_outer_archive(self):
        name = "score_v1map" + AT + "lm.json"  # allowed only under research/results108/ etc.
        buf = io.BytesIO()
        import zipfile
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr(name, "{}")
        f = SP.scan_bytes("docs/bundle.zip", buf.getvalue())
        self.assertIn("email", rules(f))

    def test_jpeg_payload_after_eoi(self):
        addr = "hidden" + AT + "payload.example"
        jpg = (b"\xff\xd8" + b"\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
               + b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00" + bytes(range(1, 60)) + b"\xff\xd9"
               + addr.encode())
        self.assertIn("email", rules(SP.scan_bytes("research/results1/x.jpg", jpg)))

    def test_jpeg_embedded_thumbnail_is_scanned(self):
        addr = "thumb" + AT + "inside.example"
        thumb = b"\xff\xd8\xff\xfe\x00" + bytes([len(addr) + 2]) + addr.encode() + b"\xff\xd9"
        app1 = b"Exif\x00\x00" + b"\x00" * 8 + thumb
        jpg = (b"\xff\xd8" + b"\xff\xe1" + (len(app1) + 2).to_bytes(2, "big") + app1
               + b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00" + b"\x00" * 20 + b"\xff\xd9")
        f = SP.scan_bytes("research/results1/y.jpg", jpg)
        self.assertTrue(any(x[2] == "email" and "embedded" in x[0] for x in f), f)

    def test_png_payload_after_iend(self):
        addr = "after" + AT + "iend.example"
        def chunk(t, body):
            return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"") + addr.encode()
        self.assertIn("email", rules(SP.scan_bytes("research/results1/z.png", png)))


class PrivateTerms(unittest.TestCase):
    """Private terms come only from the environment or a git-ignored local file; a fake term is used here."""

    def setUp(self):
        import importlib, os
        self.os = os
        self.old = os.environ.get("KIT_PRIVATE_TERMS")
        os.environ["KIT_PRIVATE_TERMS"] = "zorblax,word:quindle"
        self.SP = importlib.reload(SP)

    def tearDown(self):
        import importlib
        if self.old is None:
            self.os.environ.pop("KIT_PRIVATE_TERMS", None)
        else:
            self.os.environ["KIT_PRIVATE_TERMS"] = self.old
        importlib.reload(SP)

    def test_substring_and_word_terms(self):
        f = self.SP.scan_bytes("docs/x.md", b"zorblax_eye and Quindle here, not quindles")
        self.assertEqual(rules(f).count("private-term"), 2)

    def test_term_in_path(self):
        self.assertIn("private-term", rules(self.SP.scan_bytes("data/ZORBLAX_notes.json", b"{}")))

    def test_no_terms_means_rule_inactive_but_generic_rules_run(self):
        import importlib
        self.os.environ["KIT_PRIVATE_TERMS"] = ""
        self.os.environ["KIT_PRIVATE_TERMS_FILE"] = "/nonexistent"
        try:
            M = importlib.reload(SP)
            self.assertIsNone(M.PRIVATE_RX)
            self.assertIn("email", rules(M.scan_bytes("docs/x.md", ("a.b" + AT + "c.org").encode())))
        finally:
            self.os.environ.pop("KIT_PRIVATE_TERMS_FILE", None)


class NewRules(unittest.TestCase):
    def test_ipv6_global(self):
        addr = "2a02" + ":8108:1240:5c00:" + "f1:23ab:cd45:6789"
        self.assertIn("ipv6", rules(SP.scan_bytes("docs/x.md", f"IP address: {addr}".encode())))

    def test_time_is_not_ipv6(self):
        self.assertNotIn("ipv6", rules(SP.scan_bytes("docs/x.md", b"at 2026:11:22 11:27:38 local")))

    def test_dash_joined_session_path(self):
        frag = "-var" + "-home-someone-projects/0f3e9a2c-1b4d-4c8e-9a7f-5d6e2b1c3a90/scratch" + "pad/x"
        self.assertIn("session-path", rules(SP.scan_bytes("research/x.py", frag.encode())))

    def test_uuid_in_public_url_is_not_a_session_path(self):
        u = "0f3e9a2c-1b4d-4c8e-9a7f-5d6e2b1c3a90"
        lib = "https://iiif.example.org/iiif/manifest/" + u + "/manifest.json"
        self.assertNotIn("session-path", rules(SP.scan_bytes("research/x.csv", ("a," + lib + ",b").encode())))
        agent = "https://clau" + "de.ai/x/" + u + "/y"
        self.assertIn("session-path", rules(SP.scan_bytes("research/x.csv", agent.encode())))
        local = "/data/run/" + u + "/out.json"
        self.assertIn("session-path", rules(SP.scan_bytes("research/x.csv", local.encode())))
        both = lib + " copied to /data/run/" + u + "/out.json"
        self.assertIn("session-path", rules(SP.scan_bytes("research/x.csv", both.encode())))

    def test_private_layout_names_come_from_the_runtime_list(self):
        import importlib, os
        old = {k: os.environ.get(k) for k in ("KIT_PRIVATE_TERMS", "KIT_PRIVATE_TERMS_FILE")}
        os.environ["KIT_PRIVATE_TERMS"] = "layout:some-worktree => checkout"
        try:
            M = importlib.reload(SP)
            line = 'WT = ROOT / "var/some-worktree"'
            self.assertIn("private-layout", rules(M.scan_bytes("research/scripts1/x.py", line.encode())))
            self.assertNotIn("private-term", rules(M.scan_bytes("research/scripts1/x.py", line.encode())))
            import scrub
            S = importlib.reload(scrub)
            self.assertEqual(S._layout_sub(line), 'WT = ROOT / "var/checkout"')
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
            importlib.reload(SP)

    def test_error_page(self):
        self.assertIn("error-page", rules(SP.scan_bytes("docs/x.html", b"Sensitive client information")))

    def test_html_saved_as_jpg(self):
        self.assertIn("content-type", rules(SP.scan_bytes("research/pages/x.jpg", b"<!DOCTYPE html><html>")))

    def test_png_exif_gps_flagged(self):
        def chunk(t, body):
            return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        png += chunk(b"eXIf", b"MM\x00*GPS") + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"")
        self.assertIn("image-metadata", rules(SP.scan_bytes("research/results1/g.png", png)))


class NoEncodedPrivateTerms(unittest.TestCase):
    """No file may contain a hash or encoding of a private term (runs when the maintainer supplies the terms)."""

    def test_repository_has_no_encodings(self):
        import base64, codecs, hashlib, subprocess
        terms = [(t, w, r) for t, w, r, _k in SP.load_private_entries()]
        if not terms or "zorblax" in [t for t, _, _ in terms]:
            self.skipTest("private terms not supplied (KIT_PRIVATE_TERMS or a local terms file)")
        needles, word_needles = set(), set()
        for t, whole, _ in terms:
            for v in {t, t.capitalize(), t.upper()}:
                b = v.encode()
                for salt in (b"", b"kit-scan-v1:"):
                    for h in ("md5", "sha1", "sha256", "sha512"):
                        needles.add(hashlib.new(h, salt + b).hexdigest()[:12].encode())
                needles.add(base64.b64encode(b).rstrip(b"="))
                needles.add(base64.b32encode(b).rstrip(b"="))
                needles.add(b.hex().encode())
                needles.add(v.encode("utf-16-le"))
                needles.add(", ".join(str(ord(c)) for c in v).encode())
                needles.add(",".join(str(ord(c)) for c in v).encode())
                # letter-only encodings (rot13, reversed) are matched as separate tokens: short letter runs occur
                # by chance inside words and inside base64 data
                word_needles.add(codecs.encode(v, "rot13").encode())
                word_needles.add(v[::-1].encode())
        needles = sorted({n.lower() for n in needles if len(n) >= 5})
        import re as _re
        wrx = _re.compile(b"(?<![a-z0-9+/])(?:" + b"|".join(_re.escape(n.lower()) for n in word_needles) + b")(?![a-z0-9+/=])") \
            if word_needles else None
        root = Path(__file__).resolve().parent.parent
        files = subprocess.run(["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                               capture_output=True, check=True).stdout.decode().split("\0")
        hits = []
        for f in files:
            p = root / f
            if f and p.is_file() and f != "kit_tools/private_terms.local":
                data = p.read_bytes().lower()
                if any(n in data for n in needles) or (wrx is not None and wrx.search(data)):
                    hits.append(f)
        self.assertEqual(hits, [], f"files with an encoding of a private term: {hits[:20]}")


if __name__ == "__main__":
    unittest.main()
