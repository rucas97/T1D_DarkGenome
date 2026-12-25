#!/usr/bin/env python3
"""Build provenance-preserving 8-15 aa peptide windows from ORF catalogue TSV."""
import argparse
import csv
from pathlib import Path


def build_windows(rows, min_len=8, max_len=15):
    out = []
    for row in rows:
        peptide = row["peptide_aa"].strip().upper()
        for length in range(min_len, max_len + 1):
            for offset in range(0, len(peptide) - length + 1):
                out.append({
                    "transcript_id": row["transcript_id"], "gene": row.get("gene", ""),
                    "orf_start_nt": row["start_nt"], "orf_end_nt_inclusive": row["end_nt_inclusive"],
                    "orf_frame": row["frame"], "orf_peptide": peptide, "peptide_length": length,
                    "peptide_start_aa": offset + 1, "peptide_end_aa": offset + length,
                    "peptide": peptide[offset:offset + length],
                })
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--orfs", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--min-length", type=int, default=8)
    p.add_argument("--max-length", type=int, default=15)
    a = p.parse_args()
    if a.min_length < 1 or a.max_length < a.min_length:
        p.error("Invalid peptide length interval")
    with a.orfs.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    windows = build_windows(rows, a.min_length, a.max_length)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["transcript_id","gene","orf_start_nt","orf_end_nt_inclusive","orf_frame",
              "orf_peptide","peptide_length","peptide_start_aa","peptide_end_aa","peptide"]
    with a.output.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(windows)
    print(f"Wrote {len(windows)} peptide windows")


if __name__ == "__main__":
    main()
