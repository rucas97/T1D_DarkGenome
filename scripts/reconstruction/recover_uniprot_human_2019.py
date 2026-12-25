#!/usr/bin/env python3
"""Recover archived human Swiss-Prot sequences near the database date in MassIVE MZID."""
import argparse, gzip, hashlib, json, re, urllib.request
from pathlib import Path

RELEASES = ["2019_03", "2019_02", "2019_04"]
MIRRORS = [
    "https://ftp.uniprot.org/pub/databases/uniprot/previous_releases",
    "https://ftp.ebi.ac.uk/pub/databases/uniprot/previous_releases",
]
CANONICAL = [
    "knowledgebase/complete/uniprot_sprot.fasta.gz",
    "knowledgebase/complete/uniprot_sprot.dat.gz",
    "knowledgebase/taxonomic_divisions/uniprot_sprot_human.dat.gz",
]
VAR_SPLIC = [
    "knowledgebase/complete/uniprot_sprot_varsplic.fasta.gz",
    "knowledgebase/complete/uniprot_sprot_varsplic.fasta",
]
TARGET_COUNT = 42484

def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"SIMALR-database-provenance/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"ok":True,"status":r.status,"length":r.headers.get("Content-Length"),"url":r.geturl()}
    except Exception as e:
        return {"ok":False,"error":f"{type(e).__name__}: {e}","url":url}

def download(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    h=hashlib.sha256(); n=0
    req=urllib.request.Request(url,headers={"User-Agent":"SIMALR-database-provenance/1.0"})
    with urllib.request.urlopen(req,timeout=240) as r, path.open("wb") as out:
        final=r.geturl()
        while True:
            b=r.read(1024*1024)
            if not b: break
            out.write(b); h.update(b); n+=len(b)
    return {"url":final,"bytes":n,"sha256":h.hexdigest()}

def get_index(url):
    req = urllib.request.Request(url, headers={"User-Agent":"SIMALR-database-provenance/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body=r.read(2_000_000).decode("utf-8","replace")
        links=re.findall(r'href="([^"]+)"',body,re.I)
        return {"ok":True,"url":url,"links":links[:300],"snippet":body[:6000]}
    except Exception as e:
        return {"ok":False,"url":url,"error":f"{type(e).__name__}: {e}"}

def text_open(path):
    return gzip.open(path,"rt",encoding="utf-8",errors="replace") if path.suffix==".gz" else path.open("r",encoding="utf-8",errors="replace")

def parse_fasta(path):
    out=[]; header=None; chunks=[]
    with text_open(path) as f:
        for line in f:
            line=line.rstrip()
            if line.startswith(">"):
                if header and ("OX=9606" in header or "Homo sapiens" in header or "_HUMAN" in header):
                    seq="".join(chunks).upper()
                    if seq: out.append((header,seq))
                header=line; chunks=[]
            elif header:
                chunks.append(line.strip())
        if header and ("OX=9606" in header or "Homo sapiens" in header or "_HUMAN" in header):
            seq="".join(chunks).upper()
            if seq: out.append((header,seq))
    return out

def parse_dat(path):
    out=[]; header=None; seq=[]; accessions=[]; entry=""; desc=""; human=False
    with text_open(path) as f:
        for line in f:
            if line.startswith("ID   "): entry=line[5:].split()[0]
            elif line.startswith("AC   "): accessions.extend(x.strip().rstrip(";") for x in line[5:].split(";") if x.strip())
            elif line.startswith("DE   RecName: Full=") and not desc: desc=line.split("DE   RecName: Full=",1)[1].strip().rstrip(";")
            elif line.startswith("OS   ") and "Homo sapiens" in line: human=True
            elif line.startswith("OX   ") and "9606" in line: human=True
            elif line.startswith("SQ   "):
                acc=accessions[0] if accessions else entry
                header=f">sp|{acc}|{entry} {desc} OS=Homo sapiens OX=9606"; seq=[]
            elif header and line[:5].strip()=="": seq.append("".join(line.split()))
            elif line.startswith("//") and header:
                s="".join(seq).upper()
                if human and s: out.append((header,s))
                header=None; seq=[]; accessions=[]; entry=""; desc=""; human=False
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--outdir",type=Path,required=True); a=p.parse_args()
    a.outdir.mkdir(parents=True,exist_ok=True)
    report={"target_sequence_count_from_mzid":TARGET_COUNT,"attempts":[],"directory_indexes":[],"release_metalinks":[],"status":"unresolved"}
    selected=None
    for rel in RELEASES:
        for mirror in MIRRORS:
            base=f"{mirror}/release-{rel}"; can=None; var=None
            for suffix in ("/", "/knowledgebase/", "/knowledgebase/complete/", "/knowledgebase/taxonomic_divisions/"):
                report["directory_indexes"].append(get_index(base + suffix))
            report["release_metalinks"].append({"release":rel,"mirror":mirror,**get_index(base + "/RELEASE.metalink")})
            for path in CANONICAL:
                q=head(f"{base}/{path}")
                if q["ok"]: can=(path,q); break
            for path in VAR_SPLIC:
                q=head(f"{base}/{path}")
                if q["ok"]: var=(path,q); break
            report["attempts"].append({"release":rel,"mirror":mirror,"canonical":can,"varsplic":var})
            if can and var: selected=(rel,base,can[0],var[0]); break
        if selected: break
    if not selected:
        report["reason"]="No archived canonical Swiss-Prot plus varsplic files found at tested paths."
    else:
        rel,base,can_rel,var_rel=selected
        can_path=a.outdir/Path(can_rel).name; var_path=a.outdir/Path(var_rel).name
        report["release_candidate"]=rel
        try:
            report["canonical_download"]=download(f"{base}/{can_rel}",can_path)
            report["varsplic_download"]=download(f"{base}/{var_rel}",var_path)
            canonical=parse_dat(can_path) if can_path.name.endswith(".dat.gz") else parse_fasta(can_path)
            isoforms=parse_fasta(var_path)
            combined=canonical+isoforms
            fasta=a.outdir/f"SwissProt_Human_{rel}_canonical_plus_isoforms.fasta"
            with fasta.open("w",encoding="utf-8") as out:
                for h,s in combined:
                    out.write(h+"\n")
                    for i in range(0,len(s),60): out.write(s[i:i+60]+"\n")
            report.update({"canonical_human_records":len(canonical),"human_varsplic_records":len(isoforms),
                "combined_sequence_records":len(combined),"matches_mzid_database_sequence_count":len(combined)==TARGET_COUNT,
                "fasta_path":str(fasta),"fasta_sha256":hashlib.sha256(fasta.read_bytes()).hexdigest(),"status":"recovered"})
        except Exception as e:
            report["status"]="download_or_parse_failed"; report["error"]=f"{type(e).__name__}: {e}"
    (a.outdir/"uniprot_human_2019_database_recovery.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:report.get(k) for k in ("status","release_candidate","canonical_human_records","human_varsplic_records","combined_sequence_records","matches_mzid_database_sequence_count","reason","error")},indent=2))

if __name__=="__main__":
    main()
