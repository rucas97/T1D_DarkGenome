#!/usr/bin/env python3
"""Normalize MassIVE MGF files for Comet without changing fragment peaks.

Comet's MGF reader is sensitive to some producer-specific metadata. This
normalizer preserves TITLE, precursor m/z, charge, and every fragment peak;
it adds a neutral placeholder intensity only when PEPMASS contains m/z alone,
and removes optional COM/INSTRUMENT/RTINSECONDS metadata lines.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def normalize_file(source, destination):
    lines = source.read_text(encoding="utf-8", errors="replace").splitlines()
    output = []
    in_block = False
    block_count = 0
    pepmass_added = 0
    removed_metadata = 0
    peaks = 0
    bad = []
    for line_number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            if in_block:
                output.append("")
            continue
        upper = line.upper()
        if upper == "BEGIN IONS":
            if in_block:
                bad.append({"line": line_number, "issue": "nested BEGIN IONS"})
            in_block = True
            block_count += 1
            output.append("BEGIN IONS")
            continue
        if upper == "END IONS":
            if not in_block:
                bad.append({"line": line_number, "issue": "END IONS without BEGIN IONS"})
            output.append("END IONS")
            in_block = False
            continue
        if not in_block:
            # Drop global COM= and other preamble metadata; retain no raw peak data outside blocks.
            removed_metadata += 1
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            key = key.strip().upper()
            value = value.strip()
            if key in {"COM", "INSTRUMENT", "RTINSECONDS"}:
                removed_metadata += 1
                continue
            if key == "PEPMASS":
                tokens = value.split()
                if not tokens:
                    bad.append({"line": line_number, "issue": "empty PEPMASS"})
                    continue
                try:
                    mz = float(tokens[0])
                    if not math.isfinite(mz) or mz <= 0:
                        raise ValueError("invalid precursor m/z")
                except Exception as exc:
                    bad.append({"line": line_number, "issue": f"invalid PEPMASS: {exc}"})
                    continue
                if len(tokens) == 1:
                    value = f"{tokens[0]} 1.0"
                    pepmass_added += 1
                else:
                    try:
                        intensity = float(tokens[1])
                        if not math.isfinite(intensity) or intensity < 0:
                            raise ValueError("invalid precursor intensity")
                    except Exception as exc:
                        bad.append({"line": line_number, "issue": f"invalid PEPMASS intensity: {exc}"})
                        continue
                    value = f"{tokens[0]} {tokens[1]}"
                output.append(f"PEPMASS={value}")
            else:
                output.append(f"{key}={value}")
            continue
        fields = line.split()
        if len(fields) < 2:
            bad.append({"line": line_number, "issue": f"malformed peak line: {line[:100]}"})
            continue
        try:
            mz = float(fields[0])
            intensity = float(fields[1])
            if not math.isfinite(mz) or not math.isfinite(intensity) or mz <= 0 or intensity < 0:
                raise ValueError("non-finite or non-positive peak")
        except Exception as exc:
            bad.append({"line": line_number, "issue": f"invalid peak: {exc}"})
            continue
        output.append(f"{fields[0]} {fields[1]}")
        peaks += 1

    if in_block:
        bad.append({"line": len(lines), "issue": "unclosed spectrum block"})
    if bad:
        raise ValueError(f"{source.name}: MGF normalization found invalid structure: {bad[:10]}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(output) + "\n", encoding="utf-8")
    return {
        "source": str(source),
        "normalized": str(destination),
        "source_sha256": sha256(source),
        "normalized_sha256": sha256(destination),
        "spectrum_blocks": block_count,
        "fragment_peak_rows": peaks,
        "pepmass_intensity_added": pepmass_added,
        "optional_metadata_lines_removed": removed_metadata,
        "normalized_bytes": destination.stat().st_size,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    files = sorted(args.input_dir.glob("*.MGF"))
    if not files:
        raise SystemExit(f"No MGF files found in {args.input_dir}")
    records = [normalize_file(path, args.outdir / path.name) for path in files]
    manifest = {
        "normalization": "preserve all TITLE/CHARGE/PEPMASS m/z and fragment peaks; add PEPMASS intensity=1.0 only when absent; remove COM/INSTRUMENT/RTINSECONDS metadata",
        "files": records,
    }
    args.outdir.mkdir(parents=True, exist_ok=True)
    (args.outdir / "mgf_normalization_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"files": len(records), "spectrum_blocks": sum(x["spectrum_blocks"] for x in records), "pepmass_intensity_added": sum(x["pepmass_intensity_added"] for x in records), "normalized_mgf_sha256": [x["normalized_sha256"] for x in records]}, indent=2))


if __name__ == "__main__":
    main()
