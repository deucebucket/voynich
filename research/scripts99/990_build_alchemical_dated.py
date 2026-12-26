#!/usr/bin/env python3
"""Round 99, step 990: dated alchemical sign reference set (shapes only, no Voynich comparison).

Source: Marcellin Berthelot, Collection des anciens alchimistes grecs, Introduction (Paris, Steinheil, 1887), Internet Archive
`collectiondesanc01bert`. The Introduction reproduces, as photoengravings (retraced facsimiles, see README), the sign lists of
  Venice, Marc. gr. 299 (end 10th / start 11th c.)  -> Planches I-III (figs 3-5), printed pp. 104, 108, 110   [pre1450 yes]
  Paris, BnF gr. 2327 (written 1478)                -> Planche V (fig 7), printed p. 114                      [pre1450 no]
Berthelot's French translation of every label is on the facing pages (pp. 105-106, 109, 111, 115).
Raw page images are cached once in data99/alchemical_dated/_raw (untrusted data; network only when a file is missing).
Boxes below are in the 1624-px-wide viewing scale of the page image (DS = native/1624 converts to native pixels); the
index stores native pixel boxes.  Run with --debug to write box overlays to _raw/dbg_*.jpg.
"""
import json, sys, time, urllib.request
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45"))
from lib45 import mask_to_path, svg_wrap
D = BASE / "data99" / "alchemical_dated"; RAW = D / "_raw"
for s in ("png", "svg"): (D / s).mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)
UA = "research-symbol-library/1.0 (low volume)"

def fetch(url, dest):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0: return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r: dest.write_bytes(r.read())
    time.sleep(1.0); return dest

IA = "https://archive.org/download/collectiondesanc01bert/page/n%d_w1600.jpg"
PAGEURL = "https://archive.org/details/collectiondesanc01bert/page/n%d"
PAGES = {  # key -> (leaf n, printed page, plate)
 "P1": (137, "104", "Planche I (fig. 3)"), "P2": (141, "108", "Planche II (fig. 4)"),
 "P3": (143, "110", "Planche III (fig. 5)"), "P5": (147, "114", "Planche V (fig. 7)"), "P6": (149, "116", "Planche VI (fig. 8)"),
 "A15": (172, "139", "figure 15 (apparatus drawing)"), "A16": (173, "140", "figure 16 (apparatus drawing)"),
 "A17": (174, "141", "figures 17-18 (apparatus drawings)"), "A19": (175, "142", "figure 19 (apparatus drawing)"), "A37": (194, "161", "figure 37 (apparatus drawing)")}
MARC = dict(manuscript="Venice, Biblioteca Marciana, Marc. gr. 299 (Greek alchemical corpus), as reproduced in Berthelot 1887",
            date_text="end of 10th / start of 11th century (Berthelot, Introduction; some signs in the plates were added later, 13th-15th c., he says)",
            date_start=950, date_end=1100, pre1450="yes")
P2327 = dict(manuscript="Paris, BnF gr. 2327 (Greek alchemical corpus, copied 1478), as reproduced in Berthelot 1887",
             date_text="1478 (copy date given by Berthelot)", date_start=1478, date_end=1478, pre1450="no")
DS = 2166 / 1624.0
FIG = {"A15": "Marc. gr. 299 fol. 194 verso", "A16": "Marc. gr. 299 fol. 194 verso", "A17": "BnF gr. 2325 fol. 84 (tribikos); Marc. gr. 299 fol. 10 (fig. 18)",
       "A19": "Marc. gr. 299 fol. 106 verso", "A37": "BnF gr. 2327", "P6": "f. 17 verso", "P1": "f. 6 recto/verso", "P2": "ff. 7 recto and 6 verso", "P3": "f. 7 verso", "P5": "f. 17 recto"}
SRCT = "Collection des anciens alchimistes grecs, Introduction, ch. IV 'Signes et notations alchimiques' (Paris 1887)"

# (id, sign, category, label written (translit), translation (Berthelot), page key, manuscript meta, box in 1624-scale, note)
def mk(pk, meta, rows):
    return [(pk, meta) + r for r in rows]
L1 = (410, 487); R1 = (878, 944)
def lb(y, h=26, x=L1): return (x[0], y - h, x[1], y + h)
ITEMS = []
def add(pk, meta, iid, sign, cat, lab, tr, box, note=""): ITEMS.append((iid, sign, cat, lab, tr, pk, meta, box, note))

