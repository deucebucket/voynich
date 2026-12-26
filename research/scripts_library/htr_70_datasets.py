"""Write data_library/htr_datasets.csv: every HTR-United catalogue entry (138) plus extra open HTR/palaeography
datasets found through the Zenodo/HF APIs, with size, licence, date range, languages, format, whether
abbreviations are marked (from our own scan stats), image/IIIF reference, download URL, local slug."""
import yaml, csv, json, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
cat = yaml.safe_load(open(BASE / "data_library/texts/htr/_catalogue/htr-united.yml", encoding="utf-8"))
stats = {r["dataset"]: r for r in csv.DictReader(open(BASE / "data_library/htr_dataset_stats.csv", encoding="utf-8"))}
# catalogue index -> local slug
LOCAL = {0: "transcribo2024_literary", 1: "onb3891", 13: "transcribo2025_vernacular", 14: "augustinian_canonesses", 20: "koenigsfelden", 23: "klosterneuburg48",
         25: "iforal", 26: "ciham_fabliaux", 27: "ciham_liber", 40: "gallicorpora_mss15", 44: "gallicorpora_incunable15", 53: "cremma_medieval_lat", 55: "cremma_medieval",
         63: "htromance_french", 64: "htromance_italian", 65: "htromance_latin", 66: "htromance_spain", 69: "verard", 72: "boccace_genealogie", 78: "decameronfr",
         104: "paris_bible", 111: "hpgtr_greek", 115: "anglicana_legal", 118: "transcribo2025_latin", 124: "padesov_bible", 131: "enhg_diplomatic_1480",
         134: "stavronikita114", 135: "stavronikita53", 137: "enp", 15: "syriac_stmark36"}
rows = []
def vol(v):
    return "; ".join(f"{x['count']} {x['metric']}" for x in v) if isinstance(v, list) else str(v)
def lic(l):
    if isinstance(l, list): return "; ".join(x.get("name", "") for x in l)
    return l.get("name", "") if isinstance(l, dict) else str(l)
for i, e in enumerate(cat):
    slug = LOCAL.get(i, "")
    st = stats.get(slug, {})
    rows.append(dict(source="HTR-United catalogue", cat_index=i, slug=slug, title=" ".join(e["title"].split())[:140], url=e["url"],
        date_from=e["time"].get("notBefore", ""), date_to=e["time"].get("notAfter", ""), languages=",".join(e["language"]), licence=lic(e["license"]),
        format=e["format"], volume=vol(e["volume"]), script_type=e.get("script-type", ""), downloaded="y" if slug else "n",
        scan_lines=st.get("lines", ""), lines_abbrev_marker_chars=st.get("lines_abbrev_marker_chars", ""), lines_rum_A75D=st.get("lines_rum_A75D", ""),
        lines_digit4=st.get("lines_digit4", ""), lines_planet_zodiac=(int(st["lines_planet_sign"]) + int(st["lines_zodiac_sign"])) if st else "",
        notes="" if slug else "not downloaded (out of period/priority, images only, or access on request)"))
