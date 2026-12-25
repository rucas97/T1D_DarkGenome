#!/usr/bin/env python3
"""Compare pass-threshold MassIVE mzIdentML peptide sequences with SIMALR ORF windows."""
import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

AA = set("ACDEFGHIKLMNPQRSTVWY")


def norm(sequence):
    return "".join(ch for ch in (sequence or "").upper() if ch in AA)


def il_norm(sequence):
    return norm(sequence).replace("I", "J").replace("L", "J")


def load_candidates(path):
    candidates = set()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            sequence = norm(row.get("peptide_aa") or row.get("peptide") or row.get("sequence"))
            if sequence:
                candidates.add(sequence)
    return candidates


def extract_mzid(path):
    root = ET.parse(path).getroot()
    peptide_definitions = {}
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "Peptide":
            continue
        peptide_id = element.attrib.get("id")
        sequence = ""
        for child in element:
            if child.tag.rsplit("}", 1)[-1] == "PeptideSequence":
                sequence = norm(child.text)
                break
        if peptide_id and sequence:
            peptide_definitions[peptide_id] = sequence

    psm_counts = Counter()
    psm_rows = []
    pass_threshold_counts = Counter()
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "SpectrumIdentificationItem":
            continue
        passed = element.attrib.get("passThreshold", "true").lower() == "true"
        pass_threshold_counts[str(passed).lower()] += 1
        peptide_ref = element.attrib.get("peptide_ref", "")
        sequence = peptide_definitions.get(peptide_ref, "")
        if not passed or not sequence:
            continue
        psm_counts[sequence] += 1
        psm_rows.append({
            "peptide": sequence,
            "peptide_ref": peptide_ref,
            "rank": element.attrib.get("rank", ""),
            "charge_state": element.attrib.get("chargeState", ""),
            "experimental_mz": element.attrib.get("experimentalMassToCharge", ""),
            "calculated_mz": element.attrib.get("calculatedMassToCharge", ""),
        })

    search_databases = []
    modifications = []
    software = []
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]
        if tag == "SearchDatabase":
            database_name = ""
            for child in element:
                if child.tag.rsplit("}", 1)[-1] == "DatabaseName":
                    database_name = (child.text or "").strip()
            search_databases.append({
                "id": element.attrib.get("id", ""),
                "name": database_name,
                "numDatabaseSequences": element.attrib.get("numDatabaseSequences", ""),
                "location": element.attrib.get("location", ""),
            })
        elif tag == "SearchModification":
            modifications.append({
                "fixedMod": element.attrib.get("fixedMod", ""),
                "massDelta": element.attrib.get("massDelta", ""),
                "residues": element.attrib.get("residues", ""),
            })
        elif tag == "AnalysisSoftware":
            software.append({
                "name": element.attrib.get("name", ""),
                "version": element.attrib.get("version", ""),
            })
    return {
        "peptide_definitions": peptide_definitions,
        "psm_counts": psm_counts,
        "psm_rows": psm_rows,
        "pass_threshold_counts": pass_threshold_counts,
        "search_databases": search_databases,
        "modifications": modifications,
        "software": software,
    }


