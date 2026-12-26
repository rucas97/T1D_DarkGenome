#!/usr/bin/env python3
"""Reconstruct GENCODE transcript cDNAs from pinned GTF exons and hg38 sequence.

UCSC sequence endpoint coordinates are 0-based, half-open. GTF coordinates are
1-based, closed. For minus-strand transcripts, exons are concatenated in
descending genomic coordinate order and reverse-complemented individually.
"""
import argparse
import csv
import re
import urllib.parse
import urllib.request
from pathlib import Path

COMP = str.maketrans("ACGTNacgtn", "TGCANtgcan")


def parse_attrs(text):
    return dict((k, v) for k, v in re.findall(r'([\w.]+) "([^"]*)"', text))


def parse_gtf(path, gene_id):
    transcripts = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 9 or fields[2] != "exon":
                continue
            attrs = parse_attrs(fields[8])
            if attrs.get("gene_id", "").split(".")[0] != gene_id:
                continue
            tid = attrs["transcript_id"]
            item = transcripts.setdefault(tid, {
                "transcript_id": tid, "gene_id": gene_id,
                "gene_name": attrs.get("gene_name", ""),
                "transcript_name": attrs.get("transcript_name", ""),
                "chrom": fields[0], "strand": fields[6], "exons": []
            })
            item["exons"].append((int(fields[3]), int(fields[4])))
    return transcripts


def fetch_region(chrom, start0, end0):
    query = urllib.parse.urlencode({
        "genome": "hg38", "chrom": chrom, "start": start0, "end": end0
    })
    url = "https://api.genome.ucsc.edu/getData/sequence?" + query
    req = urllib.request.Request(url, headers={"User-Agent": "SIMALR-reconstruction/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        import json
        payload = json.load(response)
    seq = payload.get("dna", "").upper()
    if len(seq) != end0 - start0:
        raise RuntimeError(f"UCSC returned {len(seq)} bases; expected {end0-start0}")
    return seq


def reconstruct(transcripts, chrom_seq, region_start0):
    out = []
    for tid, tx in sorted(transcripts.items()):
        pieces = []
        exons = sorted(tx["exons"], reverse=(tx["strand"] == "-"))
        for start1, end1 in exons:
            lo = start1 - 1 - region_start0
            hi = end1 - region_start0
            piece = chrom_seq[lo:hi]
            if len(piece) != end1 - start1 + 1:
                raise RuntimeError(f"Exon extraction length mismatch: {tid} {start1}-{end1}")
            if tx["strand"] == "-":
                piece = piece.translate(COMP)[::-1]
            pieces.append(piece)
        sequence = "".join(pieces)
        header = (f"{tid} gene={tx['gene_id']} gene_name={tx['gene_name']} "
                  f"transcript_name={tx['transcript_name']} strand={tx['strand']} "
                  f"exon_count={len(exons)}")
        out.append((header, sequence, tx))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gtf", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--gene-id", default="ENSG00000226004")
    a = p.parse_args()
    txs = parse_gtf(a.gtf, a.gene_id)
    if not txs:
        raise RuntimeError("No SIMALR transcript exons found in GTF")
    chroms = {x["chrom"] for x in txs.values()}
    strands = {x["strand"] for x in txs.values()}
    if len(chroms) != 1 or strands != {"-"}:
        raise RuntimeError(f"Unexpected locus metadata: chroms={chroms}, strands={strands}")
    start0 = min(s for x in txs.values() for s, e in x["exons"]) - 1
    end0 = max(e for x in txs.values() for s, e in x["exons"])
    chrom = next(iter(chroms))
    genomic = fetch_region(chrom, start0, end0)
    records = reconstruct(txs, genomic, start0)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8") as out:
        for header, seq, _ in records:
            out.write(f">{header}\n")
            for i in range(0, len(seq), 60):
                out.write(seq[i:i+60] + "\n")
    manifest = a.manifest
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t")
        w.writerow(["transcript_id","transcript_name","strand","exon_count","length_nt"])
        for _, seq, tx in records:
            w.writerow([tx["transcript_id"],tx["transcript_name"],tx["strand"],len(tx["exons"]),len(seq)])
    print(f"Reconstructed {len(records)} GENCODE transcript(s) from {chrom}:{start0}-{end0} (hg38)")
    for _, seq, tx in records:
        print(f"{tx['transcript_id']} {tx['transcript_name']}: {len(seq)} nt")


if __name__ == "__main__":
    main()
