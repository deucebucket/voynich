import json,re,collections,sys,pathlib
C=pathlib.Path(__file__).resolve().parent.parent/"data_library/_cache"
def parse_desc(d):
    m=re.match(r"Manuscript metadata collected by Digital Scriptorium from (.*?) \((.*)\)\s*$",d)
    if not m: return None,None,None,None
    inst=m.group(1); inner=m.group(2)
    url=re.search(r"(https?://\S+)$",inner); url=url.group(1) if url else ""
    rest=inner[:len(inner)-len(url)].rstrip(", ") if url else inner
    parts=[p.strip() for p in rest.split(",")]
    return inst,parts[0] if parts else "",", ".join(parts[1:]),url
def years(s):
    ys=[int(y) for y in re.findall(r"(?<!\d)(1[0-6]\d\d)(?!\d)",s)]
    return (min(ys),max(ys)) if ys else None
if __name__=="__main__":
    c=collections.Counter(); n=0; tot=0
    for l in open(C/"us_ds_records.jsonl"):
        r=json.loads(l); tot+=1
        inst,bib,shelf,url=parse_desc(r["desc"])
        da=" | ".join(r["dateasrec"]); y=years(da)
        c[inst]+=1
        if y and y[1]>=1350 and y[0]<=1450 and y[1]-y[0]<=100:
            n+=1; c["IN:"+str(inst)]+=1
    print(tot,n)
    for k,v in c.most_common(80): print(v,k)