# ---------- Marc. gr. 299, Planche I (pl. line numbers per Berthelot) ----------
for iid, sign, cat, lab, tr, y, col, note in [
 ("m1_gold", "gold", "metal_planet", "chrysos", "or (gold)", 548, "L", "left col. l. 1"),
 ("m1_gold_filings", "gold_filings", "process", "chrysou rinema", "limaille d'or (gold filings)", 597, "L", "left col. l. 2"),
 ("m1_electrum", "electrum", "metal_planet", "chryse elektron", "electrum (with a second, more recent sign)", 752, "L", "left col. l. 5"),
 ("m1_silver", "silver", "metal_planet", "argyros", "argent (silver)", 910, "L", "left col. l. 8"),
 ("m1_silver_ore", "silver_ore", "ore", "argyrou ge", "terre d'argent (silver ore/earth)", 965, "L", "left col. l. 9"),
 ("m1_silver_filings", "silver_filings", "process", "argyrou rinema", "limaille d'argent (silver filings)", 1030, "L", "left col. l. 10"),
 ("m1_copper_cyprus", "copper", "metal_planet", "chalkos kyprios", "cuivre de Chypre (Cyprus copper; second sign of an older hand)", 1245, "L", "left col. l. 14"),
 ("m1_copper_ore", "copper_ore", "ore", "chalkou ge", "terre de cuivre (copper ore/earth)", 1295, "L", "left col. l. 15"),
 ("m1_copper_filings", "copper_filings", "process", "chalkou rinema", "limaille de cuivre (copper filings)", 1340, "L", "left col. l. 16"),
 ("m1_copper_rust", "verdigris", "salt_mineral", "ios chalkou", "rouille de cuivre (copper rust, verdigris)", 1490, "L", "left col. l. 19"),
 ("m1_orichalcum", "orichalcum", "metal_planet", "oreichalkos", "orichalque (orichalcum)", 1530, "L", "left col. l. 20"),
 ("m1_iron", "iron", "metal_planet", "sideros", "fer (iron)", 1580, "L", "left col. l. 21 (a second sign beside it)"),
 ("m1_iron_ore", "iron_ore", "ore", "sideirou ge", "terre de fer (iron ore/earth)", 1630, "L", "left col. l. 22"),
 ("m1_iron_rust", "iron_rust", "salt_mineral", "sideirou ios", "rouille de fer (iron rust)", 1775, "L", "left col. l. 25"),
 ("m1_lead_L", "lead", "metal_planet", "molibos (sic)", "plomb (lead)", 1855, "L", "left col. l. 26 (last row)"),
 ("m1_sun", "gold", "metal_planet", "Helios chrysos", "Soleil, or (Sun, gold)", 548, "R", "right col. l. 1"),
 ("m1_moon", "silver", "metal_planet", "Selene argyros", "Lune, argent (Moon, silver)", 598, "R", "right col. l. 2"),
 ("m1_saturn", "lead", "metal_planet", "Kronos phainon molibos", "Saturne brillant, plomb (Saturn, lead)", 653, "R", "right col. l. 3"),
 ("m1_jupiter", "electrum", "metal_planet", "Zeus phaethon elektros", "Jupiter resplendissant, electrum (Jupiter = electrum here, NOT tin)", 706, "R", "right col. l. 4"),
 ("m1_mars", "iron", "metal_planet", "Ares pyroeis sideros", "Mars enflamme, fer (Mars, iron)", 758, "R", "right col. l. 5"),
 ("m1_venus", "copper", "metal_planet", "Aphrodite phosphoros chalkos", "Venus lumineuse, cuivre (Venus, copper)", 812, "R", "right col. l. 6"),
 ("m1_hermes_tin", "tin", "metal_planet", "Hermes stilbon kassiteros", "Mercure brillant, etain (Hermes/Mercury glossed as TIN in this list)", 862, "R", "right col. l. 7"),
 ("m1_lead_ore", "lead_ore", "ore", "molibdou ge", "terre de plomb (lead ore/earth)", 995, "R", "right col. l. 10"),
 ("m1_molybdochalkos", "molybdochalkos", "other", "molibdochalkos", "molibdochalque (copper-lead alloy)", 1045, "R", "right col. l. 11"),
 ("m1_lead_filings", "lead_filings", "process", "molibdou rinema", "limaille de plomb (lead filings)", 1093, "R", "right col. l. 12"),
 ("m1_lead_calcined", "lead_calcined", "process", "molibdos kekaumenos", "plomb calcine (calcined lead)", 1142, "R", "right col. l. 13"),
 ("m1_tin", "tin", "metal_planet", "kassiteros (sic)", "etain (tin); 'autre signe' beside it", 1192, "R", "right col. l. 14"),
 ("m1_tin_ore", "tin_ore", "ore", "kassiterou ge", "terre d'etain (tin ore/earth)", 1240, "R", "right col. l. 15"),
 ("m1_tin_filings", "tin_filings", "process", "kassiterou rinema", "limaille d'etain (tin filings)", 1290, "R", "right col. l. 16"),
 ("m1_tin_leaves", "tin_leaves", "process", "kassiterou petala", "feuilles d'etain (tin leaves)", 1340, "R", "right col. l. 17"),
 ("m1_tin_calcined", "tin_calcined", "process", "kassiteros kekaumenos", "etain calcine (calcined tin)", 1390, "R", "right col. l. 18"),
 ("m1_mercury", "mercury", "metal_planet", "hydrargyros", "mercure (mercury)", 1445, "R", "right col. l. 19"),
 ("m1_mist", "condensed_vapour", "process", "nephele", "brouillard (vapeur condensee) (mist, condensed vapour)", 1495, "R", "right col. l. 20"),
 ("m1_white_coagulum", "coagulate", "process", "leuken pageisan", "concretion (coagulum) blanche (white concretion)", 1550, "R", "right col. l. 21"),
 ("m1_yellow_coagulum", "coagulate", "process", "xanthen pageisan", "concretion jaune (yellow concretion)", 1600, "R", "right col. l. 22"),
 ("m1_litharge", "litharge", "salt_mineral", "litharguros", "litharge", 1652, "R", "right col. l. 23"),
 ("m1_sulphur_apyre", "sulphur", "salt_mineral", "theion apuron", "soufre apyre (sulphur not exposed to fire)", 1705, "R", "right col. l. 24"),
 ("m1_sulphur", "sulphur", "salt_mineral", "theion, theia", "soufre, matieres sulfureuses (sulphur)", 1757, "R", "right col. l. 25"),
 ("m1_sulphur_native", "sulphur", "salt_mineral", "theion athikton", "soufre natif (native sulphur)", 1808, "R", "right col. l. 26"),
 ("m1_selenite", "selenite", "salt_mineral", "aphroselenon", "selenite", 1860, "R", "right col. l. 27"),
]:
    box = lb(y, 26, (L1[0], 478) if iid == "m1_gold_filings" else L1 if col == "L" else R1)
    add("P1", MARC, iid, sign, cat, lab, tr, box, note)

