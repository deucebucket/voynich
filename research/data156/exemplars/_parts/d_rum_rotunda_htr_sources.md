# d_rum_rotunda, HTR collector (suffix htr): sources tried

## Used (105 verified rows, 22 charters, all dated 1350-1450)
- Koenigsfelden charters, Zenodo 5179361 (CC BY 4.0, Staatsarchiv Aargau charters U.17). ok.
  - Rum located from PAGE-XML (u17_pageXML.zip, 21 MB, fetched whole) lines containing U+A75D; each line's TextLine `custom` attribute and text offset give the character position; x estimated by baseline arc length (crop 9 character widths, shifted +1 character).
  - Dates: all_teis.zip (19 MB, fetched whole), TEI `origDate when=` per charter (each charter is a separate document and hand). Only charters with a day-exact date 1350-1450 were used.
  - Images: digitized_documents.zip (21 GB) was never downloaded whole. Central directory read by HTTP range (last 300 KB, zip64), then one JPEG member (about 5 MB) per charter by HTTP range from Zenodo (supports Range, polite 1 s pause, generic UA). 26 JPEGs read.
  - Region URL in manifest.csv = `https://zenodo.org/records/5179361/files/digitized_documents.zip?download=1#xywh=x,y,w,h` in full-resolution pixels of the member named in verified_note (Digitalisate_JPG/U-17_XXXX_r.jpg).
  - Per document (verified rows): U.17/0232 3, 0234 5, 0305 7, 0321 8, 0324 3, 0339 6, 0354a 1, 0359 1, 0360 2, 0397 1, 0410 3, 0412 4, 0437a 2, 0452 6, 0504 5, 0515 10, 0546a 7, 0569 2, 0577 10, 0581/03 4, 0608 5, 0616 10.
  - Caveat: U.17/0354a, 0359, 0360, 0361 share the date 1370-12-27 (related sealing documents; possibly one scribe or office); counted as separate documents because the dataset gives each its own record. Crops looked at and dropped: 0361, 0377, 0469, 0646 (sign not clearly visible or misaligned), and many mis-centred tiles in other charters (sign cut at tile edge).
  - Not used: U.17/0970c ("Um 1450") and 0970d ("Um 1400") (approximate dates); 0233, 0269, 0296, 0328, 0356, 0390, 0459, 0511 (dated 1350-1450 with rum lines but the image is not in the digitised zip); 0618_02, 0625, 0647_02 (rum lines but no TEI date matched); AA_0428/AA_0429 copybook pages (dates per copied document, not per page, and no images in the zip).

## Examined, not used (leads)
- CREMMA-Medieval-LAT (426 rum lines, U+A775): ALTO text only; images are local file names in the GitHub repo, no dates in the line index. Next step: read the repo per-manuscript metadata for dates, fetch single page images from GitHub raw.
- HTRomance Latin (411 lines), Paris Bible (98 lines, BnF Latin 14232 etc., 13th c. so out of window), Klosterneuburg Cod. 48 (30 lines), Augustinian canonesses Inzigkofen (5 lines, Ms. germ. oct. 842 / fol. 1045), CIHAM Liber (64), TranscriboQuest 2024/2025 Latin (e-codices Basel UB A VII 3 etc.): not reached; dates need to come from each repo's metadata.
- Castilian late medieval, ENHG sets, TRIDIS, CATMuS, SCTA: transcriptions in the index mark r rotunda (U+A75B) not rum, or have no per-page dates; not used.
- Monasterium.net blocked (robots, 401); not touched.
