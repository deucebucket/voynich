# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 26 task 1: curated prior-research notes by page -> data26/prior_research_by_page.json.
Data only.  Sources: ledger/claims/*.md + ledger/INDEX.md (global claims), data24/later_writings.json (later writing),
data/eva_words.jsonl metadata (Currier language, Davis hand per folio), and per-folio notes read from voynich.nu quire pages /
writing page / Wikipedia on 2026-11-21 (curated below; fetched through a summarising reader, so wording is close but not guaranteed verbatim).
No claim here is ours; every entry cites its source.  Run: python3 scripts26/260_prior_research.py"""
import json, re, pathlib, sqlite3, collections
BASE = pathlib.Path(__file__).resolve().parent.parent
VN = "https://voynich.nu/"
WIKI = "https://en.wikipedia.org/wiki/Voynich_manuscript"
Q = lambda n: f"{VN}q{n:02d}/index.html"
ENTRIES = []

def add(**k):
    k.setdefault("position", None); k.setdefault("our_test", None); k.setdefault("notes", None)
    k.setdefault("kind", "note"); ENTRIES.append(k)

# ---------------- workshop page id mapper ----------------
db = sqlite3.connect(f"file:{BASE/'var/workshop.db'}?mode=ro", uri=True)
WP = [(r[0], r[1]) for r in db.execute("select page,label from pages where manuscript='voynich' order by page_order")]
WPSET = {p for p, _ in WP}
def workshop_page(folio):
    if folio is None: return None, None
    m = re.fullmatch(r"f(\d+)([rv])(\d?)", folio)
    if not m: return None, None
    n, s, sub = m.groups()
    if folio in WPSET: return folio, "exact"
    if f"f{n}{s}" in WPSET: return f"f{n}{s}", "exact" if not sub else "approximate"
    hits = [p for p, l in WP if re.search(rf"(?<!\d){n}{s}(?![\d])", l)]
    if not hits: return None, None
    if len(hits) > 1 and sub: hits = [hits[min(int(sub), len(hits)) - 1]]
    return hits[0], "approximate"

# ---------------- global claims from the ledger ----------------
idx = (BASE / "ledger/INDEX.md").read_text()
status_by_file = {}
for ln in idx.splitlines():
    m = re.match(r"\| \[(.+?)\]\(claims/(.+?)\) \| (.+?) \| (.+?) \| (.*?) \| (.*?) \|", ln)
    if m: status_by_file[m.group(2)] = (m.group(1), m.group(3), m.group(4))
def map_status(s):
    s = s.lower()
    if s.startswith("refuted") or "refuted" in s.split(";")[0]: return "refuted"
    if s.startswith("untestable"): return "untested"
    if s.startswith("contested"): return "disputed"
    if s.startswith("supported") or s.startswith("measurement supported") or s.startswith("entropy gap supported"): return "accepted"
    return "disputed"
RETEST = {"timm-schinner-self-citation.md": "ledger/retests/self-citation-local-similarity/",
          "montemurro-zanette-keywords.md": "ledger/retests/keyword-section-information/",
          "gaskell-bowern-gibberish.md": "ledger/retests/wordlen-autocorrelation/",
          "naibbe-cipher.md": "ledger/claims/naibbe-cipher.md (retests by rounds in this repo)"}
for f in sorted((BASE / "ledger/claims").glob("*.md")):
    t = f.read_text()
    title, year, stat = status_by_file.get(f.name, (f.stem, "", ""))
    cit = re.search(r"## Citation\n(.+?)\n\n", t, re.S); cit = cit.group(1) if cit else ""
    url = re.search(r"https?://[^\s)>\"']+", cit)
    claim = re.search(r"## Exact claim\n(.+?)\n\n", t, re.S); claim = claim.group(1).strip() if claim else ""
    add(page=None, scope="global", researcher=title, year=year, claim=claim[:700],
        status=map_status(stat), status_text=stat, source_url=url.group(0).rstrip(".,") if url else None,
        source_local=f"ledger/claims/{f.name}", kind="global_claim",
        our_test=RETEST.get(f.name) or ("ledger claim file lists a verdict on ten audit holes; no own retest" if True else None),
        confidence="high (as a record of what the paper claims); status from this repo's ledger", workshop_page=None)
for e in ENTRIES: e["workshop_page_match"] = None

# ---------------- ledger: physical examination, per folio ----------------
add(page="f8r", researcher="G. Hodgins (Univ. of Arizona AMS lab)", year=2009, kind="radiocarbon",
    claim="Parchment sample (Herbal A, Tepenec-signature bifolium f8): 14C fraction 0.9409 +- 0.0044, 489 +- 38 BP. All four samples combined: parchment dates 1404-1438 (95%).",
    status="accepted", source_url="https://www.voynich.nu/extra/carbon.html", source_local="ledger/claims/radiocarbon-dating.md",
    confidence="high; dates the animal, not the writing; sheet f8 (recto/verso not specified in source)", our_test=None)
add(page="f26r", researcher="G. Hodgins (Univ. of Arizona AMS lab)", year=2009, kind="radiocarbon",
    claim="Parchment sample (Herbal B, f26): 0.9380 +- 0.0041, 514 +- 35 BP; part of the combined 1404-1438 date. Ink samples also taken from f26 (McCrone 2009).",
    status="accepted", source_url="https://www.voynich.nu/extra/carbon.html", source_local="ledger/claims/radiocarbon-dating.md", confidence="high; leaf f26, side not specified", our_test=None)
add(page="f47r", researcher="G. Hodgins (Univ. of Arizona AMS lab)", year=2009, kind="radiocarbon",
    claim="Parchment sample (Herbal A, thick parchment, f47): 0.9389 +- 0.0041, 506 +- 35 BP; part of the combined 1404-1438 date. Ink samples also taken from f47 (McCrone 2009).",
    status="accepted", source_url="https://www.voynich.nu/extra/carbon.html", source_local="ledger/claims/radiocarbon-dating.md", confidence="high; leaf f47, side not specified", our_test=None)
add(page="f68r1", researcher="G. Hodgins (Univ. of Arizona AMS lab)", year=2009, kind="radiocarbon",
    claim="Parchment sample (astronomical foldout, f68): 0.9338 +- 0.0041, 550 +- 35 BP; part of the combined 1404-1438 date.",
    status="accepted", source_url="https://www.voynich.nu/extra/carbon.html", source_local="ledger/claims/radiocarbon-dating.md", confidence="high; folio f68 foldout, which part sampled not specified", our_test=None)
add(page="f1r", position="right margin", researcher="Multispectral imaging 2014/2024 (Lazarus Project; analysis by L. Fagin Davis)", year=2024, kind="multispectral",
    claim="Imaging shows three columns of letters in the right margin: Roman alphabets beside Voynich characters, an early substitution-key attempt; Davis attributes the hand to Johannes Marcus Marci (owner 1660s) and says it will probably not help decipherment.",
    status="accepted", source_url="https://en.wikipedia.org/wiki/Voynich_manuscript", source_local="ledger/claims/multispectral-imaging.md",
    confidence="medium (attribution tentative)", our_test=None)
add(page="f1r", position="bottom margin", researcher="Multispectral imaging (ledger summary)", year=2024, kind="multispectral",
    claim="The erased ownership inscription of Jacobus Sinapius ('Jacobi a Tepenecz') is confirmed.", status="accepted",
    source_url="https://en.wikipedia.org/wiki/Voynich_manuscript", source_local="ledger/claims/multispectral-imaging.md", confidence="medium", our_test=None)
add(page=None, scope="global", researcher="Multispectral imaging (ledger summary)", year=2024, kind="multispectral",
    claim="Ten pages imaged under about a dozen wavelengths: no palimpsest/undertext found on those pages; ink consistent with iron gall, pigments period-consistent (McCrone 2009). Wikipedia: protein testing found calfskin and multispectral analysis found no earlier writing beneath.",
    status="accepted", source_url=WIKI, source_local="ledger/claims/multispectral-imaging.md", confidence="high for the imaged pages; ten of about 230", our_test=None)

# ---------------- f1r ----------------
add(page="f1r", position="upper left (two initials) and left margin (third mark)", researcher="R. Zandbergen (voynich.nu)", year=2025, kind="red_marks",
    claim="'there are three red so-called doodles which have been drawn in the same way as the illustrations in the MS, namely with outline drawings in ink, and afterwards painted in red.' 'The two symbols left to the second and third paragraphs may be topic markers, of a type also found in other manuscripts.' 'The two symbols are drawn or painted with flaring strokes ending in swallowtail serifs.' 'there is another red mark vaguely looking like 29 below it.'",
    status="untested", source_url=Q(1), confidence="high (quoted from page text)", our_test="results26/f1r_red_marks.json (image search for similar red shapes elsewhere)")
add(page="f1r", position="left of paragraphs 2 and 3", researcher="R. Zandbergen (voynich.nu, writing page)", year=2025, kind="red_marks",
    claim="'there are two initials highlighted in red on the first page of the MS, which are not standard characters in the Voynich MS alphabet.' 'These symbols have been used for centuries as emphasis or paragraph markers.' (discussed with a blog post by J.K. Petersen)",
    status="untested", source_url=VN + "writing.html", confidence="high", our_test="results26/f1r_red_marks.json")
add(page="f1r", position="red symbols", researcher="J. Stolfi", year=None, kind="red_marks",
    claim="Stolfi's f1r notes describe conspicuous red-ink symbols (two in an early note, three in the later one). Reported in them: Zandbergen observes that the top one resembles a classical symbol for Aries while the bottom one has defied interpretation; earlier suggestions that they may be abbreviations for 'Koenig'/'Koeniginn'; Zandbergen (1 Feb 1999) thought one resembles the old Greek Virgo symbol drawn on its side but was not sure; Stolfi has also suggested that other 'weirdos' on f1r are Chinese characters copied upside-down.",
    status="untested", source_url="https://ic.unicamp.br/~stolfi/voynich/Notes/040/html/f1r.htm", confidence="low (secondhand via a search summary; Stolfi's page returned HTTP 403 to our fetch; not read directly)", our_test=None)
add(page="f1r", position="bottom margin", researcher="R. Zandbergen (voynich.nu)", year=2025, kind="later_writing",
    claim="'The bottom margin of f1r contains an ex libris: Jacobj a Tepenece, visible under UV light.' Voynich only recognised illegible characters here; Brumbaugh reports it should be the word 'Prag'. 'No 19' is said to be common to books Jacobus de Tepenec owned.",
    status="accepted", source_url=Q(1), confidence="high (existence), medium (details)", our_test=None)
add(page="f1r", position="bottom margin", researcher="Wikipedia (citing J. Hurych 2003)", year=2003, kind="later_writing",
    claim="The signature does not match the copy of Tepenec's signature in a document located by Jan Hurych in 2003; some suggest it was added later, possibly by Voynich himself.",
    status="disputed", source_url=WIKI, confidence="medium", our_test=None)
add(page="f1r", position="right margin", researcher="R. Zandbergen (voynich.nu)", year=2025, kind="later_writing",
    claim="'Additional writing in the stained right margin shows three columns of letters. The first column has a through z in a lower case italic hand. Next to these are a column of Voynich letters, of which only a few are visible. The third column seems to be 1 off from the first.' Tentatively ascribed to Johannes Marcus Marci.",
    status="accepted", source_url=Q(1), confidence="medium (attribution tentative)", our_test=None)
add(page="f1r", position="right margin", researcher="G. D'Imperio", year=1978, kind="later_writing",
    claim="'A sequence of Latin letters in the right margin parallel with characters from the unknown script.'",
    status="accepted", source_url=WIKI, confidence="medium (via Wikipedia's citation)", our_test=None)
add(page="f1r", researcher="J. Stolfi (via Wikipedia)", year=None, kind="retouching",
    claim="Darker ink written over a fainter, earlier script ('retouching'). Stolfi reports the same pattern on f3v, f26v, f57v, f67r2, f71r, f72v1, f73r. Multispectral imaging is compatible but did not test it (ledger).",
    status="untested", source_url=WIKI, confidence="medium", our_test=None)
add(page="f1r", researcher="Owner (project owner)", year=2026, date="2026-11-21", kind="owner_observation", author="owner",
    claim="[project hypothesis, see Research Questions in the ledger]",
    status="untested", source_url=None, confidence="verbatim", our_test="results26/f1r_red_marks.json (image search; see its summary)")

# ---------------- per-folio notes, voynich.nu quire pages ----------------
def vn(page, q, text, who="R. Zandbergen (voynich.nu)", kind="note", status="untested", conf="medium (page text read through a summarising fetch)", pos=None):
    add(page=page, position=pos, researcher=who, year=2025, claim=text, status=status, source_url=Q(q), kind=kind, confidence=conf)

vn("f9v", 2, "Latin letters in or near the flowers that appear like colour annotations: 'por' (tentative), 'p', a barely legible possible 'r', an unclear scribble, and a clear single 'g' near the top right flower.", kind="later_writing")
vn("f11v", 2, "A pair of 8-like characters in the left margin; uncertain whether from the original scribes or 'from a later owner'.", kind="later_writing", pos="left margin")
vn("f13r", 2, "Comparison of the plant to a banana plant is 'not generally accepted'.", kind="plant_id", status="disputed")
vn("f16v", 2, "Gathering mark (29) in the lower right corner.", kind="quire_mark", pos="lower right")
vn("f17r", 3, "Upper-margin writing 'largely illegible'; Brumbaugh's view that it referred to Mattioli is 'no longer believed by anyone'. Nick Pelling first noted under UV illumination that it also includes some Voynich writing.", kind="later_writing", pos="top margin", status="disputed")
vn("f20r", 3, "An 'r' (or possibly 'p') in the stem of the plants where all the branches start, resembling a colour annotation.", kind="later_writing")
vn("f24v", 3, "Gathering mark (39) in lower right corner.", kind="quire_mark", pos="lower right")
vn("f28v", 4, "'Some very small symbols in the middle of the white flower', not in the Voynich script and 'not understood'.", kind="later_writing")
vn("f29r", 4, "An 'r' at the top of the root system, compared with a colour annotation.", kind="later_writing")
vn("f32r", 4, "Two characters inside the bottom right flower, 'a p' and 'an r or a v', reminiscent of colour annotations.", kind="later_writing")
vn("f32v", 4, "Gathering mark (49) in the lower right corner.", kind="quire_mark", pos="lower right")
vn("f34r", 5, "Hole integrated in the drawing. Nick Pelling suggests the hole 'was created deliberately by the author/artist'.", kind="physical", who="N. Pelling (via voynich.nu)", status="disputed")
vn("f35r", 5, "Tiltman considered the drawing composite.", kind="note", who="J. Tiltman (via voynich.nu)")
vn("f37v", 5, "Root 'strongly suggests a mandrake plant' (page author).", kind="plant_id")
vn("f39v", 5, "Faint capital 'B' in white space of bottom-right leaf: 'It is not clear if this is writing or not.'", kind="later_writing")
vn("f40v", 5, "Gathering mark (5t9 with arabic-like 5) in lower right corner; folio number '(33)' upper right.", kind="quire_mark", pos="lower right")
vn("f41v", 6, "A 'single and separate word (label?)' just above the start of the text.", kind="note")
vn("f42r", 6, "Folio number (42) 'written over (or under) the largest leaf'.", kind="note")
vn("f43r", 6, "'Many thin scratches in all directions among the roots', in ink similar to the drawing outlines.", kind="note")
vn("f43v", 6, "Right-hand plant 'could perhaps be a lunaria' (site author, comparing to the Wellcome MS).", kind="plant_id")
vn("f46v", 6, "Last six text lines indented right, 'as if the text was written before the drawing'.", kind="note")
vn("f48r", 6, "Drawing 'looks unfinished', with only the leaves painted green.", kind="note")
vn("f48v", 6, "Gathering mark (6t9) in lower right corner.", kind="quire_mark", pos="lower right")
vn("f49v", 7, "Voynichese characters to the left of each line; numbers 1-5 'in a hand similar to the foliation of the MS'.", kind="later_writing", pos="left margin")
vn("f51r", 7, "Plant read as 'mandrake (Manley)' in the ThP list.", kind="plant_id", who="Manley (via voynich.nu)", status="disputed")
vn("f56v", 7, "Gathering mark '7m9 with arabic-like 7' in lower right corner.", kind="quire_mark", pos="lower right")
vn("f57v", 8, "Symbol in lower-right corner that 'does not look like a standard quire mark'; the page author suggests it 'might say 17th'.", kind="later_writing", pos="lower right")
vn("f58r", 8, "Three star drawings in the margin, with 6, 7 and 8 points.", kind="note")
vn("f66r", 8, "Marginal drawing of 'a dead or very sick person' lower-left; possible German writing. Salomon read 'der musdel'; the page author proposes 'der musmel'. The characters 'appear to be overwritten'.", kind="later_writing", who="R. Salomon; R. Zandbergen (voynich.nu)", status="disputed")
vn("f66v", 8, "'Unreadable signature, not more than some scribbles', lower-left, similar to f86v3.", kind="later_writing", pos="lower left")
vn("f67r1", 9, "Folio number near upper right beside an erased older number that 'could be either 62 or 67'. Gathering mark 9n9 lower right, unusual here; the bifolio 'has been bound incorrectly'.", kind="quire_mark")
vn("f67r2", 9, "Small 'b' upper right, 'almost certainly written with a pencil'; 'this does appear to be his hand' (Wilfrid Voynich). Red ink and ruling noted as unique to this page.", kind="later_writing", pos="upper right")
vn("f68r2", 9, "Text around the sun 'appears to have some non-Voynich characters, perhaps cleartext'.", kind="note")
vn("f69r", 10, "Ellie Velinska pointed out similarity of this illustration to wind diagrams in two English manuscripts.", kind="iconography", who="E. Velinska (via voynich.nu)")
vn("f69v", 10, "'An obvious possibility is that these 28 words represent the 28 mansions of the moon.'", kind="interpretation", who="R. Zandbergen (voynich.nu)")
vn("f70v2", 10, "'This page as a whole represents the zodiac sign of Pisces.' 'March' written in centre in a different hand, French version.", kind="later_writing")
vn("f70v1", 10, "Page represents Aries; 'April' written in centre in a different hand, French version; quire number (10m9) lower right.", kind="later_writing")
vn("f76r", 13, "'Key-like' sequence in left margin; ornate first character 'written as an outline drawing'; page may be first of a section (author's inference).", kind="note", pos="left margin")
vn("f77r", 13, "Page considered to represent the four elements; 'first noted by R. Santacoloma'.", kind="interpretation", who="R. Santacoloma (via voynich.nu)")
vn("f78v", 13, "A character in line 26 'intrudes between two words of line 25'; tubes continue on f81r.", kind="note")
vn("f79v", 13, "Woman/fish figure compared with a mermaid, Jonah and the whale, Melusine (no attribution); 'may well be completely coincidental'.", kind="iconography", status="disputed")
vn("f80v", 13, "Left animal compared with an armadillo (no attribution), 'incompatible with the age of the MS'; a ram from a German Hausbuch offered as comparison.", kind="iconography", status="disputed")
vn("f84v", 13, "Quire mark (13 9) in lower right corner.", kind="quire_mark", pos="lower right")
vn("f85r2", 14, "Four figures compared to the four ages of man ('does not match particularly well', unattributed); flask figure 'could very well be a doctor holding a urine flask'.", kind="iconography", status="disputed")
vn("f85v+86r", 14, "Many people independently suggest a map; Ghibelline crenellations on the castle (page author); lower-left circle as a clock, proposed by Brumbaugh, 'not followed by anyone'.", kind="interpretation", who="R. Brumbaugh; others (via voynich.nu)", status="disputed")
vn("f86v3", 14, "Quire number 14 with superscript nine in lower right; 'illegible scribbles' near the incomplete T-O map, similar to those on f66v.", kind="later_writing", pos="lower right")
vn("f89r1", 15, "Fragment 30: Th. Petersen suggests this could be a 'Distel'.", kind="plant_id", who="Th. Petersen (via voynich.nu)")
vn("f89v2", 15, "'the bottom word does not exist. It is a word on the recto side of the folio that is shining through' (identified May 2025).", kind="note")
vn("f93r", 17, "Plant read as 'sunflower (helianthus)' by O'Neill; Theo Petersen list: '(like coxcomb?)'. Wikipedia: 'botanical observations militate against this identification'.", kind="plant_id", who="H. O'Neill (via voynich.nu); Wikipedia", status="disputed")
vn("f96r", 17, "'dipsacus calendula' attributed to O'Neill.", kind="plant_id", who="H. O'Neill (via voynich.nu)", status="disputed")
vn("f103r", 20, "Gathering mark '20' in the lower left corner, described as unusual.", kind="quire_mark", pos="lower left")
vn("f107r", 20, "Three dots left of the 11th star, 'not clear whether this is original to the MS'.", kind="note")
vn("f115r", 20, "Clear change in ink colour after the fifth paragraph; LFD hand 2 for first 12 lines, then hand 3.", kind="hand", who="L. Fagin Davis (via voynich.nu)", status="accepted")
vn("f116v", 20, "Three small marginal drawings; three lines of German and pseudo-Latin text with the Voynich script used for one locus. First word 'widely considered to say poxleber'. Last line 'so nim geis mi(l)ch' proposed by Richard Salomon in the 1930s and supported by Erwin Panofsky. Gothic hand dated by Marco Ponzi and Koen Gheuens to the 'first half of the 15th century'; closest parallel Heidelberg Pal.Germ.647 (page author). Some argue the lines 'could just be pen trials'.", kind="later_writing", who="R. Salomon; E. Panofsky; M. Ponzi & K. Gheuens; R. Zandbergen (voynich.nu)", status="disputed")
add(page="f116v", researcher="Wikipedia", year=None, kind="later_writing", claim="Four lines in distorted Latin script ('Michitonese'): letters resemble late 14th/15th-century European alphabets but the words make no sense in any language.", status="disputed", source_url=WIKI, confidence="medium")
add(page="f66r", researcher="G. D'Imperio (via Wikipedia)", year=1978, kind="later_writing", claim="Words near a nude man read as a High German phrase meaning 'a widow's share': 'der Mussteil'.", status="disputed", source_url=WIKI, confidence="medium")
add(page="f17r", researcher="Wikipedia", year=None, kind="later_writing", claim="A line of Latin-script writing in the top margin.", status="accepted", source_url=WIKI, confidence="medium")
add(page="f42r", researcher="voynich.nu (titles list)", year=2025, kind="note", claim="Listed among the pages with 'Titles' (last line of a paragraph with right-justified words): f1r, f8r, f25r, f42r, f68r2.", status="untested", source_url=VN + "writing.html", confidence="medium")
add(page="f42r", researcher="voynich.nu", year=2025, kind="physical", claim="f42 and f47 are thicker than typical parchment.", status="accepted", source_url=WIKI, confidence="medium")
add(page="f2r", researcher="voynich.nu (text under paint)", year=2025, kind="later_writing", claim="Voynich-script writing under the green paint (original or early layer), not read.", status="untested", source_url=VN + "writing.html", confidence="medium")

# ---------------- plant identifications (voynich.nu ELV / ThP tables) ----------------
PL = {  # page: (quire, ELV, ThP)
 "f1v": (1, "atropa belladonna", "solanum, solatrium, belladonna"), "f2r": (1, "cyanus(?)", "cyanus silvestris (O'Neill), centauria (Holm)"),
 "f2v": (1, "colosia?, villarsia, limnanthemum", "coliocasia, Egyptian lotus; often compared to a water lily, Nymphoides peltata also suggested"),
 "f3r": (1, "dictamnus?", "crassulatea (Cretan dittany)"), "f4r": (1, "hypericum", "hypericum, centaurium erythaea (O'Neill)"),
 "f4v": (1, "ipomea?, scammonia?", "convulvula ipomea?"), "f5r": (1, "paris?", "paris, Indian cucumber?"), "f5v": (1, "geranium", "parietaria (O'Neill)"),
 "f6r": (1, "aristolochia?", "asclepiades"), "f6v": (1, "ricinus (castor oil plant)", "black gum tree?, arctium?, bidenus hypnis (O'Neill), castor oil, ricinus"),
 "f7r": (1, "paeonia", "nymphaea alba, nenufar"), "f7v": (1, "polygonum", "polygonum persicarum, bisangia?, potentilla selvaticus"),
 "f8r": (1, "atriplex (orache)", "praenanthes (O'Neill), atriplex hastata"), "f8v": (1, "oleander?, verbena?", "silene"),
 "f9r": (2, "delphinium?", "chalidonium magna"), "f9v": (2, "viola, pansy", "viola tricoloris, herba trinitatis (O'Neill)"),
 "f10r": (2, None, "scabiosa"), "f10v": (2, "helleborus?", "hellebora (?) orientalis"), "f11r": (2, None, "silene scambis"), "f11v": (2, None, "leonotus, leonarus"),
 "f13r": (2, "tussilago", "tussilago petronites"), "f13v": (2, None, "crossolatea fetthenne"), "f14r": (2, None, "pfeilkraut, sagittaria"), "f14v": (2, "botrychium", "osmodei"),
 "f15r": (2, None, "some thistle"), "f15v": (2, "lilium?", "harba paris"), "f16r": (2, "aconitum", "canabis (hemp)"), "f16v": (2, "eryngium", None),
 "f17v": (3, "tamus?", "smilax, tamus communis"), "f18r": (3, "aster? calendula", "Ringelblume (O'Neill), calendula officinaris"),
 "f20r": (3, "arctostaphylis, poterium?", "moss polytrichnum (O'Neill), cf. cranberry"), "f20v": (3, "tragopogon, salsifica", "fam. compositae (O'Neill), chicory? salsify?"),
 "f21r": (3, "herniaria?", "polygonum, eisenkraut, tymium"), "f21v": (3, "crassula? sedum?", "salvia? steinbrech"), "f22v": (3, "sedum?", None),
 "f23r": (3, "Veronica", "water veronica, helleborum, stinkende mierwurz"), "f24r": (3, "lychnis?", "Libnis alba behen"), "f24v": (3, "lychnis?", "origophyllus (???)"),
 "f25r": (4, "parietaria, urtica?", "menta hortensis, herzkraut (O'Neill), marrube, mercurialis, mentastrum (O'Neill), urtica, mentha piperatica"),
 "f25v": (4, "plantago", "leontopodium, edelweiss, platago"), "f26r": (4, None, "gnaphalium"), "f26v": (4, None, "verbena phoenica, creutzwurz"),
 "f27r": (4, "datura?", "asarium, haselwurz"), "f28r": (4, "rumex", "arum, anisarum"), "f28v": (4, "arnica?", None), "f29r": (4, "arctium? xanthium?", "lappa bur[...]"),
 "f30r": (4, "meryanthes", "schuppenwurz?, menanthes trifolia"), "f30v": (4, "lithospermum", "boragine"), "f31r": (4, "Hyoscyamus, henbane", "hyrciacum aratum, henbane"),
 "f31v": (4, None, "heracleum cervafolium"), "f32r": (4, "mentha, some kind of mint", "mentastrum (O'Neill), rosenmuntz, brunella vulgaris"), "f32v": (4, "malva?", "campanula, ranunculus, convulvulus orectus?"),
 "f33r": (5, "mandragora?", None), "f33v": (5, "knautia, scabiosa", "scabiosa"), "f34r": (5, "scabiosa", "scabiosa"), "f34v": (5, "eryngium?", "libanotis umbilifera"),
 "f35r": (5, None, "leonuris? orchid root?"), "f35v": (5, "uva quercina, the fabulous grapes of oak", "uva quercina, oak quercus gall apple? No! grapevine?"),
 "f36r": (5, "geranium", None), "f36v": (5, "cannabis, indian hemp", None), "f37r": (5, "sambucus?, dwarf elder", "baldrian, valerian"), "f38r": (5, None, "aster luzei, asarum?"),
 "f38v": (5, "cynarum", "(cichrium?), lactuca"), "f39r": (5, "colchicum (or crocus)", None), "f39v": (5, "primula?", None), "f40r": (5, "primula?", None),
 "f40v": (5, None, "thistle, jerusalem artichoke, helianthus tuberosus"),
 "f41r": (6, "curduas? (cnicus?)", "thistle"), "f41v": (6, "daucus", "fern, maidenham fern??? tansy?"), "f42r": (6, "renunculus?", "arum sagittarium"), "f42v": (6, "aquilegia?", "Ranuncularia"),
 "f43r": (6, "belledactrum", "antemum gnaphalium"), "f43v": (6, "polygonum", "polygonum? bistorta?"), "f44r": (6, "veratrum?", "veratrum"), "f45r": (6, "glycyrrhiza?", None),
 "f45v": (6, "teucrium?", "contellaria, veronica? camedris, ehrenpreis? beatrum"), "f46r": (6, "asclepias?", "asclepias roots"), "f46v": (6, None, "boragine, anchusa"),
 "f47r": (6, None, "indian cucumber?"), "f47v": (6, "anchusa?", "doronicum? pardalianchus (Holm), Gemswurz"), "f48r": (6, "Hyosciamus", "(cyanus?) no!"), "f48v": (6, "Geum?", None),
 "f49r": (7, "convolvulus?", "tamus communis (Holm), Scammonia"), "f49v": (7, "Lunaria", "lunaria, cyclamen (Holm), alpenveilchen"), "f50r": (7, None, "artichoke, species of sunflower?"),
 "f50v": (7, None, "umbellifera? (O'Neill), (coxcomb?)"), "f51r": (7, None, "mandrake (Manley)"), "f51v": (7, "lycopsis or a nearly allied boraginace plant, symphytum", "cow's tongue, licopsis, ... verbascum thapsiforme, mullein"),
 "f52r": (7, "aristolochia?", None), "f52v": (7, "acanthus?", None), "f53r": (7, "inula", "elecampane"), "f53v": (7, None, "hieracium (hawk weed)"), "f54r": (7, "carduas?", "thistle, leaves of boneset"),
 "f55v": (7, None, "elephants ear?"), "f56r": (7, "Borago or a near relative", "boragine, echium, dianthus flower (convulculus?)"), "f56v": (7, "aristolochia?", None),
 "f57r": (8, "geranium", None), "f65r": (8, "geranium", "rue, dropwort, spiraea filipendula"), "f65v": (8, "anthemis, some kind of chamomila", "chamomile. st.jacobskraut"), "f66v": (8, "aristolochia?", "primula?"),
 "f87v": (15, None, "left: primula (dianthus); right: tansy, wegrain (tanacetum fulgare), schafgarbe (achilleia millefolium)"), "f90r1": (15, "papaver", "poppy (Holm), papaver somniferum"),
 "f90r2": (15, None, "wermuth, absinthium, artemisium"), "f90v2": (15, None, "Xeranthium? leaves of osmunda regalis"), "f90v1": (15, None, "not lowenklau? spondylium?"),
 "f93r": (17, "O'Neill: sunflower (helianthus)", "(like coxcomb?)"), "f94r": (17, None, "botriculum, (lunaria? mondfarn?)"), "f95v2": (17, "actaea?", "baneberry?, actaea waxberry"),
 "f95v1": (17, None, "wermut, artemisium, absinthium"), "f96r": (17, None, "dipsacus calendula (O'Neill)"), "f96v": (17, None, "smilas tracheia or chenopodium (bonus atruplex), good king henry, atruplex or hastata"),
}
for page, (q, elv, thp) in sorted(PL.items()):
    parts = []
    if elv: parts.append(f"'ELV' column: {elv}")
    if thp: parts.append(f"'ThP' column: {thp}")
    add(page=page, researcher="voynich.nu plant tables ('ELV' and 'ThP' compilations; named proposers O'Neill / Holm / Manley where shown)", year=2025,
        claim="; ".join(parts), status="disputed", source_url=Q(q), kind="plant_id", confidence="medium for what voynich.nu lists; low that any identification is correct (no consensus). Abbreviations ELV/ThP are not expanded in the text read; probably E. Velinska and Th. Petersen, unverified.",
        notes="Plant identifications are proposals, not established readings.")

add(page=None, researcher="A. Tucker & R. Talbert", year=2014, kind="plant_id", claim="Claimed positive identification of 37 plants, 6 animals and one mineral by comparison with the Badianus manuscript (1552); date 1521-c.1576, Nahuatl language argued. Critics argued a skilled forger could have done it.", status="disputed", source_url=WIKI, confidence="medium (via Wikipedia)", our_test=None, notes="Claimed decipherment-adjacent identification, not accepted; per-folio assignments not collected here.")
add(page=None, researcher="Janick & Tucker (via Wikipedia)", year=None, kind="plant_id", claim="Argued from plant and animal identifications and the f86v 'kabbalah map' that the manuscript was composed in Mexico, 1562-1572.", status="disputed", source_url=WIKI, confidence="medium (via Wikipedia)", our_test=None)
add(page=None, researcher="Kennedy & Churchill (2011, via Wikipedia)", year=2011, kind="plant_id", claim="A wild pansy and a maidenhair fern can be identified 'with reasonable certainty'.", status="disputed", source_url=WIKI, confidence="low (via Wikipedia; folios not stated)", our_test=None)
# ---------------- Bax (ledger) per page ----------------
bx = "ledger/sources/bax_2014/paper.pdf (62 pp, archived); original stephenbax.net"
for pg, txt in (("f2r", "read as 'kntairon', centaury (centaurea)"), ("f3v", "read as 'kaur', hellebore"), ("f15v", "read as 'oror' (juniper)"), ("f16r", "read as 'arar' (juniper)"), ("f31r", "read as cotton")):
    add(page=pg, researcher="S. Bax", year=2014, kind="claimed_decipherment", claim=f"First word / label {txt} (ledger summary of Bax's partial decoding).", status="disputed", source_url="http://stephenbax.net/", source_local="ledger/claims/bax-plant-names.md", confidence="medium (from our ledger's summary; page assignments as listed there)", our_test="ledger/claims/bax-plant-names.md: audit only, 'untestable as published'", notes="Claimed partial decipherment, not accepted.")

# ---------------- later writings (data24) ----------------
lw = json.load(open(BASE / "data24/later_writings.json"))
seen = {(e["page"], e["claim"][:40]) for e in ENTRIES if e.get("page")}
for e in lw["entries"]:
    rd = "; ".join(r["reading"] for r in e.get("published_readings", [])) or "no reading published"
    pg = e["page"] if re.fullmatch(r"f\d+[rv]\d?", e["page"] or "") else None
    add(page=pg, position=e["position"], researcher="R. Zandbergen (voynich.nu 'Writing in the MS'), per data24/later_writings.json", year=2025, kind=e["type"],
        claim=f"{e['type'].replace('_',' ')}: {rd}. Dating/hand: {e['suggested_date_or_hand']}", status="accepted" if e["confidence"].startswith("high") else "untested",
        source_url=e["sources"][0] if e["sources"] else None, source_local=f"data24/later_writings.json#{e['id']}", confidence=e["confidence"],
        notes=(e["notes"] or "")[:300] if e.get("notes") else None, scope=("global" if pg is None else "page"), data24_id=e["id"])

# ---------------- Currier language + Davis hand per folio (dataset metadata) ----------------
pg = collections.OrderedDict()
for l in open(BASE / "data/eva_words.jsonl"):
    r = json.loads(l); pg.setdefault(r["page_id"], collections.Counter())[(r["currier_language"], r["hand"])] += 1
for p, c in pg.items():
    (lang, hand), n = c.most_common(1)[0]
    multi = len(c) > 1
    add(page=p, researcher="Currier (1976) language label; hand numbering per Currier/Davis as carried in the EVA metadata", year=None, kind="hand_language",
        claim=f"Currier language {lang or 'unassigned'}; hand {hand or 'unassigned'}" + (f" (page has mixed labels: {dict((f'{a}/{b}', v) for (a,b), v in c.items())})" if multi else ""),
        status="accepted", source_url="https://huggingface.co/datasets/Ched-ai/voynich-eva", source_local="data/eva_words.jsonl (fields currier_language, hand)",
        confidence="medium (dataset labels; hands 1-2 = Currier's, 1-5 = Davis 2020 per ledger/claims/davis-five-scribes.md; 'Currier A/B' contested as 'languages')",
        our_test="rounds 10-24 use these labels as covariates; see ledger/claims/currier-languages-hands.md", currier_language=lang, hand=hand)

# ---------------- finalise ----------------
for i, e in enumerate(ENTRIES, 1):
    e["id"] = f"pr{i:04d}"
    e.setdefault("scope", "global" if e["page"] is None else "page")
    wp, how = workshop_page(e["page"]) if e["page"] else (None, None)
    if e["page"] in ("f85v+86r", "fRos"): wp, how = "85v-and-86r-foldout", "exact"
    e["workshop_page"], e["workshop_page_match"] = wp, how
    e["date"] = e.get("date")
    e["author"] = e.get("author", "prior research")
order = ["id","scope","page","workshop_page","workshop_page_match","position","kind","researcher","author","year","date","claim","status","status_text","confidence","source_url","source_local","our_test","notes"]
out = [{**{k: e.get(k) for k in order}, **{k: v for k, v in e.items() if k not in order}} for e in ENTRIES]
doc = dict(built_by="scripts26/260_prior_research.py", built="2026-11-21",
           note="Prior-research notes per page. page = EVA-style folio id (f1r, f67r2); workshop_page = id in var/workshop.db pages (composite plates map approximately). page=null: whole-book claim. status in {accepted, disputed, refuted, untested}. Nothing here is a finding of this project except entries with author 'owner' (owner observation).",
           status_vocab=["accepted", "disputed", "refuted", "untested"], entries=out)
(BASE / "data26").mkdir(exist_ok=True)
json.dump(doc, open(BASE / "data26/prior_research_by_page.json", "w"), indent=1, ensure_ascii=False)
c = collections.Counter((e["scope"], e["kind"]) for e in out); print(len(out), dict(collections.Counter(e["scope"] for e in out)))
for k, v in sorted(c.items()): print(k, v)
