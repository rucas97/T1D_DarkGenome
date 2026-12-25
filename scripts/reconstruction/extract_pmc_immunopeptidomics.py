#!/usr/bin/env python3
"""Extract published SIMALR-relevant peptide tables and compare transcript-sense candidates.

Primary evidence is Supplementary Table 5 from PMC12624573 (islet MHC-I and
MHC-II ligands). PTM-modified sequences and selected/HPAP tables are retained
as separate secondary evidence sets. No fuzzy substitutions are used here.
"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

AA = set("ACDEFGHIKLMNPQRSTVWY")


def normalize(value):
    if value is None:
        return ""
    text = re.sub(r"\([^)]*\)", "", str(value).strip().upper())
    text = re.sub(r"[^A-Z]", "", text)
    return text if text and set(text) <= AA else ""


def write_tsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(header)
        writer.writerows(rows)


def read_candidates(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if "peptide" not in (reader.fieldnames or []):
            raise ValueError(f"Candidate file lacks peptide column: {path}")
        rows = [row for row in reader]
    return sorted({normalize(row["peptide"]) for row in rows if normalize(row["peptide"])}), len(rows)


def extract_table5(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    out = {}
    for sheet_name in ("DR", "DP", "DQ", "Class I"):
        ws = wb[sheet_name]
        iterator = ws.iter_rows(values_only=True)
        header = [str(x).strip() if x is not None else "" for x in next(iterator)]
        indices = {name: header.index(name) for name in ("Peptide", "Gene") if name in header}
        records = []
        for row_number, row in enumerate(iterator, start=2):
            peptide = normalize(row[indices["Peptide"]]) if "Peptide" in indices else ""
            if not peptide:
                continue
            def cell(name):
                idx = header.index(name) if name in header else None
                return row[idx] if idx is not None and idx < len(row) else ""
            records.append((sheet_name, row_number, peptide, cell("Gene"), cell("Donor"), cell("HLA"), cell("Intensity")))
        out[sheet_name] = records
    return out


def extract_ptm(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["Islets"]
    iterator = ws.iter_rows(values_only=True)
    header = [str(x).strip() if x is not None else "" for x in next(iterator)]
    idx = header.index("PTM modified peptides")
    records = []
    for row_number, row in enumerate(iterator, start=2):
        raw = row[idx] if idx < len(row) else ""
        if not isinstance(raw, str):
            continue
        # Flanking residues are delimited by the first/last period; periods
        # inside parenthesized mass shifts (e.g. +15.99) are not delimiters.
        core = raw.strip()
        if re.match(r"^[A-Z]\\.", core):
            core = core[2:]
        if re.search(r"\\.[A-Z]$", core):
            core = core[:-2]
        peptide = normalize(core)
        if peptide:
            records.append((row_number, raw, peptide))
    return records


def extract_table8(path, sheet_name):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet_name]
    iterator = ws.iter_rows(values_only=True)
    header = [str(x).strip() if x is not None else "" for x in next(iterator)]
    idx = header.index("Peptide")
    records = []
    for row_number, row in enumerate(iterator, start=2):
        peptide = normalize(row[idx] if idx < len(row) else "")
        if peptide:
            records.append((row_number, peptide))
    return records


def compare(label, observed_records, candidates, outdir):
    observed = sorted({(record[2] if label.startswith("table5_") else record[-1]) for record in observed_records if (record[2] if label.startswith("table5_") else record[-1])})
    candidate_set = set(candidates)
    observed_set = set(observed)
    exact = sorted(candidate_set & observed_set)
    subseq = sorted({
        (candidate, ligand, ligand.find(candidate) + 1)
        for candidate in candidate_set for ligand in observed
        if len(candidate) < len(ligand) and candidate in ligand
    })
    def il(seq):
        return seq.replace("I", "J").replace("L", "J")
    obs_il = {}
    for seq in observed:
        obs_il.setdefault(il(seq), []).append(seq)
    il_pairs = sorted({
        (candidate, hit) for candidate in candidate_set
        for hit in obs_il.get(il(candidate), [])
    })
    candidate_9mers = {
        seq[i:i + 9] for seq in candidate_set for i in range(len(seq) - 8)
    }
    observed_9mers = {
        (ligand[i:i + 9], ligand, i + 1)
        for ligand in observed for i in range(len(ligand) - 8)
    }
    core_hits = sorted({
        (core, ligand, start)
        for core in candidate_9mers
        for window, ligand, start in observed_9mers
        if core == window
    })
    write_tsv(outdir / f"{label}_exact_full_sequence.tsv", ["peptide"], [(x,) for x in exact])
    write_tsv(outdir / f"{label}_exact_subsequence.tsv",
              ["candidate_peptide", "observed_ligand", "start_position"], subseq)
    write_tsv(outdir / f"{label}_il_equivalent.tsv",
              ["candidate_peptide", "observed_peptide"], il_pairs)
    write_tsv(outdir / f"{label}_exact_9mer_core.tsv",
              ["candidate_9mer", "observed_ligand", "start_position"], core_hits)
    return {
        "dataset": label,
        "observed_unique_sequences": len(observed),
        "candidate_unique_sequences": len(candidate_set),
        "exact_full_sequence_matches": len(exact),
        "proper_subsequence_pairs": len(subseq),
        "I_L_equivalent_pairs": len(il_pairs),
        "exact_9mer_core_pairs": len(core_hits),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplement-dir", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    candidates, candidate_rows = read_candidates(args.candidate)
    supp = args.supplement_dir
    table5 = extract_table5(supp / "NIHMS2107237-supplement-5.xlsx")

    summaries = []
    class_rows = {}
    for cls, records in table5.items():
        write_tsv(args.outdir / f"PMC12624573_islet_{cls.replace(' ', '_')}_ligands.tsv",
                  ["class", "source_row", "peptide", "gene", "donor", "hla", "intensity"], records)
        class_rows[cls] = records
        summaries.append(compare(f"table5_{cls.replace(' ', '_')}", records, candidates, args.outdir))

    mhcii_records = table5["DR"] + table5["DP"] + table5["DQ"]
    write_tsv(args.outdir / "PMC12624573_islet_MHCII_ligands.tsv",
              ["class", "source_row", "peptide", "gene", "donor", "hla", "intensity"], mhcii_records)
    summaries.append(compare("table5_MHCII_combined", mhcii_records, candidates, args.outdir))

    ptm = extract_ptm(supp / "NIHMS2107237-supplement-7.xlsx")
    write_tsv(args.outdir / "PMC12624573_islet_PTM_peptides.tsv",
              ["source_row", "modified_sequence_raw", "normalized_sequence"], ptm)
    summaries.append(compare("table7_islet_PTM", [(r, raw, peptide) for r, raw, peptide in ptm],
                             candidates, args.outdir))

    table8_path = supp / "NIHMS2107237-supplement-8.xlsx"
    for sheet, label in (("2.Peptides in Fig 4A", "table8_fig4a"),
                         ("5.HPAP eluted peptides", "table8_Hpap_eluted")):
        records = extract_table8(table8_path, sheet)
        write_tsv(args.outdir / f"PMC12624573_{label}_peptides.tsv",
                  ["source_row", "peptide"], records)
        summaries.append(compare(label, records, candidates, args.outdir))

    write_tsv(args.outdir / "PMC12624573_SIMALR_comparison_summary.tsv",
              list(summaries[0].keys()), [list(item.values()) for item in summaries])
    print({
        "candidate_rows": candidate_rows,
        "candidate_unique_sequences": len(candidates),
        "table5_entries": {key: len(value) for key, value in class_rows.items()},
        "table5_unique_sequences": {key: len({r[2] for r in value}) for key, value in class_rows.items()},
        "summary_rows": len(summaries),
        "outdir": str(args.outdir),
    })


if __name__ == "__main__":
    main()