# ---------- Marc. gr. 299, Planche II ----------
LL = (388, 462); RR = (812, 884)
for iid, sign, cat, lab, tr, y, col, note in [
 ("m2_vitriol", "vitriol", "salt_mineral", "chalkanthos", "couperose (vitriol)", 348, "L", "left col. l. 1"),
 ("m2_chalkitis", "chalkitis", "ore", "chalkitis", "minerai pyriteux de cuivre (copper pyrites)", 397, "L", "left col. l. 2"),
 ("m2_sea_water", "water", "element", "thalassia hydata", "eaux marines (sea waters)", 497, "L", "left col. l. 5"),
 ("m2_rain_water", "water", "element", "ombria", "eaux pluviales (rain waters)", 547, "L", "left col. l. 6"),
 ("m2_water", "water", "element", "hydor", "eau (water)", 600, "L", "left col. l. 7"),
 ("m2_days", "day", "other", "hemerai", "jours (days)", 655, "L", "left col. l. 8"),
 ("m2_nights", "night", "other", "nyktes", "nuits (nights)", 703, "L", "left col. l. 9"),
 ("m2_day_night", "day_night", "other", "hemera kai nyx", "1 jour et 1 nuit (a day and a night)", 750, "L", "left col. l. 10"),
 ("m2_leaves", "leaves", "other", "petala", "feuilles (leaves)", 800, "L", "left col. l. 11"),
 ("m2_cinnabar", "cinnabar", "ore", "kinnabaris", "cinabre (cinnabar)", 873, "L", "left col. l. 13"),
 ("m2_saffron", "saffron", "other", "krokos", "safran (saffron)", 910, "L", "left col. l. 14"),
 ("m2_ochre", "ochre", "salt_mineral", "ochra", "ochre", 965, "L", "left col. l. 15"),
 ("m2_arsenic", "arsenic", "salt_mineral", "arsenikon", "arsenic (older sign)", 1005, "L", "left col. l. 16"),
 ("m2_sandarach", "sandarach", "salt_mineral", "sandarache", "sandaraque (realgar)", 1157, "L", "left col. l. 19"),
 ("m2_misy", "misy", "salt_mineral", "misy", "misy (yellow vitriol)", 1210, "L", "left col. l. 20"),
 ("m2_lacca", "lacca", "other", "lakkha", "laccha, sorte d'orcanette (lac dye)", 1305, "L", "left col. l. 22"),
 ("m2_psimythion", "white_lead", "salt_mineral", "psimythion", "ceruse (white lead)", 1357, "L", "left col. l. 23"),
 ("m2_eye", "eye", "other", "ophthalmos", "oeil (eye)", 1462, "L", "left col. l. 25"),
 ("m2_eggs", "egg", "other", "oa", "les oeufs (eggs)", 1510, "L", "left col. l. 26"),
 ("m2_blue", "blue", "other", "kyanon", "bleu (blue)", 1615, "L", "left col. l. 28"),
 ("m2_glass", "glass", "other", "hyalos", "verre (glass)", 1670, "L", "left col. l. 29"),
 ("m2_assay", "cupellation", "process", "orysosis (sic)", "epreuve des metaux (cupellation, assay)", 1725, "L", "left col. l. 30"),
 ("m2_antimony", "antimony", "salt_mineral", "stigme (sic)", "antimoine (antimony; Berthelot's rendering of the label)", 1830, "L", "left col. l. 32"),
 ("m2_nitre", "nitre", "salt_mineral", "nitron", "natron (nitre, natron)", 492, "R", "right col. l. 4 of second list"),
 ("m2_alum_lamellar", "alum", "salt_mineral", "stypteria schiste", "alun en lamelles (lamellar alum)", 545, "R", "right col. l. 5"),
 ("m2_alum_round", "alum", "salt_mineral", "stypteria strongyle", "alun arrondi (round alum)", 595, "R", "right col. l. 6"),
 ("m2_pyrite", "pyrite", "ore", "pyrites", "pyrite", 750, "R", "right col. l. 10"),
 ("m2_cadmia", "cadmia", "salt_mineral", "kadmia", "cadmie (cadmia)", 810, "X", "right col. l. 11"),
 ("m2_magnesia", "magnesia", "salt_mineral", "magnesia", "magnesie (magnesia)", 855, "R", "right col. l. 12"),
]:
    box = lb(y, 26, LL if col == "L" else (738, 785) if col == "X" else RR)
    add("P2", MARC, iid, sign, cat, lab, tr, box, note)