def compare(candidates, observed):
    observed = set(observed)
    exact = sorted(candidates & observed)
    substring_pairs = sorted((candidate, peptide) for candidate in candidates for peptide in observed if len(candidate) <= len(peptide) and candidate in peptide)
    il_candidates = {il_norm(x): x for x in candidates}
    il_observed = {il_norm(x): x for x in observed}
    il_full = sorted((il_candidates[key], il_observed[key]) for key in il_candidates.keys() & il_observed.keys())
    il_substrings = []
    for candidate in candidates:
        c = il_norm(candidate)
        for peptide in observed:
            p = il_norm(peptide)
            if len(c) <= len(p) and c in p:
                il_substrings.append((candidate, peptide))
    candidate_cores = {candidate[i:i+9] for candidate in candidates for i in range(max(0, len(candidate)-8))}
    observed_cores = {peptide[i:i+9] for peptide in observed for i in range(max(0, len(peptide)-8))}
    exact_cores = sorted(candidate_cores & observed_cores)
    candidate_il_cores = {il_norm(core) for core in candidate_cores}
    observed_il_cores = {il_norm(core) for core in observed_cores}
    il_cores = sorted(candidate_il_cores & observed_il_cores)
    return {
        "observed_unique_peptides": len(observed),
        "exact_full_sequence_matches": len(exact),
        "candidate_subsequence_pairs": len(substring_pairs),
        "I_L_equivalent_full_sequence_matches": len(il_full),
        "I_L_equivalent_subsequence_pairs": len(il_substrings),
        "exact_9mer_core_matches": len(exact_cores),
        "I_L_equivalent_9mer_core_matches": len(il_cores),
        "exact_matches": exact,
        "substring_pairs": substring_pairs,
        "I_L_full_matches": il_full,
        "I_L_substring_pairs": sorted(set(il_substrings)),
        "exact_9mer_cores": exact_cores,
        "I_L_9mer_cores": il_cores,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mzid-dir", type=Path, required=True)
    parser.add_argument("--candidate-peptides", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    candidates = load_candidates(args.candidate_peptides)
    if not candidates:
        raise SystemExit("No candidate peptide sequences found.")

    summaries = []
    peptide_rows = []
    match_rows = []
    provenance = []
    for path in sorted(args.mzid_dir.glob("*.mzid")):
        data = extract_mzid(path)
        observed = set(data["psm_counts"])
        result = compare(candidates, observed)
        summaries.append({
            "mzid_file": path.name,
            "candidate_unique_sequences": len(candidates),
            "spectrum_identification_items": sum(data["pass_threshold_counts"].values()),
            "pass_threshold_psms": sum(data["psm_counts"].values()),
            "pass_threshold_false_psms": int(data["pass_threshold_counts"].get("false", 0)),
            **{k: v for k, v in result.items() if not isinstance(v, list)},
        })
        for sequence, count in sorted(data["psm_counts"].items()):
            peptide_rows.append({"mzid_file": path.name, "peptide": sequence, "psm_count": count})
        for category, pairs in [
            ("exact", result["exact_matches"]),
            ("candidate_subsequence", result["substring_pairs"]),
            ("I_L_full", result["I_L_full_matches"]),
            ("I_L_subsequence", result["I_L_substring_pairs"]),
            ("exact_9mer_core", [(x, x) for x in result["exact_9mer_cores"]]),
            ("I_L_9mer_core", [(x, x) for x in result["I_L_9mer_cores"]]),
        ]:
            for candidate, observed_sequence in pairs:
                match_rows.append({"mzid_file": path.name, "match_type": category, "candidate_or_core": candidate, "observed_peptide_or_core": observed_sequence})
        provenance.append({
            "mzid_file": path.name,
            "search_databases": data["search_databases"],
            "modifications": data["modifications"],
            "software": data["software"],
            "pass_threshold_counts": dict(data["pass_threshold_counts"]),
        })

    def write_tsv(path, rows):
        if not rows:
            path.write_text("", encoding="utf-8")
            return
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)

    write_tsv(args.outdir / "MZID_SIMALR_comparison_summary.tsv", summaries)
    write_tsv(args.outdir / "MZID_pass_threshold_peptides.tsv", peptide_rows)
    write_tsv(args.outdir / "MZID_SIMALR_match_details.tsv", match_rows)
    (args.outdir / "MZID_search_provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    total_matches = sum(x["exact_full_sequence_matches"] + x["candidate_subsequence_pairs"] + x["I_L_equivalent_full_sequence_matches"] + x["I_L_equivalent_subsequence_pairs"] + x["exact_9mer_core_matches"] + x["I_L_equivalent_9mer_core_matches"] for x in summaries)
    print(json.dumps({
        "mzid_files": len(summaries),
        "candidate_unique_sequences": len(candidates),
        "pass_threshold_psms": sum(x["pass_threshold_psms"] for x in summaries),
        "exact_full_matches": sum(x["exact_full_sequence_matches"] for x in summaries),
        "candidate_subsequence_pairs": sum(x["candidate_subsequence_pairs"] for x in summaries),
        "I_L_equivalent_full_matches": sum(x["I_L_equivalent_full_sequence_matches"] for x in summaries),
        "I_L_equivalent_subsequence_pairs": sum(x["I_L_equivalent_subsequence_pairs"] for x in summaries),
        "exact_9mer_core_matches": sum(x["exact_9mer_core_matches"] for x in summaries),
        "I_L_equivalent_9mer_core_matches": sum(x["I_L_equivalent_9mer_core_matches"] for x in summaries),
        "match_detail_rows": len(match_rows),
    }, indent=2))


if __name__ == "__main__":
    main()
