#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 161 (Proposal T): fetch the external control data.  Raw data -> data161/raw/ (git-ignored).

Rebuild:  python3 scripts161/1610_fetch_controls.py      (network; about 1-2 minutes)
Then the T&S jar is run by scripts161/1611_proposal_t.py (needs java >= 8 on PATH).

Sources (all read/fetched 2026-11-26; see data161/raw/manifest_161.json for URLs, byte sizes and sha256):

1. Timm & Schinner SelfCitationTextgenerator (Arm 1)
   https://github.com/TorstenTimm/SelfCitationTextgenerator  (MIT licence; Zenodo DOI 10.5281/zenodo.2531632)
   pinned commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7 (2019-11-29).  We run the SHIPPED
   executable/text-generator.jar unmodified.  scripts161/TSHarness.java only calls the public
   constructor and reads three private lists by reflection afterwards (paragraph flags); it draws
   no random numbers.
2. DALME Florentine Wards inventories, Magistrato dei pupilli avanti il Principato 4 (Arm 2a), as
   transcribed on FromThePage (Fordham) in the DALME orbit, IIIF collection
   https://www.fromthepage.com/iiif/collection/florentine-inventories-dalme , per-work
   "Verbatim Plaintext" export (line-preserving).  No licence is stated on FromThePage for these
   works; used for derived statistics only, raw text not redistributed (git-ignored).
   Excluded by rule: manifest 25000142 (Livi 1907, a printed book, rights InC).
3. DALME Historical Pharmacopeias (Arm 2a), the 13 records securely dated before 1450 listed in the
   deep-research note Prompt19_dalme_bulk_nal1351.md (private research notes).
   Record pages https://dalme.org/collections/historical-pharmacopeias/records/<uuid>/ embed the
   folio list; each folio transcription (TEI subset, manuscript lines as newlines) is read from the
   site's own data endpoint https://data.dalme.org/transcriptions/<id>/ .  Licence (DALME Open Access
   page): data "made available ... through our website interface under the Open Data Commons
   Attribution License v1.0" (third-party rights excepted).  Attribution: Smail, D.L., Pizzorno, G.H.
   & Morreale, L. eds., The Documentary Archaeology of Late Medieval Europe, https://dalme.org .
