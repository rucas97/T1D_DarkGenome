#!/usr/bin/env python3
"""Run pinned Sage searches on normalized MassIVE MGF files with a documented no-enzyme setup."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def build_config(fasta, mgf_files, output_dir, precursor_ppm, fragment_da):
    return {
        "database": {
            "bucket_size": 32768,
            "enzyme": {
                "missed_cleavages": 0,
                "min_len": 8,
                "max_len": 25,
                "cleave_at": "",
                "c_terminal": True,
                "semi_enzymatic": False
            },
            "peptide_min_mass": 300.0,
            "peptide_max_mass": 5000.0,
            "ion_kinds": ["b", "y"],
            "min_ion_index": 2,
            "max_variable_mods": 2,
            "variable_mods": {
                "M": [15.994915],
                "^Q": [-17.026548]
            },
            "decoy_tag": "rev_",
            "generate_decoys": True,
            "fasta": str(fasta.resolve())
        },
        "precursor_tol": {
            "ppm": [-float(precursor_ppm), float(precursor_ppm)]
        },
        "fragment_tol": {
            "da": [-float(fragment_da), float(fragment_da)]
        },
        "isotope_errors": [0, 0],
        "precursor_charge": [2, 8],
        "deisotope": False,
        "chimera": False,
        "wide_window": False,
        "predict_rt": False,
        "min_peaks": 5,
        "max_peaks": 150,
        "min_matched_peaks": 4,
        "max_fragment_charge": 3,
        "report_psms": 1,
        "output_directory": str(output_dir.resolve()),
        "mzml_paths": [str(path.resolve()) for path in mgf_files]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sage", type=Path, required=True)
    parser.add_argument("--fasta", type=Path, required=True)
    parser.add_argument("--mgf-dir", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--mgf-file", type=str, help="Process only this exact MGF filename")
    args = parser.parse_args()

    sage = args.sage.resolve()
    fasta = args.fasta.resolve()
    mgf_dir = args.mgf_dir.resolve()
    args.outdir.mkdir(parents=True, exist_ok=True)
    mgf_files = sorted(mgf_dir.glob("*.MGF"))
    if args.mgf_file:
        mgf_files = [path for path in mgf_files if path.name == args.mgf_file]
    if not mgf_files:
        requested = f" matching {args.mgf_file!r}" if args.mgf_file else ""
        raise SystemExit(f"No normalized MGF files found in {mgf_dir}{requested}")

    version = subprocess.run([str(sage), "--version"], text=True, capture_output=True, check=True)
    manifest = {
        "sage_version": version.stdout.strip() or version.stderr.strip(),
        "sage_binary_sha256": sha256(sage),
        "fasta": str(fasta),
        "fasta_sha256": sha256(fasta),
        "mgf_files": [{"path": str(x), "sha256": sha256(x), "bytes": x.stat().st_size} for x in mgf_files],
        "searches": []
    }

    env = os.environ.copy()
    env["RAYON_NUM_THREADS"] = str(args.threads)
    env["SAGE_LOG"] = "info"

    configs = [
        ("mzid_recorded_5ppm_0p025Da", 5, 0.025),
        ("article_method_10ppm_0p05Da", 10, 0.05),
    ]
    for config_name, precursor_ppm, fragment_da in configs:
        output_dir = (args.outdir / config_name).resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
        config = build_config(fasta, mgf_files, output_dir, precursor_ppm, fragment_da)
        config_path = output_dir / "sage_config.json"
        config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
        command = [str(sage), "--disable-telemetry-i-dont-want-to-improve-sage", str(config_path)]
        proc = subprocess.run(command, cwd=output_dir, env=env, text=True, capture_output=True)
        (output_dir / "sage.stdout.log").write_text(proc.stdout, encoding="utf-8")
        (output_dir / "sage.stderr.log").write_text(proc.stderr, encoding="utf-8")
        result_file = output_dir / "results.sage.tsv"
        record = {
            "config": config_name,
            "precursor_ppm": precursor_ppm,
            "fragment_tolerance_da": fragment_da,
            "command": command,
            "return_code": proc.returncode,
            "config_sha256": sha256(config_path),
            "result_file": str(result_file),
            "result_exists": result_file.exists(),
            "result_bytes": result_file.stat().st_size if result_file.exists() else 0,
            "stdout_tail": proc.stdout[-3000:],
            "stderr_tail": proc.stderr[-3000:],
        }
        manifest["searches"].append(record)
        (args.outdir / "sage_run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        if proc.returncode != 0 or not result_file.exists():
            raise RuntimeError(f"Sage failed for {config_name}; inspect per-run logs and manifest.")

    print(json.dumps({
        "sage_version": manifest["sage_version"],
        "mgf_files": len(mgf_files),
        "searches": [{"config": x["config"], "result_bytes": x["result_bytes"]} for x in manifest["searches"]],
        "sage_binary_sha256": manifest["sage_binary_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