EXTRA = [
 ("catmus_medieval", "CATMuS Medieval (HF CATMuS/medieval)", "https://huggingface.co/datasets/CATMuS/medieval", "", "", "multi (lat,fro,fra,spa,cat,ita,nld,...)", "CC-BY-4.0", "parquet (image-text lines; graphematic, abbreviations NOT resolved per Zenodo model card)", "346 parquet shards", "text+metadata only fetched via range reads; rows carry shelfmark+century only (no page/IIIF link, no line id)"),
 ("catmus_zenodo", "CATMuS Medieval (Zenodo 21488839 Kraken model record)", "https://doi.org/10.5281/zenodo.21488839", "", "", "fro,frm,lat,spa,ita", "CC-BY-4.0", "model + card", "16 MB", "model card: 'strictly graphematic transcriptions. No abbreviations are resolved.'"),
 ("scta_htr", "SCTA HTR training data (HF scta/scta-htr-training-data)", "https://huggingface.co/datasets/scta/scta-htr-training-data", "", "", "lat", "not stated on card", "parquet: page img_url (IIIF Image URL, loris2.scta.info) + line boxes + text", "4520 pages", "img_url + bounding_boxes give an IIIF region per line; text is expanded (no abbreviation marks); dates not in card"),
 ("home_alcar", "HOME-Alcar: Aligned and Annotated Cartularies", "https://doi.org/10.5281/zenodo.5600884", "", "", "lat,fra", "CC-BY-4.0", "ALTO/PAGE + TEI", "12 GB zip (transcription entries archived here as tar.xz)", "date range not stated in record description"),
 ("himanis_guerin", "HIMANIS Guerin (ground truth for French royal chancery registers)", "https://doi.org/10.5281/zenodo.5535306", "", "", "lat,fra", "CC-BY-4.0", "ALTO/PAGE", "1217 images, 30015 lines (record text)", "Zenodo: Guerin 1 + Guerin 2"),
 ("himanis_scribes", "HIMANIS-Scribes (JJ37-JJ50)", "https://doi.org/10.5281/zenodo.10881911", "1303", "1315", "lat,fra", "CC-BY-4.0", "images + scribe annotations", "3300+ images (10.9 GB)", "only readme/annotation csv-ish fetched"),
 ("himanis_actseg", "HIMANIS-ActSegmentation (registers JJ60-JJ95)", "https://doi.org/10.5281/zenodo.23468027", "1320", "1365", "lat,fra", "AGPL-3.0+", "YOLO models", "88 MB", "models only"),
 ("tridis_dataset", "TRIDIS dataset: HTR for Latin and French documentary manuscripts", "https://doi.org/10.5281/zenodo.7401833", "1100", "1500", "lat,fra,spa", "CC-BY-4.0", "PAGE/ALTO", "600 MB", "record: 'mostly charters and registers from the Late-medieval period (12th-15th)'"),
 ("winterschool2023_onb3891", "HTR Winter School 2023/24 Late Medieval Latin, ONB Cod. 3891", "https://doi.org/10.5281/zenodo.10589479", "1200", "1299", "lat", "CC-BY-4.0", "PAGE", "8 MB", "dates from HTR-United catalogue entry for ONB 3891"),
 ("winterschool2025_latin", "HTR Winter School 2025 Late Medieval Latin", "https://doi.org/10.5281/zenodo.17911438", "1200", "1500", "lat", "CC-BY-4.0", "PAGE", "208 MB", "record: Central European MSS 13th-15th c."),
 ("onb2160", "Wien ONB Cod. 2160 f.164-184 GT (Winter School 2022)", "https://doi.org/10.5281/zenodo.7537204", "850", "875", "lat", "CC-BY-4.0", "PAGE", "136 MB", "9th c. (early); not used for 1350-1450"),
 ("stabs_ratsbuecher", "StABS Ratsbuecher O10, Urfehdenbuch X (Basel)", "https://doi.org/10.5281/zenodo.5153263", "1563", "1569", "deu", "CC-BY-NC-SA-4.0", "ALTO+PAGE+TXT", "178 MB", "record text names Urfehdenbuch X 1563-1569 (post-1450)"),
 ("diva_hisdb", "DIVA-HisDB (3 medieval MSS, 150 pages)", "https://doi.org/10.5281/zenodo.19127869", "", "", "lat", "CC-BY-4.0", "images + pixel-level layout GT; no transcription", "1.3 GB", "layout only; nothing text to fetch"),
 ("clamm2016", "CLaMM 2016 (Classification of Medieval Handwritings in Latin Script)", "https://doi.org/10.5281/zenodo.5526880", "", "", "lat", "CC-BY-4.0", "images + label CSV (script type)", "8 GB", "label CSVs fetched; file names encode Gallica ark+folio for BnF images; no transcription"),
 ("clamm2017", "CLaMM 2017 (ICDAR) dated script classes", "https://doi.org/10.5281/zenodo.5527690", "", "", "lat", "CC-BY-4.0", "images + label CSV (script type + date class)", "12 GB", "label CSVs fetched (SCRIPT_TYPE and DATE_TYPE codes; mapping in competition paper)"),
 ("manicule2026_latin", "Manicule 2026 Latin Medieval", "https://doi.org/10.5281/zenodo.20676471", "900", "1400", "lat", "CC0", "model card only", "16 MB", "record: charters 10th-14th c., abbreviations expanded; model only"),
 ("regg_f3_damaged", "Regg.F.III-damaged ATR model", "https://doi.org/10.5281/zenodo.23313428", "", "", "deu", "CC-BY-4.0", "model", "25 MB", "model only"),
 ("bifrost", "Bifrost HTR model Old Norse", "https://doi.org/10.5281/zenodo.15366732", "", "", "non", "CC-BY-4.0", "model", "16 MB", "model only"),
 ("castilian_latemedieval", "Late medieval Castilian text recognition dataset (data_v2)", "https://zenodo.org/records/8406222", "1300", "1500", "spa", "CC-BY-NC-SA-4.0", "ALTO/PAGE (allographetic + graphematic)", "2.1 GB zip (xml only fetched)", "dates from HTR-United entry"),
 ("klosterneuburg48", "Klosterneuburg Cod. 48 GT (Zenodo 7466928)", "https://doi.org/10.5281/zenodo.7466928", "1440", "1449", "gmh", "CC-BY-4.0", "PAGE+ALTO", "2 MB", "sermons of Nikolaus von Dinkelsbuehl; dates from HTR-United entry"),
 ("gt_free_eval_oldfrench", "Ground-truth free evaluation, Old French+Latin literary MSS", "https://doi.org/10.5281/zenodo.7234399", "", "", "fro,lat", "CC-BY-4.0", "ALTO + ManuscriptsIIIF.csv (5614 BnF etc. MSS with manifest URL and century)", "11 GB", "predictions (HTR output, not ground truth) deleted; ManuscriptsIIIF.csv kept"),
 ("enhg_waterdamaged_15c", "Diplomatic HTR GT, water-damaged lines (ENHG, 15th c.)", "https://doi.org/10.5281/zenodo.21438740", "1400", "1500", "gmh", "CC-BY-4.0", "PAGE", "2258 lines", "U+A75B r-rotunda used"),
 ("amsmb_dataverse", "AMSMB HTR (BSC Dataverse)", "https://dataverse.bsc.es/dataset.xhtml?persistentId=perma:BSC/0VB0MC", "1208", "1499", "lat,cat", "CC-BY-SA-4.0", "PAGE xml (+jpg not fetched)", "100 pages", ""),
 ("distinguo_nakala", "DISTINGUO ground truth (Nakala 10.34847/nkl.48ad8b8d): 8 distinction collections", "https://nakala.fr/10.34847/nkl.48ad8b8d", "1250", "1499", "lat", "CC-BY-4.0", "PAGE xml (images not fetched)", "8 zips ~1.5 GB with images", "manuscripts: Assisi 408, Klagenfurt Perg.-Hs. 6, Lille 100, Praha NK VI.B.22, Reims 511, Saint-Omer 367, Troyes 1600, Firenze Plut. 28 sin. 02"),
 ("am56_4to_jonsbok", "HTR model AM 56 4to (Jonsbok, 14th c.)", "https://doi.org/10.5281/zenodo.20544313", "1300", "1400", "non", "CC-BY-4.0", "model", "16 MB", "model only"),
 ("oicen_catmus", "OICEN-HTR (CATMuS fine-tune)", "https://doi.org/10.5281/zenodo.23018274", "", "", "non/isl", "CC-BY-SA-4.0", "model", "17 MB", "model only"),
 ("hybrid_inzigkofen", "Hybrid HTR workflow Transkribus/eScriptorium (Inzigkofen)", "https://doi.org/10.5281/zenodo.20299269", "", "", "gmh", "CC-BY-4.0", "doc", "6 MB", "no transcription files in record"),
]
for slug, title, url, a, b, lang, l, fmt, size, note in EXTRA:
    st = stats.get(slug, {})
    rows.append(dict(source="Zenodo/HF search (not in HTR-United catalogue)", cat_index="", slug=slug, title=title, url=url, date_from=a, date_to=b, languages=lang,
        licence=l, format=fmt, volume=size, script_type="", downloaded="y" if (BASE / "data_library/texts/htr" / slug).exists() else "n",
        scan_lines=st.get("lines", ""), lines_abbrev_marker_chars=st.get("lines_abbrev_marker_chars", ""), lines_rum_A75D=st.get("lines_rum_A75D", ""),
        lines_digit4=st.get("lines_digit4", ""), lines_planet_zodiac=(int(st["lines_planet_sign"]) + int(st["lines_zodiac_sign"])) if st else "", notes=note))
with open(BASE / "data_library/htr_datasets.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows))
