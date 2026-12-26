"""Tests for ledger_tool. Run from the kit root:
    python3 -m unittest discover -s ledger_tool -t . -p 'test_*.py'

The workbook tests build a tiny kit (research tree plus contributed rounds) in a temporary directory, so they
run in seconds. They need openpyxl; the hypothesis registry needs PyYAML or falls back to a small parser.
Strings that the privacy scanner must reject are assembled at run time, so this file itself stays clean.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ledger_tool import discover as D
from ledger_tool import mdtext as md
from ledger_tool import numbers as N
from ledger_tool import paths

KIT = paths.KIT
GH = "https://github.com/deucebucket/voynich"

# fake private material, built at run time
FAKE_HOME = "/" + "home" + "/" + "someone" + "/" + "work"
FAKE_MAIL = "who" + "@" + "example.org"
FAKE_TOKEN = "gh" + "p_" + "a" * 30
FAKE_DRIVE = "https://drive." + "google.com/file/d/abc123"
FAKE_OTHER_REPO = "github.com/" + GH.split("/")[3] + "/" + "other-repo"


class RoundDiscovery(unittest.TestCase):
    CASES = {
        "REPORT.md": "1",
        "REPORT2.md": "2",
        "REPORT9.md": "9",
        "REPORT10_FOUNDATION.md": "10",
        "REPORT10b_CORPUS_FIX.md": "10b",
        "scripts15b/REPORT15b_WORLD_LANGUAGES.md": "15b",
        "scripts57/PREREG57B_CURLED_BAR_LIGCH.md": "57b",
        "scripts100/REPORT100A_EYRE_HUDD_PAIRS.md": "100a",
        "scripts100/PREREG100_ADDENDUM_LAVINDE.md": "100",
        "scripts105/ADDENDUM105b_ROBUSTNESS.md": "105b",
        "scripts160c/REPORT160C_AB_VARIANT.md": "160c",
        "scripts172/REPORT172_SOMETHING_NEW.md": "172",
        "scripts_z/REPORT_PROPOSAL_Z_WAVE6A.md": "p-z",
        "scripts_ae3/REPORT_PROPOSAL_AE3_CLUSTERING.md": "p-ae3",
        "docs/wave6/REPORT_PROPOSAL_AC_WAVE6D.md": "p-ac",
    }

    def test_round_of(self):
        for path, want in self.CASES.items():
            self.assertEqual(D.round_of(path), want, path)

    def test_kind(self):
        self.assertEqual(D.kind_of("PREREG100_ADDENDUM_LAVINDE.md"), "Addendum")
        self.assertEqual(D.kind_of("PREREG57B_CURLED_BAR_LIGCH.md"), "Preregistration")
        self.assertEqual(D.kind_of("REPORT_PROPOSAL_Z_WAVE6A.md"), "Report")

    def test_discover_ignores_tools_and_notes(self):
        files = list(self.CASES) + ["tools/bonsai/sweep/REPORT_SWEEP.md", "var/x/REPORT5.md", "scripts5/notes.md"]
        self.assertEqual({d["path"] for d in D.discover_docs(files)}, set(self.CASES))

    def test_order_and_display(self):
        keys = ["c002", "p-ae3", "10b", "2", "160c", "p-z", "10", "p-ae", "100a", "100", "1", "c001"]
        self.assertEqual(sorted(keys, key=D.order_key),
                         ["1", "2", "10", "10b", "100", "100a", "160c", "p-z", "p-ae", "p-ae3", "c001", "c002"])
        self.assertEqual(D.display_round("c001"), "c001")
        self.assertEqual(D.display_round("p-ae3"), "Proposal AE-3")
        self.assertEqual(D.display_round("160c"), "R160c")

    def test_real_research_tree_covers_rounds(self):
        files = D.list_files(KIT / "research")
        rounds = {d["round"] for d in D.discover_docs(files)}
        for need in ("1", "10", "10b", "172"):
            self.assertIn(need, rounds)


class NumbersMatching(unittest.TestCase):
    def test_z_mentions(self):
        ms = N.z_mentions("H2 2.590 / 2.659, z -115; turn 1.0754, z = +3.905, p 0.0006; z(wo_res1) = -3.677; z 3", "t")
        self.assertEqual([m["value"] for m in ms], [-115.0, 3.905, -3.677])

    def test_match_requires_observed_in_clause(self):
        recs = N.records_in({"a": {"real": 2.5898, "null_mean": 2.6589, "null_sd": 0.0006, "n_seeds": 30},
                             "b": {"real": 9.0, "null_mean": 78.0, "null_sd": 0.6, "n_seeds": 30}}, "f.json")
        res = N.match(N.z_mentions("H2 2.590 / 2.659, z -115. Another stat, z -115.0", "t"), recs)
        self.assertEqual(res[0][1]["path"], "$.a")
        self.assertIsNone(res[1][1])

    def test_never_invents(self):
        self.assertIsNone(N.match(N.z_mentions("effect z = +4.2 with obs 0.3", "t"), [])[0][1])


class Markdown(unittest.TestCase):
    def test_plain_and_rows(self):
        self.assertEqual(md.plain("**`a`** [b](c)"), "a b")
        self.assertEqual(md.split_row("| a | b \\| c | d |"), ["a", "b | c", "d"])


class Wording(unittest.TestCase):
    def test_scope_rules(self):
        from ledger_tool import wording as W
        self.assertEqual(W.scope("The mirror proves it reads left to right."), "The mirror supports it reads left to right.")
        self.assertEqual(W.scope("conclusively rejected"), "rejected under the tested controls")
        self.assertEqual(W.scope("verdict CONFIRMED"), "verdict CONFIRMED")
        self.assertEqual(W.scope("This is not a decipherment."), "This is not a decipherment.")
        self.assertEqual(W.lint("Nothing here is a decipherment or a solution."), [])
        self.assertTrue(W.lint("we solved the cipher"))


class Privacy(unittest.TestCase):
    def test_hard_findings(self):
        from ledger_tool import privacy as P
        rules = {r for r, _ in P.findings(f"see {FAKE_HOME} and {FAKE_MAIL} and {FAKE_TOKEN}", prose=False)}
        self.assertTrue({"home-path", "email", "token"} <= rules)
        self.assertTrue(P.findings(FAKE_DRIVE, prose=False))
        self.assertTrue(P.findings("https://" + FAKE_OTHER_REPO, prose=False))

    def test_public_links_accepted_other_repo_links_not(self):
        from ledger_tool import privacy as P
        ok = [f"{GH}/blob/main/research/REPORT.md", f"{GH}/blob/{'a' * 40}/research/scripts5/x.md",
              f"{GH}/tree/main/rounds/c001/scripts", f"{GH}/pull/12", GH]
        for u in ok:
            self.assertEqual(P.findings(u, prose=False), [], u)
        for u in (f"{GH}/issues/5", f"{GH}/blob/main/docs/x.md", f"{GH}/wiki/Home"):
            self.assertTrue(P.findings(u, prose=False), u)

    def test_workbook_failure_lists_sheet_cell_rule(self):
        import openpyxl
        from ledger_tool import privacy as P
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Evidence Ledger"
        ws["C4"] = "stored in " + FAKE_HOME
        with self.assertRaises(P.PrivacyError) as cm:
            P.check_workbook(wb)
        msg = str(cm.exception)
        self.assertIn("Evidence Ledger!C4", msg)
        self.assertIn("home-path", msg)


def make_kit(tmp, with_contrib=True, report_extra=""):
    """A miniature kit: research tree with two rounds and a registry, plus contributed rounds."""
    kit = Path(tmp) / "kit"
    r = kit / "research"
    for d in ("scripts5", "results5", "scripts7", "hypotheses/registry", "hypotheses/constraints", "docs/ledger"):
        (r / d).mkdir(parents=True)
    shutil.copy(KIT / "research" / "docs" / "ledger" / "wording_rules.tsv", r / "docs" / "ledger" / "wording_rules.tsv")
    (r / "docs" / "ledger" / "grades.tsv").write_text(
        "row_id\tround_key\tgrade\tnull_strength\tnull_basis\trationale\tsource\tgraded_by\tscope\n"
        "R5\t5\tHolds\tN/A\tpositive finding\tRejected with z -12.3\tscripts5/REPORT5_TOY.md\tcurated\tall hands\n"
        "R171\t171\tPartial Support\tWEAK\tno power figure stated\tx\tscripts171/REPORT171_X.md\ttools-ledger 2026-11-28\t\n")
    (r / "docs" / "ledger" / "research_questions.tsv").write_text(
        "qid\tquestion\twhy\tarea\tsource\ttested_by\thow_tested\tresult\tgrade\n"
        "RQ001\tIs the toy statistic different from its shuffle?\tBackground.\tToy\t#5\tR5\tShuffle null.\tLower.\t\n")
    shutil.copy(KIT / "research" / "hypotheses" / "scoreboard.py", r / "hypotheses" / "scoreboard.py")
    (r / "hypotheses" / "registry" / "toy.yaml").write_text(
        'id: "toy"\ntitle: "Toy idea"\nfamily: "test"\nowner_words:\n  - "[project hypothesis]"\n'
        'issues: [5]\ngates:\n  G1: {status: "stated", evidence: "x"}\n'
        '  G2: {status: "untested", evidence: "x"}\n  G3: {status: "untested", evidence: "x"}\n'
        '  G4: {status: "rejected", evidence: "Round 5 rejects it"}\n  G5: {status: "untested", evidence: "x"}\n'
        'verdict: "Rejected by round 5."\n')
    (r / "scripts5" / "REPORT5_TOY.md").write_text(
        "# Round 5: toy\n\n## Verdict\n\nThe toy statistic is 0.951 (z -12.3) against its shuffle. The positive "
        "control passes (planted toy found). This proves the toy is real. " + report_extra + "\n")
    (r / "scripts5" / "50_run.py").write_text("print(1)\n")
    (r / "scripts171").mkdir()
    (r / "scripts171" / "REPORT171_X.md").write_text("# Round 171\n\nNo numbers here.\n")
    (r / "scripts7" / "REPORT7_X.md").write_text("# Round 7\n\nNo numbers here.\n")
    (r / "results5" / "toy.json").write_text(json.dumps(
        {"stat": {"real": 0.951, "null_mean": 1.074, "null_sd": 0.01, "n_seeds": 30, "z": -12.3},
         "latin_bede": {"x": 1}, "shuffled": {"x": 2}}))
    if with_contrib:
        c1 = kit / "rounds" / "c001"
        (c1 / "scripts").mkdir(parents=True)
        (c1 / "results").mkdir()
        (c1 / "REPORT.md").write_text("# c001 report\n\nThe statistic is 0.5 against a shuffle null. The positive "
                                      "control passes.\n")
        (c1 / "PREREG.md").write_text("# c001 prereg\n\nPass rule |z| >= 3.\n")
        (c1 / "scripts" / "01_run.py").write_text("print(2)\n")
        (c1 / "results" / "out.json").write_text("{}")
        (c1 / "round.json").write_text(json.dumps({
            "round": "c001", "title": "Toy extension", "question": "Does the toy hold with a second control?",
            "proposed_in": f"{GH}/issues/9", "prereg_pr": f"{GH}/pull/10", "results_pr": f"{GH}/pull/11",
            "contributors": ["alice-example", "bob-example"], "verdict_token": "TOY_CONFIRMED",
            "proposed_grade": "Holds", "null_strength": "STRONG", "null_basis": "positive control 30/30",
            "scope": "toy corpus only", "reproduce": {"commands": ["python3 scripts/01_run.py"], "timeout": 60}}))
        c2 = kit / "rounds" / "c002"
        c2.mkdir()
        (c2 / "REPORT.md").write_text("# c002 replication of R171\n\nSame result as R171.\n")
        (c2 / "round.json").write_text(json.dumps({
            "round": "c002", "kind": "replication", "replicates": "R171", "title": "R171 rerun",
            "question": "Does R171 replicate on an independent machine?", "results_pr": f"{GH}/pull/12",
            "contributors": ["carol-example"], "verdict_token": "REPLICATED", "grade": "Partial Support",
            "graded_by": "maintainer 2026-12-01", "null_strength": "WEAK", "null_basis": "no power figure"}))
    return kit


def build_kit(kit, out, **kw):
    from ledger_tool import build as B
    from ledger_tool import collect as K
    ctx = K.collect(kit, ref="main")
    return B.build(out, ctx, regenerated="2026-01-01", **kw)


class WorkbookBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import openpyxl
        cls.openpyxl = openpyxl
        cls.tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        cls.kit = make_kit(cls.tmp)
        cls.out = cls.tmp / "out.xlsx"
        cls.wb, cls.counts = build_kit(cls.kit, cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def table(self, name, hdr):
        ws = self.wb[name]
        heads = [c.value for c in ws[hdr]]
        return [dict(zip(heads, [c.value for c in row])) for row in ws.iter_rows(min_row=hdr + 1)
                if any(c.value not in (None, "") for c in row)]

    def ev(self, rid):
        return next(r for r in self.table("Evidence Ledger", 10) if r["Round / Test ID"] == rid)

    def test_sheets_and_counts(self):
        self.assertEqual(self.wb.sheetnames, ["Start Here", "Evidence Ledger", "Reports & Summaries", "Numbers",
                                              "Controls", "Hypotheses", "Research Questions", "Provenance"])
        self.assertEqual(self.counts["Evidence Ledger"], 5)  # R5, R171, ungraded R7, c001, c002
        for name in self.wb.sheetnames:
            self.assertNotIn("'", name)  # Google Sheets drops apostrophes from sheet names on import

    def test_project_rows_from_grades_tsv(self):
        r = self.ev("R5")
        self.assertEqual((r["Type"], r["Audit Grade"], r["Null Strength"]), ("Project round", "Holds", "N/A"))
        self.assertEqual(r["Graded By"], "curated (human grade)")
        self.assertEqual(r["Question / Hypothesis Tested"], "Round 5: toy")
        self.assertEqual(r["Source Path"], "research/scripts5/REPORT5_TOY.md")
        self.assertIn("This supports the toy is real", r["Headline Numbers & Intervals"])  # wording rule applied

    def test_report_round_without_grade_is_ungraded(self):
        r = self.ev("R7")
        self.assertEqual(r["Audit Grade"], "Not graded (auto-added)")
        self.assertIn("grades.tsv", r["Audit Notes"])

    def test_contributed_round_row(self):
        r = self.ev("c001")
        self.assertEqual(r["Type"], "Contributed round")
        self.assertEqual(r["Question / Hypothesis Tested"], "Does the toy hold with a second control?")
        self.assertEqual(r["Audit Grade"], "Ungraded (proposed: Holds)")
        self.assertEqual(r["Null Strength"], "STRONG")
        self.assertEqual(r["Null Strength Basis (power / positive control, cited)"], "positive control 30/30")
        self.assertEqual(r["Source (report link, or results PR)"], f"{GH}/pull/11")
        self.assertEqual(r["Contributors (GitHub)"], "alice-example, bob-example")
        self.assertEqual(r["Source Path"], "rounds/c001/REPORT.md")
        self.assertEqual(r["Round Key"], "c001")
        self.assertIn("TOY_CONFIRMED", r["Headline Numbers & Intervals"])
        self.assertEqual(r["Report link (pinned)"], f"{GH}/blob/main/rounds/c001/REPORT.md")
        self.assertIn("python3 scripts/01_run.py", r["Reproducibility Pointer (Scripts / JSONs)"])

    def test_replication_row_and_back_reference(self):
        r = self.ev("c002")
        self.assertEqual(r["Type"], "Replication")
        self.assertEqual(r["Replicates"], "R171")
        self.assertEqual(r["Audit Grade"], "Partial Support")
        self.assertEqual(r["Graded By"], "maintainer 2026-12-01")
        self.assertEqual(r["Source Path"], "rounds/c002/REPORT.md")
        self.assertIn("c002", self.ev("R171")["Independent Replication"])
        self.assertEqual(self.ev("R5")["Independent Replication"], "none yet (not independently replicated)")

    def test_contributed_rows_in_other_sheets(self):
        rs = [r["Report / Round ID"] for r in self.table("Reports & Summaries", 1)]
        self.assertTrue(any(x.startswith("c001") and "REPORT.md" in x for x in rs))
        self.assertTrue(any(x.startswith("c001") and "PREREG.md" in x for x in rs))
        prov = {r["Document"] + r["Round"]: r for r in self.table("Provenance", 1)}
        self.assertIn(f"{GH}/blob/main/rounds/c001/REPORT.md", [r["GitHub URL (document, pinned)"] for r in prov.values()])
        ctl = [r["Round"] for r in self.table("Controls", 1)]
        self.assertIn("c001", ctl)

    def test_numbers_formulas(self):
        rows = self.table("Numbers", 1)
        hit = [r for r in rows if r["Testable from sheet"] == "YES"]
        self.assertEqual(len(hit), 1)
        r = hit[0]
        self.assertTrue(str(r["z = (obs - mean) / sd  [formula]"]).startswith("=IF("))
        self.assertTrue(str(r["Check: formula z vs reported  [formula]"]).startswith("=IF("))
        self.assertAlmostEqual(r["Observed"], 0.951)
        self.assertEqual(r["n seeds / null draws"], 30)
        self.assertEqual(r["Results file"], "research/results5/toy.json")

    def test_every_row_graded_or_ungraded(self):
        from ledger_tool import grades as G
        for r in self.table("Evidence Ledger", 10):
            ok = r["Audit Grade"] in G.GRADES or r["Audit Grade"].startswith(("Ungraded", "Not graded"))
            self.assertTrue(ok, r["Round / Test ID"])
            self.assertTrue(r["Null Strength"] in G.NULL_STRENGTHS or r["Null Strength"] == "not assessed")

    def test_links_point_only_at_the_public_repo(self):
        import re
        seen = 0
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if not isinstance(c.value, str):
                        continue
                    self.assertNotIn("drive.google", c.value)
                    self.assertNotIn("/issues/", c.value.replace(f"{GH}/issues/", ""))
                    for u in re.findall(r"https?://[^\s)\"']+", c.value):
                        seen += 1
                        self.assertTrue(u.startswith(GH), f"{ws.title}!{c.coordinate}: {u}")
        self.assertGreater(seen, 10)
        for r in self.table("Provenance", 1):
            self.assertTrue(r["GitHub URL (document, pinned)"].startswith(f"{GH}/blob/main/research/")
                            or r["GitHub URL (document, pinned)"].startswith(f"{GH}/blob/main/rounds/"))

    def test_start_here_states_limits(self):
        text = " ".join(str(c.value) for c in self.wb["Start Here"]["B"] if c.value)
        self.assertIn("generated from the repository alone", text)
        self.assertIn("not a decipherment", text.replace("Nothing in this ledger is a decipherment or a solution.",
                                                         "not a decipherment"))
        self.assertIn("Ungraded (proposed: ...)", text)

    def test_privacy_check_passes_on_clean_build(self):
        from ledger_tool import privacy as P
        self.assertEqual(P.scan_workbook(self.wb), [])

    def test_frozen_and_filtered(self):
        for name in ("Numbers", "Provenance", "Research Questions", "Evidence Ledger"):
            self.assertIsNotNone(self.wb[name].freeze_panes)
            self.assertTrue(self.wb[name].auto_filter.ref)

    def test_summary_block(self):
        ws = self.wb["Evidence Ledger"]
        self.assertIn("COUNTIF(D$11:D$", ws["B5"].value)
        self.assertEqual(ws["I4"].value, "Null Strength")
        self.assertEqual(ws["A1"].value, "Voynich Manuscript: Evidence Ledger (statistical tests against controls)")

    def test_hypotheses_and_questions(self):
        self.assertEqual(self.counts["Hypotheses"], 1)
        rq = list(self.wb["Research Questions"].iter_rows(min_row=2, values_only=True))
        self.assertEqual(rq[0][1], "Is the toy statistic different from its shuffle?")
        self.assertIn("R5: Holds", rq[0][8])

    def test_saved_file_reloads(self):
        wb = self.openpyxl.load_workbook(self.out)
        self.assertEqual(wb.sheetnames, self.wb.sheetnames)


class BuildFailures(unittest.TestCase):
    def test_privacy_failure_in_contributed_cell(self):
        from ledger_tool import privacy as P
        tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        try:
            kit = make_kit(tmp)
            rj = kit / "rounds" / "c001" / "round.json"
            data = json.loads(rj.read_text())
            data["question"] = "Was it run from " + FAKE_HOME + " ?"
            rj.write_text(json.dumps(data))
            with self.assertRaises(P.PrivacyError) as cm:
                build_kit(kit, tmp / "out.xlsx")
            msg = str(cm.exception)
            self.assertIn("Evidence Ledger!C", msg)
            self.assertIn("home-path", msg)
            self.assertFalse((tmp / "out.xlsx").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_privacy_failure_in_research_text(self):
        from ledger_tool import privacy as P
        tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        try:
            kit = make_kit(tmp, with_contrib=False, report_extra="Stored in " + FAKE_HOME + ".")
            with self.assertRaises(P.PrivacyError) as cm:
                build_kit(kit, tmp / "out.xlsx")
            self.assertIn("rule home-path", str(cm.exception))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_bad_round_json_is_reported(self):
        from ledger_tool import contrib as CT
        tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        try:
            kit = make_kit(tmp)
            rj = kit / "rounds" / "c001" / "round.json"
            data = json.loads(rj.read_text())
            data["grade"] = "Probably holds"
            rj.write_text(json.dumps(data))
            with self.assertRaises(CT.ContribError) as cm:
                build_kit(kit, tmp / "out.xlsx")
            self.assertIn("grade", str(cm.exception))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_base_workbook_curated_rows_kept(self):
        import openpyxl
        tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        try:
            kit = make_kit(tmp, with_contrib=False)
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Evidence Ledger"
            heads = list(__import__("ledger_tool.build", fromlist=["x"]).EV_BASE) + ["Audit Notes", "Row Origin"]
            for c, h in enumerate(heads, 1):
                ws.cell(10, c, h)
            row = ["R5", "Toy", "Curated question?", "Holds", "curated numbers", "PASS", "results5/toy.json", "REPORT5",
                   "a note", "curated"]
            for c, v in enumerate(row, 1):
                ws.cell(11, c, v)
            extra = wb.create_sheet("Baseline (R1-104)")
            extra["A1"] = "curated baseline cell"
            base = tmp / "base.xlsx"
            wb.save(base)
            out, _ = build_kit(kit, tmp / "out.xlsx", base_path=base)
            ev = [[c.value for c in r] for r in out["Evidence Ledger"].iter_rows(min_row=11)]
            r5 = [r for r in ev if r[0] == "R5"]
            self.assertEqual(len(r5), 1)
            self.assertEqual(r5[0][2], "Curated question?")
            self.assertIn("curated", r5[0][9])
            self.assertEqual(out["Baseline (R1-104)"]["A1"].value, "curated baseline cell")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Provenance(unittest.TestCase):
    def test_git_ref_falls_back_to_main(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch("subprocess.check_output", side_effect=OSError("no git")):
                self.assertEqual(paths.git_ref(d), "main")

    @unittest.skipUnless(shutil.which("git"), "git needed")
    def test_git_ref_pins_to_head(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q"], cwd=d, check=True)
            (Path(d) / "f").write_text("x")
            subprocess.run(["git", "add", "f"], cwd=d, check=True)
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t" + "@" + "t.invalid", "commit", "-qm", "i"],
                           cwd=d, check=True)
            ref = paths.git_ref(d)
            self.assertRegex(ref, r"^[0-9a-f]{40}$")
            self.assertEqual(paths.blob(ref, "research/x.md"), f"{GH}/blob/{ref}/research/x.md")


class Upload(unittest.TestCase):
    def test_refuses_without_yes(self):
        from ledger_tool import upload as U
        with self.assertRaises(U.UploadError) as cm:
            U.upload("x.xlsx", "ID", "myremote", "Folder/x.xlsx", False)
        self.assertIn("--yes", str(cm.exception))

    def test_refuses_in_ci(self):
        from ledger_tool import upload as U
        with mock.patch.dict(os.environ, {"CI": "true"}):
            with self.assertRaises(U.UploadError) as cm:
                U.upload("x.xlsx", "ID", "myremote", "Folder/x.xlsx", True)
        self.assertIn("CI", str(cm.exception))

    def test_cli_requires_remote_and_sheet_id(self):
        from ledger_tool import cli
        with self.assertRaises(SystemExit):
            cli.main(["upload", "--xlsx", "x.xlsx", "--yes"])

    def test_no_default_ids_in_code(self):
        src = (Path(__file__).parent / "upload.py").read_text()
        self.assertNotIn("1ACHZz8m", src)


class GradesFile(unittest.TestCase):
    def test_grades_tsv_vocabulary(self):
        from ledger_tool import grades as G
        rows = G.load_grades_list(KIT / "research" / "docs" / "ledger" / "grades.tsv")
        ids = [r["row_id"] for r in rows]
        self.assertEqual(len(ids), len(set(ids)), "duplicate row_id in grades.tsv")
        for r in rows:
            self.assertIn(r["grade"], G.GRADES, r["row_id"])
            self.assertIn(r["null_strength"], G.NULL_STRENGTHS, r["row_id"])
            if r["null_strength"] != "N/A":
                self.assertTrue(r["null_basis"], f"{r['row_id']}: a null needs a cited basis")


class PackageIsClean(unittest.TestCase):
    def test_scanner_passes_on_the_package(self):
        """The package carries no personal name, home path, host name, e-mail, token or Drive link."""
        # the source files only: out/ holds generated files (ignored by git) that carry report excerpts
        src = sorted(str(p) for p in (KIT / "ledger_tool").iterdir() if p.is_file() and p.name != ".DS_Store")
        proc = subprocess.run(["python3", str(KIT / "kit_tools" / "scan_private.py"), *src,
                               "--root", str(KIT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout[-2000:])


if __name__ == "__main__":
    unittest.main()
