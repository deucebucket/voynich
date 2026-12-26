# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Write the role maps to results23/role_collapse_R1.json.  Run and committed BEFORE the
controls (prereg: "the collapse map is written before the controls run")."""
import json, sys, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import roles
from sf23.paths import RESULTS

out = {
    "written": datetime.date.today().isoformat(),
    "source": "an external reference implementation of VADUGWI V8.6 (not published in this kit)",
    "R1": roles.R1,
    "collapse_27_to_7": roles.COLLAPSE_27_TO_7,
    "R2": roles.R2,
    "R2_dropped_as_lexicon_bound": roles.LEXICON_BOUND,
    "upos_to_7": roles.UPOS_TO_7,
    "core_items": roles.CORE,
    "structures_in_R1_roles": roles.STRUCTURES,
    "R2_to_R1_index": roles.r2_to_r1(),
}
(RESULTS / "role_collapse_R1.json").write_text(json.dumps(out, indent=1))
print("wrote", RESULTS / "role_collapse_R1.json", len(roles.R2), "R2 roles")
