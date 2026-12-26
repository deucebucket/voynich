import json
D='../wt100/data45/cappelli_abbrev_signs/index.json'
idx={i['id'].split('.')[1]:i for i in json.load(open(D))}
PN={'XXVI':31,'XXVII':32,'XXXI':36,'XXXII':37,'XXXIII':38,'XXXIV':39,'XXXV':40}
T,P,F='true','partly','false'
# id: (gloss, ocr, trace_ok, trace_note, position, note)
R={}
def a(i,g,o,t,tn,pos,note=''): R[i]=(g,o,t,tn,pos,note)
G26=lambda g:g
a('pXXVI_00','bre..., ber..., ...ub',T,True,'ok; trailing comma not traced','row 1 of 10 (top), variant 1 of 2 (crossed-stem b)','Row reads "b, b = bre..., ber..., ...ub"; gloss shared by both variants.')
a('pXXVI_01','bre..., ber..., ...ub',T,True,'ok (hook-topped b); preceding comma not traced','row 1, variant 2 of 2','Shared row gloss.')
a('pXXVI_02','cum, con, cen...',T,True,'ok (c with bar above)','row 2','')
a('pXXVI_03','condam (quondam)',T,True,'ok (9-shaped sign with bar)','row 3','')
a('pXXVI_04','de..., der..., ...ud',T,True,'ok (round d bowl, crossed upright stem); comma omitted','row 4, variant 1 of 2','Round (uncial) d bowl with an upright, crossed stem (looks like "ct"). OCR was correct. Printed "de..., der..., ...ud" (suffix reading ...ud). Gloss is the row gloss shared with sign 5.')
a('pXXVI_05','de..., der..., ...ud',T,True,'ok (looped 8/gamma-like sign)','row 4, variant 2 of 2','Not a d-bowl sign: a looped, 8/gamma-like form, second variant of the same row. Printed gloss identical to sign 4 ("de..., der..., ...ud"); OCR correct. Cappelli prints the two variants as "sign, sign = ..." so the reading belongs to the pair, not to sign 5 individually.')
a('pXXVI_06','haec, hoc, her...',T,True,'ok; small stem artifacts (broken dots)','row 5','')
a('pXXVI_07','vel, ul..., ...el',P,True,'ok; trailing comma included in trace','row 6, variant 1 of 2 (t with cross)','OCR "mee vel, TU. el" garbled; correct reading "vel, ul..., ...el".')
a('pXXVI_08','vel, ul..., ...el',P,True,'ok (crossed hooked stem)','row 6, variant 2 of 2','Same as 07.')
a('pXXVI_09','men..., mun...',T,True,'ok (m with bar)','row 7','')
a('pXXVI_10','non, nun...',T,True,'ok (n with bar)','row 8','')
a('pXXVI_12','obiit',T,True,'ok (circle with bar and flourish)','row 9','')
a('pXXVI_13','per, par... por...',F,True,'ok (p with crossed stem)','row 10','OCR gloss absent in index (None). Printed "per, par... por..." (no comma between par... and por...). Not in index meaning.')
a('pXXVI_14','prae, pre... ¹)',T,True,'ok (p with curl above)','row 11, variant 2 of 2 (right)','Footnote 1: "Die gerade Linie ueber dem p und ueber dem q konnte zuweilen durch eine dem Zeichen fuer us aehnliche Kurve ersetzt werden, die den gleichen Wert hatte." So this curl-topped p is the curve substitute for the bar of sign 15, same value. OCR "*)" = footnote marker 1).')
a('pXXVI_15','prae, pre... ¹)',T,False,'MACRON BAR OMITTED: print shows p with a straight bar above; trace is a bare p (bar fell outside crop box). Also includes trailing comma.','row 11, variant 1 of 2 (left)','Straight line above p is the defining feature (cf. footnote 1). Trace misses it, so it looks like plain p / differs from sign 13 only by tail.')
a('pXXVII_00','quae',T,True,'ok (q with bar above)','row 1 of 5 (top)','Row 2 (qq = quoque) not in set.')
a('pXXVII_01','quam',T,False,'TILDE OMITTED: print has a wavy tilde above q (and cross on stem); trace has the crossed stem but no tilde','row 3','')
a('pXXVII_02','ter..., tem..., ten...',P,True,'ok (t with bar above)','row 4','OCR garbled; correct "ter..., tem..., ten...".')
a('pXXVII_03','ven..., ver...',P,False,'OVERBAR OMITTED: print is u with a bar above; trace is bare u','row 5','OCR "vena, Ver..." garbled.')
a('pXXXI_00','der..., de..., di... — Z. B.:',P,True,'ok; trailing comma included','block 1 (top of page), variant 1 of 2','Printed "der..., de..., di... — Z.B.:" (italic reading, then Z.B. = zum Beispiel, example words follow: decernimus, derelicto, creditur). OCR read di as dt. Same sign pair as XXVI row 4 but here printed order der, de, di (no ...ud).')
a('pXXXI_01','der..., de..., di... — Z. B.:',P,True,'ok (looped 8/gamma-like form with hooked top)','block 1, variant 2 of 2','Shared row gloss; OCR di read as dt.')
a('pXXXI_04','esse. — Z. B.:',F,False,'Traces the two e glyphs only; the little tick marks printed above each e are omitted','block 2 (after d block); two e-glyphs','Box covers a pair of e signs (e, e). Reading printed in italic "esse." followed by "Z. B.:". OCR "SS6.2 1D" garbage.')
a('pXXXI_06','fer..., fre.... fir... — Z. B.:',F,True,'ok (f with crossed stem and curl); comma not traced','block 3, variant 1 of 3','Printed "fer..., fre...., fir..." (4 dots after fre as printed). OCR garbage.')
a('pXXXI_07','fer..., fre.... fir... — Z. B.:',F,True,'ok; box covers variants 2 and 3 (two f signs plus comma)','block 3, variants 2+3 merged','Item contains TWO signs.')
a('pXXXI_08','feriis',T,True,'ok for the f; rest of word (iis) not traced','block 3, first example word','This is an example WORD (f + marks + iis) under head gloss "fer..., fre...., fir... — Z. B.:". The printed gloss "feriis" refers to the whole word, not to the f sign alone.')
a('pXXXI_12','gar..., ger..., gre... — Z. B.:',P,True,'noisy: g with tick plus stray fragments (left tick, comma) in the trace','block 4, variant 1 of 5','Five g variants in the head row; this is the first. OCR got only "gre..." right.')
a('pXXXII_00','her..., hab... — Z. B.:',T,True,'ok; box covers variants 1 and 2 (plus commas); third variant not included','block 1 (top), variants 1+2 of 3 merged','Item contains TWO h-signs. Printed "her..., hab... — Z. B.:" (reading italic). Examples follow: habes, heredes, heremo (eremo).')
a('pXXXII_03','Jer... — Z. B.:',T,True,'ok (J with curl tail); comma omitted','block 3 (J block), variant 1 of 2','Examples: Jeremiae, Jerarchiam.')
a('pXXXII_04','Jer... — Z. B.:',T,True,'ok (J with small mark upper right)','block 3, variant 2 of 2','')
a('pXXXII_05','ler..., ...ul, lor..., al... — Z. B.:',P,True,'ok; trailing comma included','block 4 (l block), variant 1 of 2','Printed reading wraps onto 2 lines: "ler..., ...ul, lor..., al... —" / "Z. B.:". Examples: clericus, procul, gloria, talis. Variant 1 is a crossed l with tail.')
a('pXXXII_06','ler..., ...ul, lor..., al... — Z. B.:',F,True,'ok (t-shaped)','block 4, variant 2 of 2','OCR garbage.')
a('pXXXIII_00','mar..., mer..., mor... — Z. B.:',F,True,'ok but messy (tail hook + m)','block 1 (top), variant 1 of 3','Reading wraps: "mar..., mer..., mor... —" / "Z. B.:". Examples martii, mortis, mercurii, merito. OCR gloss absent in index.')
a('pXXXIII_01','mar..., mer..., mor... — Z. B.:',F,True,'ok (m with curl above)','block 1, variant 2 of 3','OCR gloss absent in index.')
a('pXXXIII_02','nar..., ner..., nir... — Z. B.:',P,True,'ok but messy (crossed strokes + tail)','block 2 (n block), variant 1 of 3','Reading wraps. OCR only got ner... .')
a('pXXXIII_03','nar..., ner..., nir... — Z. B.:',F,True,'ok (n with curl above); comma included','block 2, variant 2 of 3','OCR "nur..." wrong; printed nar/ner/nir.')
a('pXXXIII_04','pro. — Z. B.:',T,True,'ok (p with crossing tail stroke)','block 3 (p block), variant 1 of 3','Printed "pro. — Z. B.:" (italic "pro."). Examples: procul, prout.')
a('pXXXIII_05','pro. — Z. B.:',T,True,'ok; stray tick left of sign (comma fragment) included','block 3, variant 2 of 3','')
a('pXXXIII_06','pro. — Z. B.:',T,True,'ok (p with hooked foot)','block 3, variant 3 of 3','')
a('pXXXIII_07','prae..., pri... — Z. B.:',P,False,'MARK OMITTED: print has a small curl/accent above the p; trace is a bare p','block 4 (last), single sign','OCR "prae..., pre..." is wrong at the end: printed "prae..., pri...". Examples praeparat, princeps, praesens praesentibus.')
a('pXXXIV_00','quod¹). — Z. B.:',P,True,'ok (q with crossed hooked tail)','block 1 (top)','Footnote 1: "Ausgenommen in der westgotischen Schrift (VIII. Jahrh.), wo sich dasselbe Zeichen fuer qui gebraucht findet." Examples quoddam, quodammodo. OCR "Quod) — Liebe" garbled after quod.')
a('pXXXIV_01','rar..., rer..., re... — Z.B.:',F,True,'ok (r with curl above; dot included)','block 2 (r block), variant 2 of 4','Four r variants in head row; this is the second. Examples rarius, quaerere, currere, regula, relevatur.')
a('pXXXIV_02','rar..., rer..., re... — Z.B.:',F,True,'ok (r with long tail)','block 2, variant 1 of 4','')
a('pXXXIV_03','sar.... ser..., sir..., sur... — Z. B.:',F,True,'ok (crossed s/f-like with tail)','block 3 (s block), single sign','Printed reading wraps; "sar...." has 4 dots as printed. Examples massarij, servus, absurdum.')
a('pXXXV_00','tar..., ter..., tre..., tri... — Z. B.:',P,True,'ok (t with long tail)','block 1 (top), variant 1 of 5','Five t variants. Reading wraps: "tar..., ter..., tre..., tri... —" / "Z. B.:". Examples cytara, terminum, terra, tres, tribus.')
a('pXXXV_01','tar..., ter..., tre..., tri... — Z. B.:',P,True,'ok; comma included','block 1, variant 2 of 5','')
a('pXXXV_02','tar..., ter..., tre..., tri... — Z. B.:',F,True,'ok (t with curl above)','block 1, variant 3 of 5','OCR garbage.')
a('pXXXV_03','tar..., ter..., tre..., tri... — Z. B.:',T,True,'ok (t with curl above); leading comma included','block 1, variant 4 of 5','')
a('pXXXV_04','ver..., vir... — Z. B.:',T,True,'ok (long-tailed u)','block 3 (u/v block), variant 1 of 5','Examples caveret, virgo, overo (ovvero), conversatio, virtu.')
a('pXXXV_05','ver..., vir... — Z. B.:',T,True,'ok; comma included','block 3, variant 2 of 5','')
a('pXXXV_06','ver..., vir... — Z. B.:',T,False,'MARK OMITTED: print has a small tick above this u; trace is bare u (plus comma)','block 3, variant 3 of 5','')
a('pXXXV_08','xer... Z. B.:',F,False,'MARK OMITTED: print has a curl above the x; trace is a bare X','block 4 (last, x block), variant 1 of 2','OCR "ger..." is wrong: printed "xer... Z. B.:" (no dash before Z. B.). Example exercere. Footnote 1 on this page concerns "tituli" (XV. Jahrhundert), not these signs.')
a('pXXXV_09','xer... Z. B.:',F,False,'MARK OMITTED: print has a small tick above the x; trace lacks it','block 4, variant 2 of 2','Same OCR error (ger vs xer).')
items=[]
for iid,(g,o,t,tn,pos,note) in R.items():
    assert iid in idx,iid
    it=idx[iid]; rn=iid[1:].split('_')[0]
    items.append({"id":it['id'],"page_roman":rn,"archive_page_n":PN[rn],"column":"single list: sign column at left, reading to the right of '='","position":pos,
      "printed_gloss":g,"gloss_verified":True,"ocr_gloss":it['meaning'],"ocr_gloss_was_correct":{'true':True,'partly':'partly','false':False}[o],
      "date_printed":("VIII. Jahrh. (footnote 1: in Visigothic script the same sign stands for 'qui')" if iid=='pXXXIV_00' else None),
      "trace_ok":t,"trace_note":tn,"note":note})
