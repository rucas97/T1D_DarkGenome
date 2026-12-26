#!/usr/bin/env python3
"""Enumerate complete, transcript-sense ATG-to-stop ORFs from a FASTA file.

Coordinates are 1-based inclusive nucleotide coordinates on the supplied
transcript-oriented sequence. The stop codon is excluded from peptide_aa but
included in end_nt_inclusive. No reverse-complement ORFs are generated.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

CODON_TABLE = {
    "TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L",
    "ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V",
    "TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P",
    "ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A",
    "TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q",
    "AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E",
    "TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R",
    "AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G",
}
STOP = {"TAA", "TAG", "TGA"}


def read_fasta(path: Path):
    name = None
    chunks = []
    with path.open(encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                if name is not None:
                    yield name, "".join(chunks).upper().replace("U", "T")
                name, chunks = line[1:], []
            else:
                if name is None:
                    raise ValueError("FASTA sequence encountered before first header")
                chunks.append("".join(line.split()))
    if name is not None:
        yield name, "".join(chunks).upper().replace("U", "T")


def enumerate_orfs(sequence: str, min_aa: int = 8):
    """Yield every ATG-started ORF ending at the first in-frame stop.

    Nested starts are retained: each ATG before the same stop defines a
    separate candidate. Ambiguous/non-ACGT codons are not translated.
    """
    seq = sequence.upper().replace("U", "T")
    for frame in range(3):
        starts = []
        for pos in range(frame, len(seq) - 2, 3):
            codon = seq[pos:pos + 3]
            if codon not in CODON_TABLE:
                starts = []
                continue
            if codon == "ATG":
                starts.append(pos)
            if codon in STOP:
                for start in starts:
                    peptide_codons = [
                        seq[i:i + 3] for i in range(start, pos, 3)
                    ]
                    peptide = "".join(CODON_TABLE[c] for c in peptide_codons)
                    if len(peptide) >= min_aa:
                        yield {
                            "start_nt": start + 1,
                            "end_nt_inclusive": pos + 3,
                            "frame": frame + 1,
                            "length_aa": len(peptide),
                            "peptide_aa": peptide,
                            "has_terminal_stop": True,
                        }
                starts = []


def run(input_fasta: Path, output_tsv: Path, min_aa: int):
    rows = []
    for header, seq in read_fasta(input_fasta):
        transcript_id = header.split()[0]
        gene = ""
        for token in header.split():
            if token.startswith("gene="):
                gene = token.split("=", 1)[1]
                break
        for orf in enumerate_orfs(seq, min_aa=min_aa):
            rows.append({
                "transcript_id": transcript_id,
                "gene": gene,
                **orf,
            })
    output_tsv.parent.mkdir(parents=True, exist_ok=True)
    fields = ["transcript_id", "gene", "start_nt", "end_nt_inclusive",
              "frame", "length_aa", "peptide_aa", "has_terminal_stop"]
    with output_tsv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} complete transcript-sense ORFs to {output_tsv}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fasta", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--min-aa", type=int, default=8)
    args = parser.parse_args()
    if args.min_aa < 1:
        parser.error("--min-aa must be >= 1")
    run(args.fasta, args.output, args.min_aa)


if __name__ == "__main__":
    main()
