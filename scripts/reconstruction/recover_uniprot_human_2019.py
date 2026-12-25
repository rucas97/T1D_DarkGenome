#!/usr/bin/env python3
"""Recover the archived human Swiss-Prot search database used in the MassIVE MZID files.

The MZID metadata names SwissProt_Human_20190409_v31.fasta and records
42,484 database sequences. This script probes nearby archived UniProt releases,
downloads only the human Swiss-Prot DAT file and human-filterable varsplic FASTA,
and reports whether their combined sequence count reproduces 42,484.
"""
import argparse
import gzip
import hashlib
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

RELEASES = ["2019_03", "2019_02", "2019_04"]
MIRRORS = [
    "https://ftp.uniprot.org/pub/databases/uniprot/previous_releases",
    "https://ftp.ebi.ac.uk/pub/databases/uniprot/previous_releases",
]
HUMAN_DAT = "knowledgebase/taxonomic_divisions/uniprot_sprot_human.dat.gz"
VAR_SPLIC = [
    "knowledgebase/complete/uniprot_sprot_varsplic.fasta.gz",
    "knowledgebase/complete/uniprot_sprot_varsplic.fasta",
]
TARGET_COUNT = 42484


def head(url: str) -> dict:
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "SIMALR-database-provenance/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return {"ok": True, "status": response.status, "length": response.headers.get("Content-Length"), "url": response.geturl()}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "url": url}


def download(url: str, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    total = 0
    request = urllib.request.Request(url, headers={"User-Agent": "SIMALR-database-provenance/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response, path.open("wb") as out:
        final_url = response.geturl()
        while True:
            block = response.read(1024 * 1024)
            if not block:
                break
            out.write(block)
            digest.update(block)
            total += len(block)
    return {"url": final_url, "bytes": total, "sha256": digest.hexdigest()}


def parse_human_dat(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    sequences = []
    header = None
    seq_parts = []
    accessions = []
    entry_name = ""
    description = ""
    with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith("ID   "):
                entry_name = line[5:].split()[0]
            elif line.startswith("AC   "):
                accessions.extend(x.strip().rstrip(";") for x in line[5:].split(";") if x.strip())
            elif line.startswith("DE   RecName: Full=") and not description:
                description = line.split("DE   RecName: Full=", 1)[1].strip().rstrip(";")
            elif line.startswith("SQ   "):
                accession = accessions[0] if accessions else entry_name
                header = f">sp|{accession}|{entry_name} {description} OS=Homo sapiens OX=9606"
                seq_parts = []
            elif header and line[:5].strip() == "":
                seq_parts.append("".join(line.split()))
            elif line.startswith("//") and header:
                seq = "".join(seq_parts).replace(" ", "").upper()
                if seq:
                    sequences.append((header, seq))
                header = None
                seq_parts = []
                accessions = []
                entry_name = ""
                description = ""
    return sequences


def parse_varsplic(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    sequences = []
    header = None
    seq_parts = []
    keep = False
    with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.rstrip()
            if line.startswith(">"):
                if header and keep:
                    sequences.append((header, "".join(seq_parts).upper()))
                header = line
                seq_parts = []
                keep = ("_HUMAN" in line or "OS=Homo sapiens" in line or "OX=9606" in line)
            elif header:
                seq_parts.append(line.strip())
        if header and keep:
            sequences.append((header, "".join(seq_parts).upper()))
    return sequences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    report = {"target_sequence_count_from_mzid": TARGET_COUNT, "attempts": [], "status": "unresolved"}

    selected = None
    for release in RELEASES:
        for mirror in MIRRORS:
            base = f"{mirror}/release-{release}"
            dat_url = f"{base}/{HUMAN_DAT}"
            dat_check = head(dat_url)
            var_url = None
            var_check = None
            for relpath in VAR_SPLIC:
                check = head(f"{base}/{relpath}")
                if check["ok"]:
                    var_url, var_check = f"{base}/{relpath}", check
                    break
            report["attempts"].append({"release": release, "mirror": mirror, "human_dat": dat_check, "varsplic": var_check})
            if dat_check["ok"] and var_url:
                selected = (release, dat_url, var_url)
                break
        if selected:
            break

    if not selected:
        report["reason"] = "No matching archived human DAT + Swiss-Prot varsplic files found at the tested release paths."
    else:
        release, dat_url, var_url = selected
        dat_path = args.outdir / "uniprot_sprot_human.dat.gz"
        var_path = args.outdir / Path(var_url).name
        report["release_candidate"] = release
        try:
            report["human_dat_download"] = download(dat_url, dat_path)
            report["varsplic_download"] = download(var_url, var_path)
            canonical = parse_human_dat(dat_path)
            isoforms = parse_varsplic(var_path)
            combined = canonical + isoforms
            fasta_path = args.outdir / f"SwissProt_Human_{release}_canonical_plus_isoforms.fasta"
            with fasta_path.open("w", encoding="utf-8") as out:
                for h, seq in combined:
                    out.write(h + "\n")
                    for i in range(0, len(seq), 60):
                        out.write(seq[i:i+60] + "\n")
            report.update({
                "canonical_human_records": len(canonical),
                "human_varsplic_records": len(isoforms),
                "combined_sequence_records": len(combined),
                "matches_mzid_database_sequence_count": len(combined) == TARGET_COUNT,
                "fasta_path": str(fasta_path),
                "fasta_sha256": hashlib.sha256(fasta_path.read_bytes()).hexdigest(),
                "status": "recovered",
            })
        except Exception as exc:
            report["status"] = "download_or_parse_failed"
            report["error"] = f"{type(exc).__name__}: {exc}"

    (args.outdir / "uniprot_human_2019_database_recovery.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("status", "release_candidate", "canonical_human_records", "human_varsplic_records", "combined_sequence_records", "matches_mzid_database_sequence_count", "reason", "error")}, indent=2))


if __name__ == "__main__":
    main()