# ---------- Marc. gr. 299, Planche III ----------
L3 = (338, 405)
for iid, sign, cat, lab, tr, y, note in [
 ("m3_river", "river", "element", "potamos", "fleuve (river)", 350, "l. 1"),
 ("m3_vinegar", "vinegar", "other", "oxos", "vinaigre (vinegar)", 398, "l. 2"),
 ("m3_ferment", "putrefy", "process", "sepson", "faites fermenter (ferment, putrefy)", 450, "l. 3 (verb in the imperative)"),
 ("m3_botarion", "digestion_vessel", "apparatus", "botarion", "botarion (vase de digestion?)", 497, "l. 4"),
 ("m3_dung", "dung", "other", "bolbita", "fumier, fiente (dung; horse-dung bath)", 545, "l. 5"),
 ("m3_plant", "plant", "other", "botane", "plante (plant)", 597, "l. 6"),
 ("m3_heavenly_vapour", "vapour", "process", "aithale ouranou", "vapeur celeste (heavenly vapour)", 650, "l. 7"),
 ("m3_crucible", "crucible", "apparatus", "chone", "creuset (crucible)", 705, "l. 8"),
 ("m3_matras", "matras", "apparatus", "lopas kuthra", "matras de terre cuite (earthenware flask)", 755, "l. 9"),
 ("m3_safflower", "safflower", "other", "knikanthon (sic)", "fleur de cnecos ou carthame (safflower)", 800, "l. 10"),
 ("m3_selenite", "selenite", "salt_mineral", "komaris", "selenite ou talc (selenite or talc)", 853, "l. 11"),
 ("m3_earth", "earth", "element", "ge", "terre (earth)", 900, "l. 12"),
 ("m3_sublimed_vapours", "sublimate", "process", "aithalai", "vapeurs sublimees, fumees (sublimed vapours, fumes)", 950, "l. 13"),
 ("m3_number", "number", "other", "arithmos", "nombre (number), repeated with a more modern sign", 1006, "l. 14"),
 ("m3_bile", "bile", "other", "chole", "bile", 1057, "l. 15"),
 ("m3_juice", "juice", "other", "chylos", "suc (juice)", 1102, "l. 16"),
]:
    add("P3", MARC, iid, sign, cat, lab, tr, (L3[0], y - 32, L3[1], y + 32) if iid == "m3_number" else (L3[0], y - 16, L3[1], y + 17) if iid in ("m3_bile", "m3_juice") else (L3[0], y - 28, L3[1], y + 28), note)

