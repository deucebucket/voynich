"""us group: Princeton catalog (official Blacklight JSON) -> manuscripts with start date 1330-1460 in Special Collections."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library" / "_cache" / "us_princeton.jsonl"
OUT.parent.mkdir(parents=True, exist_ok=True)
B = ("https://catalog.princeton.edu/catalog.json?per_page=100&q=&f[format][]=Manuscript"
     "&range[pub_date_start_sort][begin]=1330&range[pub_date_start_sort][end]=1460&f[location][]=Special%20Collections&sort=pub_date_start_sort%20asc&page=")
page = 1
with open(OUT, "w") as f:
    while True:
        d = liblib.get_json(B + str(page))
        for x in d["data"]:
            f.write(json.dumps(x) + "\n")
        print(page, d["meta"]["pages"]["total_pages"], flush=True)
        if not d["meta"]["pages"].get("next_page"):
            break
        page += 1
