#!/usr/bin/env python3
"""Compare observed ligands with candidate peptides and binding cores.

Exact sequence, exact substring, I/L-equivalent and one-substitution core
matches are reported separately. Fuzzy matches are never called exact.
"""
import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

AA = set("ACDEFGHIKLMNPQRSTVWY")


def normalize_peptide(value):
    text = re.sub(r"\\[[^\\]]*\\]|\\([^)]*\\)", "", str(value).strip().upper())
    text = re.sub(r"[^A-Z]", "", text)
    return text if text and set(text) <= AA else ""


def il_equivalent(seq):
    return seq.replace("I", "J").replace("L", "J")


def hamming_one_or_less(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) <= 1


def read_column(path, column, delimiter):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        if column not in (reader.fieldnames or []):
            raise ValueError(f"Column {column!r} not found in {path}; columns={reader.fieldnames}")
        return [normalize_peptide(row[column]) for row in reader]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observed", type=Path, required=True)
    p.add_argument("--observed-column", required=True)
    p.add_argument("--candidates", type=Path, required=True)
    p.add_argument("--candidate-column", default="peptide")
    p.add_argument("--output-prefix", type=Path, required=True)
    p.add_argument("--delimiter", default="\\t")
    p.add_argument("--core-length", type=int, default=9)
    a = p.parse_args()
    observed = sorted(set(x for x in read_column(a.observed, a.observed_column, a.delimiter) if x))
    candidates = sorted(set(x for x in read_column(a.candidates, a.candidate_column, a.delimiter) if x))
    exact = sorted(set(observed) & set(candidates))
    observed_il = defaultdict(list)
    for seq in observed:
        observed_il[il_equivalent(seq)].append(seq)
    il_matches = [(candidate, hit) for candidate in candidates
                  for hit in observed_il.get(il_equivalent(candidate), [])]
    exact_subsequence = [(candidate, ligand, ligand.index(candidate) + 1)
                         for candidate in candidates for ligand in observed if candidate in ligand]

    # Compare all candidate core windows against all windows in longer observed ligands.
    cores = sorted({seq[i:i + a.core_length] for seq in candidates
                    for i in range(max(0, len(seq) - a.core_length + 1))})
    observed_windows = [(ligand[i:i + a.core_length], ligand, i + 1)
                        for ligand in observed
                        for i in range(max(0, len(ligand) - a.core_length + 1))]
    fuzzy = [(core, window, ligand, offset, sum(x != y for x, y in zip(core, window)))
             for core in cores for window, ligand, offset in observed_windows
             if hamming_one_or_less(core, window)]

    a.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    def write(suffix, header, rows):
        with (a.output_prefix.parent / (a.output_prefix.name + suffix)).open(
                "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter="\\t")
            w.writerow(header)
            w.writerows(rows)
    write("_exact_full_sequence.tsv", ["peptide"], [(x,) for x in exact])
    write("_exact_subsequence.tsv", ["candidate_peptide","observed_ligand","start_position"], exact_subsequence)
    write("_il_equivalent.tsv", ["candidate_peptide","observed_peptide"], il_matches)
    write("_core_hamming_le1.tsv",
          ["candidate_core","observed_core_window","observed_ligand","start_position","mismatches"], fuzzy)
    summary = [("observed_unique_sequences",len(observed)),
               ("candidate_unique_sequences",len(candidates)),
               ("exact_full_sequence_matches",len(exact)),
               ("exact_subsequence_pairs",len(exact_subsequence)),
               ("il_equivalent_pairs",len(il_matches)),
               ("core_hamming_le1_pairs",len(fuzzy))]
    write("_summary.tsv", ["metric","value"], summary)
    print(dict(summary))


if __name__ == "__main__":
    main()
