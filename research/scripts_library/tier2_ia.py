"""Internet Archive OCR text (_djvu.txt) of public-domain scholarly editions of pre-1450 texts.
Item metadata (licenseurl, date, creator) read from archive.org/metadata. One corpus dir per group."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
# group -> (title, needs, genre, language, text-date-range, [(identifier, text_date_start, text_date_end, date_basis, short_title)])
G = {
 "ia_medical_herbal_editions": ("IA OCR: medieval medical / herbal / Salernitan texts in public-domain editions", "t2_herbal,t2_nonlatin", "herbal, pharmacopoeia, gynaecology, medicine", "Latin, Old English, French, Catalan, English", "11th-15th c. texts (editions 1830-1920)", [
   ("alphitaamedicob00mowagoog", 1300, 1400, "Alphita (Salernitan glossary), Mowat 1887 ed. of Oxford Bodl. Douce 29 (14th c.)", "Alphita (Mowat 1887)"),
   ("b21689015", 1300, 1400, "Sinonoma Bartholomei, Mowat 1882 ed. (Oxford Pembroke 5, c.1300)", "Sinonoma Bartholomei (Mowat 1882)"),
   ("loperasalernita00camugoog", 1150, 1200, "Circa instans (Platearius, 12th c.), Camus 1886 ed.", "L'Opera salernitana Circa instans (Camus 1886)"),
   ("BIUSante_pharma_032591", 1150, 1250, "Dorveaux 1913 French translation of Circa instans (Liber de simplici medicina)", "Le livre des simples medecines (Dorveaux 1913)"),
   ("circainstans00plat", 1150, 1200, "Circa instans (Platearius) IA scan, catalogue date 1175", "Circa instans (Platearius)"),
   ("leechdomswortcun01cock", 900, 1100, "Cockayne 1864 vol.1: Old English Herbarium of Apuleius and Medicina de quadrupedibus (mss 10th-11th c.)", "Leechdoms vol 1 (Cockayne 1864)"),
   ("leechdomswortcun02cock", 900, 1100, "Cockayne 1865 vol.2: Leechbook of Bald, Lacnunga (mss 10th-11th c.)", "Leechdoms vol 2 (Cockayne 1865)"),
   ("leechdomswortcun03cock", 900, 1100, "Cockayne 1866 vol.3: Old English medical, astronomical and calendar texts", "Leechdoms vol 3 (Cockayne 1866)"),
   ("hildegardiscaus00hildgoog", 1150, 1160, "Hildegard of Bingen Causae et curae, Kaiser 1903 ed. (c.1150-1160)", "Hildegard Causae et curae (Kaiser 1903)"),
   ("jstor-432734", 1100, 1200, "Hamilton 1906 on Trotula (Salernitan women's medicine, 12th c.)", "Trotula (Hamilton 1906)"),
   ("trotulademestrej00barcuoft", 1300, 1400, "Trotula de mestre Johan, Catalan translation ed. 1917", "Trotula de mestre Johan (Catalan)"),
   ("b21969012", 1100, 1300, "Regimen sanitatis Salernitanum, Latin text with English, ed. 1830", "Regimen sanitatis Salernitanum (1830)"),
   ("IA41548404_0136", 1400, 1450, "Liber de diversis medicinis, Thornton MS (Lincoln Cathedral A.5.2, c.1440), Ogden 1938 ed.", "Liber de diversis medicinis (Ogden)"),
 ]),
 "ia_recipe_cookery_editions": ("IA OCR: medieval cookery / household recipe texts in public-domain editions", "t2_recipe", "recipes, household management", "Middle English, Old French", "14th-15th c. texts (editions 1780-1892)", [
   ("twofifteenthcent00aust", 1425, 1440, "Harleian MS 279 (c.1430) and Harleian 4016, Austin 1888 ed.", "Two fifteenth-century cookery-books (Austin 1888)"),
   ("libercurecocorum00morr", 1400, 1450, "Liber cure cocorum, Sloane 1986 (c.1440), Morris 1862 ed.", "Liber cure cocorum (Morris 1862)"),
   ("ViandierDeTailleventPichonAvecSuppl", 1300, 1400, "Le Viandier (Taillevent), Pichon & Vicaire 1892 ed. (mss 14th-15th c.)", "Le Viandier (Pichon 1892)"),
   ("lemnagierdepari00renagoog", 1392, 1394, "Le Menagier de Paris, Pichon 1846 ed. (composed 1392-94)", "Le Menagier de Paris vol (Pichon 1846) a"),
   ("lemnagierdepari01renagoog", 1392, 1394, "Le Menagier de Paris, Pichon 1846 ed.", "Le Menagier de Paris vol (Pichon 1846) b"),
   ("lemnagierdepari02renagoog", 1392, 1394, "Le Menagier de Paris, Pichon 1846 ed.", "Le Menagier de Paris vol (Pichon 1846) c"),
   ("b21529401", 1390, 1400, "Forme of Cury roll (c.1390), Pegge 1780 ed.", "The Forme of Cury (Pegge 1780)"),
 ]),
 "ia_verse_editions": ("IA OCR: medieval verse (hymns, songs, Middle English alliterative and rhymed verse) in public-domain editions", "t2_verse", "verse, hymns, songs", "Latin, Middle English, German", "9th-15th c. texts (editions 1847-1912)", [
   ("CarminaBuranaSchmeller4ed", 1200, 1250, "Carmina Burana (Clm 4660, c.1230), Schmeller 1904 4th ed.", "Carmina Burana (Schmeller 1904)"),
   ("bub_gb_fE8gMwITr70C", 1200, 1250, "Carmina Burana, Schmeller 1847 first ed.", "Carmina Burana (Schmeller 1847)"),
   ("analectahymnicam01drev", 800, 1500, "Analecta hymnica medii aevi vol 1 (Dreves 1886)", "Analecta hymnica 1"),
   ("analectahymnicam09drev", 800, 1500, "Analecta hymnica medii aevi vol 9 (Dreves 1890)", "Analecta hymnica 9"),
   ("analectahymnicam20drev", 800, 1500, "Analecta hymnica medii aevi vol 20", "Analecta hymnica 20"),
   ("analectahymnicam27drev", 800, 1500, "Analecta hymnica medii aevi vol 27", "Analecta hymnica 27"),
   ("analectahymnica40drevuoft", 800, 1500, "Analecta hymnica medii aevi vol 40", "Analecta hymnica 40"),
   ("analectahymnicam50drevuoft", 800, 1500, "Analecta hymnica medii aevi vol 50", "Analecta hymnica 50"),
   ("visionofwilliamc00langiala", 1370, 1390, "Piers Plowman (B-text c.1377), Skeat 1886 three parallel texts", "Piers Plowman (Skeat 1886)"),
   ("pearlanonymousen00osgo", 1370, 1400, "The Pearl (Cotton Nero A.x, c.1400), Osgood 1907 ed.", "The Pearl (Osgood 1907)"),
 ]),
 "ia_astronomy_tables_editions": ("IA OCR: medieval astronomical / calendrical texts and tables in public-domain editions", "t2_table,b_jupiter,a_numeral4", "astrolabe, astronomical tables, calendars", "Middle English, Latin", "14th c. texts (editions 1870-1881)", [
   ("treatiseonastrol00chauuoft", 1391, 1392, "Chaucer Treatise on the Astrolabe, composed 1391, Skeat/EETS 1870 ed.", "Treatise on the Astrolabe (1870)"),
   ("atreatiseonastr00skeagoog", 1391, 1392, "Chaucer Treatise on the Astrolabe, Skeat 1872 ed. (includes tables and notes)", "Treatise on the Astrolabe (Skeat 1872)"),
   ("11664974bsb", 1391, 1392, "Chaucer Treatise on the Astrolabe, 1881 ed.", "Treatise on the Astrolabe (1881)"),
 ]),
 "ia_accounts_inventories_wills_editions": ("IA OCR: medieval inventories, wills, account rolls and royal inventories in public-domain editions", "t2_inventory,c_merchant", "inventories, wills, account rolls", "Latin, Middle English, Old French", "13th-15th c. documents (editions 1835-1898)", [
   ("inventairedumobi00laba", 1363, 1380, "Inventaire du mobilier de Charles V (1363-1380), Labarte 1879 ed.", "Inventaire du mobilier de Charles V (Labarte 1879)"),
   ("testamentaeborac01york", 1300, 1450, "Testamenta Eboracensia vol 1 (York wills from 1300s), Raine 1836", "Testamenta Eboracensia 1 (Raine 1836)"),
   ("testamentaeborac02york", 1300, 1450, "Testamenta Eboracensia vol 2, Raine 1836", "Testamenta Eboracensia 2"),
   ("willisandinvent00woodgoog", 1300, 1450, "Wills and inventories illustrative of the history, manners, language of the northern counties, Raine 1835", "Wills and inventories, northern counties (Raine 1835)"),
   ("willsinventories00richrich", 1400, 1500, "Wills and inventories from the registry of the archdeaconry of Richmond, Raine 1853", "Wills and inventories, Richmond archdeaconry (1853)"),
   ("willsinvregdupt200surtuoft", 1300, 1450, "Wills and inventories from the registry at Durham part 2 (Surtees)", "Wills and inventories, Durham pt 2"),
   ("extractsfromacc00fowlgoog", 1278, 1537, "Extracts from the account rolls of the Abbey of Durham, Fowler 1898 vol 1", "Durham account rolls (Fowler 1898)"),
   ("extractsaccountr01surtuoft", 1278, 1537, "Extracts from the account rolls of the Abbey of Durham vol 1 (Surtees)", "Durham account rolls vol 1"),
   ("extractsaccountr02surtuoft", 1278, 1537, "Extracts from the account rolls of the Abbey of Durham vol 2 (Surtees)", "Durham account rolls vol 2"),
   ("calendarofwillsp01lond", 1258, 1688, "Calendar of wills in the Court of Husting, London, Sharpe 1889 part 1 (1258-1358)", "Court of Husting wills (Sharpe 1889) pt1"),
   ("calendarofwillsp02lond", 1258, 1688, "Calendar of wills in the Court of Husting, London, Sharpe 1889 part 2 (1358-1688)", "Court of Husting wills (Sharpe 1889) pt2"),
 ]),
 "ia_mercantile_tariff_editions": ("IA OCR: Florentine mercantile handbook and tax/price records (Pegolotti Pratica della mercatura) in 18th c. edition", "t2_table,c_merchant", "merchant handbook, tariffs, weights and measures", "Italian (Tuscan), Latin", "14th-15th c. texts (ed. 1765-66)", [
   ("bub_gb_IRIxirmx9JAC", 1335, 1343, "Pegolotti, Pratica della mercatura (c.1340), Pagnini 1766 ed. (vol 3 of Della decima)", "La pratica della mercatura (Pegolotti, Pagnini 1766)"),
   ("bub_gb_JVvKiBT4s_MC", 1300, 1450, "Pagnini, Della decima e di varie altre gravezze imposte dal comune di Firenze (1765), prints medieval tax and tariff texts", "Della decima e di varie altre gravezze (Pagnini 1765)"),
 ]),
 "ia_charters_codex_diplomatici": ("IA OCR: Latin charter collections (Codices diplomatici) in public-domain editions", "t2_inventory,t2_nonlatin", "charters, diplomatic documents", "Medieval Latin", "9th-15th c. documents (editions 1867-1905)", [
   ("codexdiplomatic01zakrgoog", 1136, 1450, "Codex diplomaticus Majoris Poloniae vol 1, Zakrzewski 1877 (charters 1136-)", "Codex diplomaticus Majoris Poloniae 1"),
   ("codexdiplomatic02zakrgoog", 1136, 1450, "Codex diplomaticus Majoris Poloniae vol 2", "Codex diplomaticus Majoris Poloniae 2"),
   ("codexdiplomatic00unkngoog", 1100, 1450, "Codex diplomaticus regni Croatiae, Dalmatiae et Slavoniae, Kukuljevic 1874", "Codex diplomaticus Croatiae (Kukuljevic 1874)"),
   ("codexdiplomatic06unkngoog", 1100, 1450, "Codex diplomaticus Anhaltinus, Heinemann 1867", "Codex diplomaticus Anhaltinus (Heinemann 1867)"),
   ("codexdiplomaticu02maiouoft", 1100, 1400, "Codex diplomaticus ord. E.S. Augustini Papiae vol 2, Maiocchi 1905", "Codex diplomaticus Augustini Papiae 2"),
   ("codexdiplomaticu03maiouoft", 1100, 1400, "Codex diplomaticus ord. E.S. Augustini Papiae vol 3, Maiocchi 1905", "Codex diplomaticus Augustini Papiae 3"),
   ("codexdiplomatic00nathgoog", 1100, 1450, "Codex diplomaticus Moenofrancofurtanus (Frankfurt), Boehmer 1901", "Codex diplomaticus Moenofrancofurtanus"),
 ]),
 "ia_merchant_account_books_editions": ("IA OCR: merchant account book, merchant letters, Boccaccio's notebook, London custumals in public-domain editions", "t2_table,c_merchant,t2_inventory", "account book, letters, notebook, custumal", "Latin, Middle Low German, Italian, Old French/Middle English", "14th-15th c. (editions 1859-1921)", [
   ("dashandlungsbuch00geld", 1367, 1392, "Handlungsbuch Vickos von Geldersen (Hamburg merchant account book, entries 1367-1392), Nirrnheim 1895 ed.", "Das Handlungsbuch Vickos von Geldersen (Nirrnheim 1895)"),
   ("hildebrandvecki00stiegoog", 1398, 1428, "Hildebrand Veckinchusen letters (merchant correspondence 1398-1428), Stieda 1921 ed.", "Hildebrand Veckinchusen Briefwechsel (Stieda 1921)"),
   ("lozibaldonebocca00boccuoft", 1340, 1375, "Boccaccio Zibaldone (Laur. Plut. XXIX-8, notebook c.1340-1375), 1915 ed.", "Lo Zibaldone Boccaccesco (1915)"),
   ("p1munimentagildh02rile", 1419, 1419, "Liber Albus (London compiled 1419) in Munimenta Gildhallae vol 1, Riley 1859", "Munimenta Gildhallae Londoniensis I (Riley 1859)"),
   ("p2munimentagildh02rile", 1300, 1419, "Liber custumarum in Munimenta Gildhallae vol 2, Riley 1860", "Munimenta Gildhallae Londoniensis II (Riley 1860)"),
 ]),
}
def meta(i):
    f = T.CACHE / f"iameta_{i}.json"
    if f.exists(): return json.loads(f.read_text())
    m = liblib.get_json(f"https://archive.org/metadata/{i}")
    f.write_text(json.dumps(m)); return m
def run(only=None):
    for g, (title, needs, genre, lang, dr, items) in G.items():
        if only and g not in only: continue
        d = T.corpus_dir(g)
        if (d / "STATS.json").exists() and not only: continue
        toks = 0; rows = []; lics = set()
        for (i, a, b, basis, short) in items:
            try:
                m = meta(i)
                files = [x["name"] for x in m.get("files", []) if x["name"].endswith("_djvu.txt")]
                if not files: print("NO_DJVU", i); continue
                f = d / f"{i}.txt"
                if not f.exists():
                    t = liblib.get(f"https://archive.org/download/{i}/{files[0]}", timeout=300)
                    f.write_text(t)
                t = f.read_text(); c = T.count_tokens(t)
                md = m.get("metadata", {})
                lic = md.get("licenseurl") or "no licenseurl; edition published " + str(md.get("date") or md.get("year")) + " (public domain in US by date; check IA item page)"
                lics.add(lic[:80]); toks += c
                rows.append(dict(id=i, title=short, ia_title=md.get("title"), creator=md.get("creator"), edition_date=str(md.get("date") or md.get("year")),
                                 date_start=a, date_end=b, date_basis=basis, language=md.get("language"), licence=lic, tokens=c, file=f"{i}.txt",
                                 url=f"https://archive.org/details/{i}"))
                print("ok", i, c, flush=True)
            except Exception as e:
                print("ERR", i, e, flush=True)
        if not rows: continue
        T.register(g, title=title, source_url="https://archive.org (items listed in ROWS.json)", licence="Public domain editions (published before 1930) per IA item metadata; per-item licenceurl in ROWS.json",
                   licence_text="Texts are IA-generated OCR (_djvu.txt) of 19th/early-20th c. editions of medieval works. The medieval texts and pre-1930 editions are public domain in the US. Per-item licence/rights from archive.org metadata are recorded in ROWS.json. OCR is uncorrected and noisy.",
                   language=lang, date_range=dr, tokens=toks, documents=len(rows),
                   line_status="Printed-edition lines (OCR), NOT manuscript lines; verse/table layout partly retained; page headers/footnotes/apparatus mixed in",
                   word_spacing="edition spacing (normalised, expanded abbreviations typical of printed editions)", formats="txt (IA _djvu.txt OCR)",
                   notes="Uncorrected OCR; editorial apparatus, translations and commentary are interleaved with the medieval text in many items.",
                   needs=needs, genre=genre, transcription_source="Internet Archive OCR of printed critical editions", access_method="download (archive.org/download)", rows=rows)
if __name__ == "__main__": run(sys.argv[1:] or None)