4. DBNL Antidotarium Nicolai, ed. W.S. van den Berg (Leiden: Brill, 1917): Latin text of the 1471
   editio princeps facing a Middle Dutch translation (Arm 2b).  DBNL TEI XML
   https://www.dbnl.org/nieuws/xml.php?id=_ant004wsva01 (title page _ant004anti01).  DBNL marks it
   "Mogelijk auteursrechtelijk beschermd"; DBNL terms of use apply; derived statistics only, raw
   XML git-ignored.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import time
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data161" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "voynich-research-round161/1.0 (statistical research; contact via github the project's working repository)"}
TS_URL = "https://github.com/TorstenTimm/SelfCitationTextgenerator"
TS_COMMIT = "a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7"
FTP_COLL = "https://www.fromthepage.com/iiif/collection/florentine-inventories-dalme"
FTP_EXCLUDE = {"25000142"}
HP_RECORDS = {  # Prompt19 table: DALME Historical Pharmacopeias, securely pre-1450
    "6ee32bb8-9bff-4340-8bb0-1ba200a3dca7": "Dondinus spetiarius, Genoa 1259",
    "acafc0c9-1dd6-4136-b1b3-57ee32fd8d2b": "Ricardus Jullani, Marseille 1297",
    "67225aa5-db38-476c-b6cc-5b5d414a5c51": "Francesc de Camp, Barcelona 1353",
    "c524bf1c-a2dc-4071-938b-3a7a8968d8d3": "Francescho di Pagolo, Florence 1383",
    "c9873d0f-78f8-4a80-8894-429b10c0e7c4": "Deo di Vanni, Florence 1386",
    "d92ab61d-68ee-4ced-8b06-0e3863c7b805": "Rixendis Cambale, Marseille 1410",
    "7d9b6e85-7afb-471f-b20f-347d921ff5b2": "John Hexham, London 1415",
    "2bf958fd-d88f-4110-b195-f7cd1b22e140": "Anthonius Boneti, Marseille 1421",
    "f6d7deac-b2f9-40eb-930f-e8a241270978": "Bartholomeus de Brachio, Marseille 1421",
    "ac87c10d-8b6c-4453-ada0-ca428233393c": "Lionardo di Nicchola Falorni, Florence 1425",
    "df72f143-dba4-4037-822a-66dfb7dafa3a": "shop of Gabriellus Maurelli, Marseille 1428",
    "888f8234-0147-4363-abff-b2156a55f8a5": "shop of Johannes Cambarelli, Marseille 1432",
    "3a666f34-d710-4b08-a3cf-662aa70ecb69": "Johannes Forcalquerii, Aix-en-Provence 1442",
}
DBNL_XML = "https://www.dbnl.org/nieuws/xml.php?id=_ant004wsva01"


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(2 + 2 * k)


def save(name, data, man, url, note=""):
    p = RAW / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    man.append({"file": name, "url": url, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "note": note})


def main():
    man = []
    # 1. Timm & Schinner repository at the pinned commit
    repo = RAW / "SelfCitationTextgenerator"
    if not repo.exists():
        subprocess.run(["git", "clone", "-q", TS_URL, str(repo)], check=True, timeout=300)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", TS_COMMIT], check=True)
    for rel in ("executable/text-generator.jar", "executable/conf.properties", "executable/generate/generated_text.txt", "LICENSE"):
        b = (repo / rel).read_bytes()
        man.append({"file": f"SelfCitationTextgenerator/{rel}", "url": f"{TS_URL}/blob/{TS_COMMIT}/{rel}",
                    "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "note": "MIT licence"})
    # 2. FromThePage Florentine inventories (verbatim plaintext per work)
    coll = json.loads(get(FTP_COLL))
    save("ftp/collection.json", json.dumps(coll, indent=1).encode(), man, FTP_COLL)
    for m in coll["manifests"]:
        mid = m["@id"].rstrip("/").split("/")[-2]
        if mid in FTP_EXCLUDE:
            continue
        mani = json.loads(get(m["@id"]))
        url = next(s["@id"] for s in mani.get("seeAlso", []) if s.get("label") == "Verbatim Plaintext"
                   and "/export/plaintext/verbatim" in s["@id"] and f"/{mid}/" in s["@id"])
        save(f"ftp/{mid}_verbatim.txt", get(url), man, url, m.get("label", ""))
        save(f"ftp/{mid}_manifest.json", json.dumps(mani).encode(), man, m["@id"])
        time.sleep(1)
    # 3. DALME Historical Pharmacopeias, pre-1450
    for uuid, label in HP_RECORDS.items():
        rurl = f"https://dalme.org/collections/historical-pharmacopeias/records/{uuid}/"
        h = get(rurl).decode("utf8", "replace")
        mm = re.search(r'"folios": (\[.*?\])', h)
        folios = json.loads(mm.group(1)) if mm else []
        meta = {}
        for k in ("Date", "Locale", "Language(s)", "Archival location"):
            i = h.find(">" + k + ":")
            if i >= 0:
                meta[k] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h[i + 1:i + 400])).strip()[:200]
        out = {"uuid": uuid, "label": label, "record_url": rurl, "meta": meta, "folios": []}
        for f in folios:
            tr = None
            if f.get("transcriptionId"):
                turl = f"https://data.dalme.org/transcriptions/{f['transcriptionId']}/"
                try:
                    tr = json.loads(get(turl)).get("transcription")
                except Exception as e:  # noqa: BLE001
                    tr = None
                    out.setdefault("errors", []).append(f"{turl}: {e}")
                time.sleep(0.3)
            out["folios"].append({"pageName": f.get("pageName"), "pageOrder": f.get("pageOrder"),
                                  "transcriptionId": f.get("transcriptionId"), "tei": tr})
        save(f"dalme_hp/{uuid}.json", json.dumps(out, ensure_ascii=False, indent=1).encode(), man, rurl, label)
        print(f"  DALME {label}: {len(folios)} folios, {sum(1 for x in out['folios'] if x['tei'])} transcribed", flush=True)
    # 4. DBNL Antidotarium Nicolai
    save("dbnl/_ant004wsva01.xml", get(DBNL_XML), man, DBNL_XML, "van den Berg 1917")
    (RAW / "manifest_161.json").write_text(json.dumps({"fetched": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
                                                       "ts_commit": TS_COMMIT, "files": man}, indent=1))
    print(f"fetched {len(man)} files into {RAW}")


if __name__ == "__main__":
    main()