assert set(R)==set(idx), set(idx)-set(R)
out={"method":"Downloaded archive.org page images n31,n32,n36-n40 (https://archive.org/download/lexiconabbreviat00capp/page/nNN_w1600.jpg, 1734x3077 px, same files and pixel space as the builder script scripts45/450_build_refsets.py and crop_box_px). For each of the 52 signs cut the crop_box (+15px margin), rendered the repo SVG trace with ImageMagick, and viewed sign crop + trace + the printed text line to the right (contact sheets in cappelli_sheets/<id>.png), plus full-page strips for context, examples and footnotes. printed_gloss transcribed from the page image (Cappelli prints the general reading in italics on pp. XXXI-XXXV followed by 'Z. B.:' = zum Beispiel and example words; example-word glosses are not recorded unless the item is the example). All 52 glosses were read clearly and associated by row. Variants printed as 'sign, sign = reading' share one reading. 'trace_ok' = traced shape matches the main sign INCLUDING its printed superscript marks (bar, tilde, curl, tick); it is false where a mark was cut off by the crop box. Commas between variants are page punctuation, not part of the sign. No per-sign dates are printed on these pages; only one date-bearing footnote touches an item (XXXIV_00, VIII. Jahrh.).",
 "edition":"Adriano Cappelli, Lexicon abbreviaturarum: Woerterbuch lateinischer und italienischer Abkuerzungen (German edition), Leipzig: J. J. Weber, 1901; Internet Archive item lexiconabbreviat00capp; introduction pp. XXVI-XXXV (page images n31,n32,n36,n37,n38,n39,n40).",
 "items":items}
json.dump(out,open('cappelli_verify.json','w'),indent=1,ensure_ascii=False)
from collections import Counter
print(len(items),Counter(str(i['ocr_gloss_was_correct']) for i in items),Counter(i['trace_ok'] for i in items))