# ---------- Paris gr. 2327 (1478), Planche V: signs inline in running lines, taken next to their Greek word ----------
for iid, sign, cat, lab, tr, box, note in [
 ("p5_iron", "iron", "metal_planet", "sideros", "fer (iron), l. 1", (668, 383, 722, 424), "l. 1, sign right after 'sideros'"),
 ("p5_sea", "sea", "element", "thalassa", "mer (sea), l. 3", (850, 492, 922, 532), "l. 3"),
 ("p5_mercury", "mercury", "metal_planet", "hydrargyros", "mercure (mercury), l. 5 (two signs precede the word)", (795, 590, 875, 640), "l. 5, the two signs before 'hydrargyros'"),
 ("p5_saffron", "saffron", "other", "krokos", "safran (saffron), l. 8", (752, 728, 800, 778), "l. 8"),
 ("p5_egg", "egg", "other", "oon", "oeuf (egg), l. 8", (915, 755, 965, 800), "l. 8"),
 ("p5_jupiter_electrum", "electrum", "metal_planet", "Zeus phaethon elektros", "Jupiter resplendissant, electrum, l. 16 (Jupiter = electrum in this list too)", (1058, 1212, 1122, 1252), "l. 16, sign after 'elektros'"),
 ("p5_venus", "copper", "metal_planet", "Aphrodite phosphoros", "Venus lumineuse (cuivre), l. 17", (1095, 1235, 1145, 1290), "l. 17"),
 ("p5_cinnabar", "cinnabar", "ore", "kinnabari", "cinabre (cinnabar), l. 18", (1228, 1317, 1270, 1357), "l. 18"),
 ("p5_saffron_b", "saffron", "other", "krokos", "safran (saffron), l. 19", (588, 1383, 642, 1422), "l. 19 (double sign)"),
 ("p5_eggs", "egg", "other", "oa", "les oeufs (eggs), l. 24", (915, 1578, 1025, 1628), "l. 24 (two signs)"),
 ("p5_glass", "glass", "other", "hyalos", "verre (glass), l. 25", (770, 1640, 812, 1682), "l. 25"),
 ("p5_vinegar", "vinegar", "other", "oxos", "vinaigre (vinegar), l. 26", (935, 1688, 982, 1732), "l. 26"),
 ("p5_ferment", "putrefy", "process", "sepson", "ferment ou septique (?), l. 26", (1115, 1693, 1165, 1740), "l. 26"),
 ("p5_botarion", "digestion_vessel", "apparatus", "botarion", "botarion (vase a digestion), l. 27", (572, 1722, 632, 1782), "l. 27"),
 ("p5_dung", "dung", "other", "bolbita", "fumier (dung), l. 27", (825, 1735, 895, 1770), "l. 27"),
 ("p5_plant", "plant", "other", "botane", "plante (plant), l. 27", (1035, 1735, 1090, 1785), "l. 27"),
]:
    add("P5", P2327, iid, sign, cat, lab, tr, box, note)

M2325 = dict(manuscript="Paris, BnF gr. 2325 (Greek alchemical corpus), as redrawn by Berthelot 1887 (decalque)", date_text="13th century (Berthelot)",
             date_start=1200, date_end=1299, pre1450="yes")
