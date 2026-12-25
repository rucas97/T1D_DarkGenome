#!/usr/bin/env python3
"""Extract GEO sample metadata and compare sample IDs with GSE251911 matrices.

The output is an audit aid, not an automatically curated donor/sample sheet.
No donor IDs are inferred from titles, and no treatment labels are normalized.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
from pathlib import Path

SAMPLE_START = re.compile(r"^\^SAMPLE = (GSM\d+)\s*$")
FIELD = re.compile(r"^!Sample_([^=]+?)\s*=\s?(.*)$")


def read_soft(path: Path) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as stream:
        for raw in stream:
            line = raw.rstrip("\r\n")
            start = SAMPLE_START.match(line)
            if start:
                if current is not None:
                    records.append(current)
                current = {"geo_accession": start.group(1)}
                continue
            if current is None:
                continue
            match = FIELD.match(line)
            if match:
                key, value = match.groups()
                key = key.strip().lower()
                # Preserve repeated SOFT keys instead of silently overwriting them.
                if key in current:
                    suffix = 2
                    while f"{key}_{suffix}" in current:
                        suffix += 1
                    key = f"{key}_{suffix}"
                current[key] = value.strip().strip('"')
    if current is not None:
        records.append(current)
    return records


def matrix_header(path: Path) -> list[str]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", errors="replace", newline="") as stream:
        first = stream.readline().rstrip("\r\n")
    if not first:
        raise ValueError(f"Empty matrix: {path}")
    return next(csv.reader([first], delimiter="\t"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series-dir", default="data/public/GSE251911")
    parser.add_argument("--out", default="results/reconstruction/GSE251911")
    args = parser.parse_args()
    series_dir = Path(args.series_dir)
    out_dir = Path(args.out)
    soft_path = series_dir / "GSE251911_family.soft.gz"
    if not soft_path.exists():
        raise FileNotFoundError(f"Missing {soft_path}; run download_geo_inputs.py first.")

    records = read_soft(soft_path)
    if not records:
        raise RuntimeError("No GSM sample records parsed from SOFT file.")
    out_dir.mkdir(parents=True, exist_ok=True)

    columns = sorted({key for record in records for key in record})
    with (out_dir / "GSE251911_sample_metadata.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    sample_ids = {record["geo_accession"] for record in records}
    metadata_titles = {record.get("title", "") for record in records if record.get("title", "")}
    audit = {
        "series": "GSE251911",
        "soft_sample_records": len(records),
        "unique_geo_accessions": len(sample_ids),
        "matrix_checks": [],
        "interpretation": [
            "SOFT metadata are retained as submitted; no treatment or donor labels are inferred.",
            "A matrix-header match checks accession identity only, not donor pairing or biological independence.",
            "Resolve pairing using donor identifiers in source metadata/protocol and a manually reviewed sample sheet.",
        ],
    }
    for filename in [
        "GSE251911_CYT_RNA-seq_Raw_Count_Matrix.txt.gz",
        "GSE251911_ERS_RNA-seq_Raw_Count_Matrix.txt.gz",
    ]:
        matrix_path = series_dir / filename
        if not matrix_path.exists():
            audit["matrix_checks"].append({"file": filename, "status": "missing"})
            continue
        header = matrix_header(matrix_path)
        header_ids = [item for item in header if re.fullmatch(r"GSM\d+", item)]
        matched = sorted(set(header_ids) & sample_ids)
        audit["matrix_checks"].append({
            "file": filename,
            "header_columns": len(header),
            "matrix_column_names": header,
            "non_GSM_matrix_columns": [item for item in header if not re.fullmatch(r"GSM\\d+", item)],
            "GEO_sample_titles": sorted(metadata_titles),
            "exact_title_matches": sorted(metadata_titles & set(header)),
            "GSM_accessions_in_header": len(header_ids),
            "matched_GSM_accessions": len(matched),
            "unmatched_GSM_accessions": sorted(set(header_ids) - sample_ids),
            "SOFT_GSM_not_in_matrix_header": sorted(sample_ids - set(header_ids)),
            "status": "accession_match" if header_ids and len(matched) == len(set(header_ids)) else "manual_review_required",
        })

    (out_dir / "GSE251911_metadata_audit.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Parsed {len(records)} sample records.")
    print(f"Wrote {out_dir / 'GSE251911_sample_metadata.tsv'}")
    print(f"Wrote {out_dir / 'GSE251911_metadata_audit.json'}")
    print("Do not infer donor pairing from sample titles alone.")


if __name__ == "__main__":
    main()
