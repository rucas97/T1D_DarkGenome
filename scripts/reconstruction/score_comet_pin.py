#!/usr/bin/env python3
"""Calculate target-decoy q-values from Comet PIN outputs and audit SIMALR hits."""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

AA = set("ACDEFGHIKLMNPQRSTVWY")


def proteins_from_field(value):
    if not value:
        return []
    return [x for x in re.split(r"[;,| ]+", value.strip()) if x]


def peptide_sequence(value):
    if not value:
        return ""
    text = value.strip()
    parts = text.split(".")
    if len(parts) >= 3:
        text = parts[1]
    return "".join(ch for ch in text.upper() if ch in AA)


def get_value(row, *names):
    lower = {k.lower(): v for k, v in row.items()}
    for name in names:
        if name.lower() in lower:
            return lower[name.lower()]
    return ""


def add_q_values(rows, score_key="score"):
    ordered = sorted(rows, key=lambda x: (x[score_key], x["label"] == -1), reverse=True)
    targets = 0
    decoys = 0
    fdrs = []
    for row in ordered:
        if row["label"] == -1:
            decoys += 1
        else:
            targets += 1
        fdrs.append(min(1.0, (decoys + 1) / max(targets, 1)))
    q = 1.0
    for index in range(len(ordered) - 1, -1, -1):
        q = min(q, fdrs[index])
        ordered[index]["q_value"] = q
    return ordered


def read_pin(path):
    """Read Comet PIN rows, including every protein ID after the Proteins column.

    Comet writes multiple protein accessions as additional tab-separated fields,
    not as a single delimited value. csv.DictReader stores those extra fields
    under a None key, which would silently drop all but the first accession.
    """
    with path.open(encoding="utf-8", errors="replace", newline="") as handle:
        reader = csv.reader(handle, delimiter="\\t")
        try:
            header = next(reader)
        except StopIteration:
            return []
        columns = {name.lower(): index for index, name in enumerate(header)}
        required = {"label", "xcorr", "specid", "peptide", "proteins"}
        if not required.issubset(columns):
            raise ValueError(f"PIN file {path} missing columns: {sorted(required - set(columns))}")
        rows = []
        for values in reader:
            if len(values) <= columns["proteins"]:
                continue
            try:
                label = int(float(values[columns["label"]]))
                score = float(values[columns["xcorr"]])
            except (ValueError, IndexError):
                continue
            spec_id = values[columns["specid"]]
            if not spec_id:
                continue
            peptide = peptide_sequence(values[columns["peptide"]])
            proteins = proteins_from_field(" ".join(values[columns["proteins"]:]))
            spectrum_key = spec_id.rsplit("_", 1)[0] if "_" in spec_id and spec_id.rsplit("_", 1)[1].isdigit() else spec_id
            rows.append({
                "spec_id": spec_id,
                "spectrum_key": spectrum_key,
                "label": -1 if label < 0 else 1,
                "score": score,
                "peptide": peptide,
                "proteins": proteins,
                "pin_file": path.name,
                "sample": path.stem.replace(".pin", ""),
                "config": path.parent.name,
                "raw_row": dict(zip(header, values)),
            })
    return rows


def top_per_spectrum(rows):
    best = {}
    for row in rows:
        key = (row["sample"], row["spectrum_key"])
        old = best.get(key)
        if old is None or row["score"] > old["score"] or (row["score"] == old["score"] and row["label"] == -1):
            best[key] = row
    return list(best.values())