APP = "Berthelot's own redrawing/tracing (decalque, some reduced to 2/3), i.e. a modern line copy of the apparatus drawing, not a photograph"
for iid, sign, cat, lab, tr, pk, meta, box, note in [
 ("a15_tribikos_marc", "alembic", "apparatus", "tribikos (alambic a trois recipients)", "alambic a trois recipients, 'tribicos' (three-receiver alembic with matras on furnace)", "A15", MARC, (479, 1021, 1071, 1752), "fig. 15; " + APP),
 ("a16_distill_marc", "distill", "apparatus", "chalkion / solen", "appareil distillatoire: alambic a col de cuivre avec un seul tube (distillation apparatus)", "A16", MARC, (544, 740, 1225, 1562), "fig. 16; " + APP),
 ("a17_tribikos_2325", "alembic", "apparatus", "tribikos (ms 2325)", "tribicos du ms 2325 (three-receiver alembic, 13th c.)", "A17", M2325, (622, 340, 925, 781), "fig. 17; " + APP),
 ("a19_alembic_head_marc", "alembic", "apparatus", "ebauche d'alambic", "ebauche d'alambic (sketch of an alembic head, later red-ink addition per Berthelot)", "A19", MARC, (763, 794, 940, 932), "fig. 19; sketch added in a more modern hand, so the date is the ms date at most; " + APP),
 ("a37_alembic_2327", "alembic", "apparatus", "chalkion / lopas", "alambic et recipient (alembic with receiver) from ms 2327", "A37", P2327, (480, 640, 1262, 1252), "fig. 37; " + APP),
 ("a37_tribikos_2327", "alembic", "apparatus", "lopas ... phota", "alambic a deux tubes sur fourneau (alembic on furnace) from ms 2327", "A37", P2327, (252, 560, 640, 1070), "fig. 37 left; may include fragments of the neighbouring drawing; " + APP),
]: add(pk, meta, iid, sign, cat, lab, tr, box, note)
for iid, sign, cat, lab, tr, box, note in [
 ("p6_sky", "sky", "element", "ouranos", "ciel (heaven), l. 1", (565, 383, 630, 418), "l. 1"),
 ("p6_selenite", "selenite", "salt_mineral", "komaris", "selenite ou talc, l. 2", (712, 430, 778, 472), "l. 2"),
 ("p6_earth", "earth", "element", "ge", "terre (earth), l. 2", (804, 436, 848, 472), "l. 2"),
 ("p6_sublimed", "sublimate", "process", "aithalai", "vapeurs sublimees (sublimed vapours), l. 2", (1128, 436, 1232, 474), "l. 2, sign after 'aithalai'"),
 ("p6_mercury_arsenic", "mercury_arsenic", "other", "(arsenikou)", "mercure d'arsenic, l. 4", (1128, 520, 1212, 568), "l. 4"),
 ("p6_gold_rust", "gold_rust", "other", "chrisos ios", "rouille de l'or (rust of gold), l. 11", (535, 925, 608, 960), "l. 11"),
 ("p6_shell", "eggshell", "other", "ostrakon", "coquille (shell), l. 15", (878, 1130, 930, 1168), "l. 15"),
]: add("P6", P2327, iid, sign, cat, lab, tr, box, note)

def binarise(g, x0, y0, x1, y1, rel=0.25):
    mg = 30
    X0, Y0 = max(0, x0 - mg), max(0, y0 - mg); X1, Y1 = min(g.shape[1], x1 + mg), min(g.shape[0], y1 + mg)
    reg = g[Y0:Y1, X0:X1].astype(np.float32)
    bg = cv2.GaussianBlur(reg, (0, 0), 20)
    reg = np.clip(reg / np.maximum(bg, 1) * 200, 0, 255)
    reg = cv2.GaussianBlur(reg, (0, 0), 0.8).astype(np.uint8)
    t, _ = cv2.threshold(reg, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    _, b = cv2.threshold(reg, t, 255, cv2.THRESH_BINARY_INV)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
    ins = [i for i in range(1, n) if x0 - X0 <= cen[i][0] <= x1 - X0 and y0 - Y0 <= cen[i][1] <= y1 - Y0]
    keep = np.zeros_like(b)
    if not ins: return keep
    big = max(st[i, 4] for i in ins)
    for i in ins:
        if st[i, 4] >= rel * big: keep[lab == i] = 255
    return keep

def main():
    debug = "--debug" in sys.argv
    imgs = {}
    for pk, (n, pp, pl) in PAGES.items():
        f = fetch(IA % n, RAW / ("c1_n%d.jpg" % n)); imgs[pk] = cv2.imread(str(f), 0)
    if debug:
        for pk in PAGES:
            im = cv2.cvtColor(imgs[pk], cv2.COLOR_GRAY2BGR)
            for it in ITEMS:
                if it[5] != pk: continue
                x0, y0, x1, y1 = [int(round(v * DS)) for v in it[7]]
                cv2.rectangle(im, (x0, y0), (x1, y1), (0, 0, 255), 2)
                cv2.putText(im, it[0][:12], (x1 + 4, y0 + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
            cv2.imwrite(str(RAW / ("dbg_%s.jpg" % pk)), im)
    items = []; tiles = []
    for iid, sign, cat, lab, tr, pk, meta, box, note in ITEMS:
        n, pp, pl = PAGES[pk]
        x0, y0, x1, y1 = [int(round(v * DS)) for v in box]
        m = binarise(imgs[pk], x0, y0, x1, y1, 0.10 if pk.startswith("A") else 0.25)
        if m.sum() == 0: print("EMPTY", iid); continue
        pad = 6; ys, xs = np.where(m > 0)
        mm = np.pad(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], pad)
        png = 255 - mm
        cv2.imwrite(str(D / "png" / (iid + ".png")), png)
        (D / "svg" / (iid + ".svg")).write_text(svg_wrap(mask_to_path(m)))
        items.append(dict(id=iid, sign=sign, category=cat, label_as_written=lab + " = " + tr, source_title=SRCT,
                          manuscript_or_print=meta["manuscript"], folio_or_plate_or_page="%s, printed p. %s, MS %s" % (pl, pp, FIG[pk]),
                          date_text=meta["date_text"], date_start=meta["date_start"], date_end=meta["date_end"], pre1450=meta["pre1450"],
                          image_url=IA % n, page_url=PAGEURL % n,
                          licence="public domain (Berthelot 1887 print), via Internet Archive", box=[x0, y0, x1, y1],
                          note=note + "; 1887 photoengraved facsimile, not the manuscript itself"))
        tiles.append((iid, sign, meta["date_start"], png))
    (D / "index.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    for fname, sid, sname, flt in (("symbollab_set_pre1450.json", "alchemical_dated_pre1450", "Alchemical signs (dated, pre-1450)", lambda i: i["pre1450"] in ("yes", "partly")),
                                   ("symbollab_set_later.json", "alchemical_dated_later", "Alchemical signs (dated, later)", lambda i: i["pre1450"] == "no")):
        ss = dict(set_id=sid, name=sname, items=[
            dict(id="%s.%s" % (sid, it["id"]), name="%s (%s)" % (it["sign"], it["label_as_written"].split(" = ")[0]),
                 svg_path="../data99/alchemical_dated/svg/%s.svg" % it["id"], meaning=it["label_as_written"].split(" = ")[1],
                 date="%s [pre1450: %s]" % (it["date_text"].split(" (")[0], it["pre1450"]), source=it["page_url"]) for it in items if flt(it)])
        (D / fname).write_text(json.dumps(ss, indent=1, ensure_ascii=False))
    cw, ch = 200, 250; cols = 8; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("L", (cols * cw, rows * ch), 255); dr = ImageDraw.Draw(sh)
    for k, (iid, sign, ds, png) in enumerate(tiles):
        im = Image.fromarray(png); s = min(150 / im.size[0], 150 / im.size[1], 3.0)
        im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
        cx, cy = (k % cols) * cw, (k // cols) * ch
        sh.paste(im, (cx + (cw - im.size[0]) // 2, cy + 8 + (160 - im.size[1]) // 2))
        dr.text((cx + 6, cy + 175), iid[:30], fill=0); dr.text((cx + 6, cy + 192), sign, fill=0); dr.text((cx + 6, cy + 209), "~%d" % ds, fill=0)
        dr.rectangle([cx, cy, cx + cw - 1, cy + ch - 1], outline=170)
    sh.save(D / "sheet.png")
    print(len(items), "items")

if __name__ == "__main__": main()