def peptide_competition(rows):
    best = {}
    for row in rows:
        if not row["peptide"]:
            continue
        key = row["peptide"]
        old = best.get(key)
        if old is None or row["score"] > old["score"] or (row["score"] == old["score"] and row["label"] == -1):
            best[key] = row.copy()
    return list(best.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search-dir", type=Path, required=True)
    parser.add_argument("--mapping-tsv", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    mapping = defaultdict(list)
    with args.mapping_tsv.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            mapping[row["target_id"]].append(row)

    pins = sorted(args.search_dir.rglob("*.pin"))
    manifest_path = args.search_dir / "comet_run_manifest.json"
    successful = None
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        successful = {
            (item["config"], Path(item["mgf"]).stem)
            for item in manifest.get("searches", [])
            if item.get("return_code") == 0
        }
        pins = [pin for pin in pins if (pin.parent.name, pin.stem) in successful]
    if not pins:
        raise SystemExit(f"No successful Comet PIN files found under {args.search_dir}")

    all_psms = []
    for pin in pins:
        all_psms.extend(read_pin(pin))

    by_config = defaultdict(list)
    for row in all_psms:
        by_config[row["config"]].append(row)

    all_candidate_hits = []
    summary = {"pin_files": [str(x) for x in pins], "successful_manifest_entries": len(successful) if successful is not None else None, "configs": {}}
    psm_output = []
    peptide_output = []

    for config, rows in sorted(by_config.items()):
        best_psms = top_per_spectrum(rows)
        psm_q = add_q_values([x.copy() for x in best_psms])
        peptide_q = add_q_values(peptide_competition(best_psms))
        psm_q_by_key = {(x["sample"], x["spec_id"]): x["q_value"] for x in psm_q}
        peptide_q_by_seq = {x["peptide"]: x["q_value"] for x in peptide_q}

        target_count = sum(1 for x in psm_q if x["label"] == 1)
        decoy_count = sum(1 for x in psm_q if x["label"] == -1)
        accepted_psms = [x for x in psm_q if x["label"] == 1 and x["q_value"] <= 0.01]
        accepted_peptides = [x for x in peptide_q if x["label"] == 1 and x["q_value"] <= 0.01]

        sample_counts = defaultdict(lambda: {"spectra": 0, "target_psms_1pct": 0, "decoy_psms": 0})
        for row in psm_q:
            s = sample_counts[row["sample"]]
            s["spectra"] += 1
            if row["label"] == -1:
                s["decoy_psms"] += 1
            elif row["q_value"] <= 0.01:
                s["target_psms_1pct"] += 1

            categories = set()
            original_ids = []
            for protein in row["proteins"]:
                if protein.startswith("DECOY_"):
                    continue
                for alias in mapping.get(protein, []):
                    categories.add(alias["category"])
                    original_ids.append(alias["original_id"])
            row_out = {
                "config": config,
                "sample": row["sample"],
                "spec_id": row["spec_id"],
                "spectrum_key": row["spectrum_key"],
                "label": row["label"],
                "xcorr": row["score"],
                "psm_q_value": row["q_value"],
                "peptide": row["peptide"],
                "peptide_q_value": peptide_q_by_seq.get(row["peptide"], ""),
                "proteins": ";".join(row["proteins"]),
                "categories": ";".join(sorted(categories)),
                "original_ids": ";".join(sorted(set(original_ids))),
            }
            psm_output.append(row_out)

            if row["label"] == 1 and "SIMALR" in categories:
                candidate_aliases = []
                for protein in row["proteins"]:
                    for alias in mapping.get(protein, []):
                        if alias["category"] == "SIMALR":
                            candidate_aliases.append(alias["original_id"])
                unique = categories == {"SIMALR"}
                hit = {
                    **row_out,
                    "candidate_orfs": ";".join(sorted(set(candidate_aliases))),
                    "candidate_unique_to_simalr": unique,
                    "passes_psm_1pct_fdr": row["q_value"] <= 0.01,
                    "passes_peptide_1pct_fdr": peptide_q_by_seq.get(row["peptide"], 1.0) <= 0.01,
                }
                all_candidate_hits.append(hit)

        for row in peptide_q:
            peptide_output.append({
                "config": config,
                "peptide": row["peptide"],
                "label": row["label"],
                "best_xcorr": row["score"],
                "q_value": row["q_value"],
                "sample": row["sample"],
                "proteins": ";".join(row["proteins"]),
            })

        summary["configs"][config] = {
            "pin_rows": len(rows),
            "spectra_after_top_hit_competition": len(psm_q),
            "target_psms": target_count,
            "decoy_psms": decoy_count,
            "target_psms_at_1pct_q": len(accepted_psms),
            "unique_peptides_after_competition": len(peptide_q),
            "target_peptides_at_1pct_q": len(accepted_peptides),
            "candidate_simalr_psms": sum(1 for x in all_candidate_hits if x["config"] == config),
            "candidate_simalr_psms_at_1pct_q": sum(1 for x in all_candidate_hits if x["config"] == config and x["passes_psm_1pct_fdr"] and x["passes_peptide_1pct_fdr"]),
            "samples": dict(sample_counts),
        }

    def write_tsv(path, rows, fields):
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)

    psm_fields = ["config","sample","spec_id","spectrum_key","label","xcorr","psm_q_value","peptide","peptide_q_value","proteins","categories","original_ids"]
    candidate_fields = psm_fields + ["candidate_orfs","candidate_unique_to_simalr","passes_psm_1pct_fdr","passes_peptide_1pct_fdr"]
    peptide_fields = ["config","peptide","label","best_xcorr","q_value","sample","proteins"]
    write_tsv(args.outdir / "comet_psm_qvalues.tsv", psm_output, psm_fields)
    write_tsv(args.outdir / "comet_candidate_hits.tsv", all_candidate_hits, candidate_fields)
    write_tsv(args.outdir / "comet_peptide_qvalues.tsv", peptide_output, peptide_fields)
    summary["candidate_hit_rows"] = len(all_candidate_hits)
    summary["candidate_hits_at_1pct_psm_and_peptide_q"] = sum(1 for x in all_candidate_hits if x["passes_psm_1pct_fdr"] and x["passes_peptide_1pct_fdr"])
    (args.outdir / "comet_search_scoring_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
