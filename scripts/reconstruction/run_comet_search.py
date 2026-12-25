#!/usr/bin/env python3
"""Run Comet against the four recovered MassIVE HLA-II pilot MGF files."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def write_params(comet, path, database, precursor_ppm, fragment_tol, threads):
    generated = subprocess.run([str(comet), "-p"], cwd=path.parent, capture_output=True, text=True)
    default_path = path.parent / "comet.params.new"
    if generated.returncode != 0 or not default_path.exists():
        raise RuntimeError(f"Comet could not generate default parameters: {generated.stderr[-2000:]}")
    updates = {
        "database_name": str(Path(database).resolve()),
        "decoy_search": "1",
        "decoy_prefix": "DECOY_",
        "num_threads": str(threads),
        "peptide_mass_tolerance_lower": str(-precursor_ppm),
        "peptide_mass_tolerance_upper": str(precursor_ppm),
        "peptide_mass_units": "2",
        "mass_type_parent": "1",
        "mass_type_fragment": "1",
        "precursor_tolerance_type": "0",
        "isotope_error": "0",
        "min_precursor_charge": "2",
        "max_precursor_charge": "9",
        "search_enzyme_number": "0",
        "search_enzyme2_number": "0",
        "num_enzyme_termini": "2",
        "allowed_missed_cleavage": "0",
        "peptide_length_range": "8 25",
        "digest_mass_range": "300 5000",
        "fragment_bin_tol": str(fragment_tol),
        "fragment_bin_offset": "0.0",
        "theoretical_fragment_ions": "0",
        "variable_mod01": "15.994915 M 0 3 -1 0 0 63.998283",
        "variable_mod02": "-17.026548 Q 0 1 0 2 0 0.0",
        "max_variable_mods_in_peptide": "3",
        "require_variable_mod": "0",
        "equal_I_and_L": "1",
        "num_results": "50",
        "num_output_lines": "50",
        "spectrum_batch_size": "15000",
        "output_txtfile": "1",
        "output_pepxmlfile": "1",
        "output_percolatorfile": "1",
        "sample_enzyme_number": "0",
        "add_C_cysteine": "0.0",
    }
    lines = default_path.read_text(encoding="utf-8", errors="replace").splitlines()
    found = set()
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in line:
            continue
        key = line.split("=", 1)[0].strip()
        if key in updates:
            lines[index] = f"{key} = {updates[key]}"
            found.add(key)
    missing_lines = [f"{key} = {value}" for key, value in updates.items() if key not in found]
    section_index = next((i for i, line in enumerate(lines) if line.strip() == "[COMET_ENZYME_INFO]"), len(lines))
    lines[section_index:section_index] = missing_lines
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return generated.stdout[-2000:] + generated.stderr[-2000:]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comet", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--mgf-dir", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()

    args.outdir = args.outdir.resolve()
    args.mgf_dir = args.mgf_dir.resolve()
    args.outdir.mkdir(parents=True, exist_ok=True)
    comet = args.comet.resolve()
    database = args.database.resolve()
    version = subprocess.run([str(comet), "-v"], capture_output=True, text=True)
    manifest = {
        "comet_binary": str(comet),
        "comet_binary_sha256": sha256(comet),
        "comet_version_stdout": version.stdout[-2000:],
        "comet_version_stderr": version.stderr[-2000:],
        "database": str(database),
        "database_sha256": sha256(database),
        "searches": [],
    }

    mgf_files = list(args.mgf_dir.glob("*.MGF"))
    priority = {"DQ_4": 0, "DR_2": 1, "blank_1": 2, "DP_3": 3}
    mgf_files.sort(key=lambda p: (next((v for k, v in priority.items() if k in p.name), 99), p.name))
    if not mgf_files:
        raise SystemExit(f"No MGF files found in {args.mgf_dir}")

    configs = [
        ("mzid_recorded_5ppm_0p025Da", 5, 0.025),
        ("article_method_10ppm_0p05Da", 10, 0.05),
    ]
    failures = []
    for config_name, precursor_ppm, fragment_tol in configs:
        config_dir = args.outdir / config_name
        config_dir.mkdir(parents=True, exist_ok=True)
        params = (config_dir / "comet.params").resolve()
        generated_params_log = write_params(comet, params, database, precursor_ppm, fragment_tol, args.threads)
        for mgf in mgf_files:
            local_mgf = (config_dir / mgf.name).resolve()
            shutil.copy2(mgf, local_mgf)
            command = [str(comet), f"-P{params}", str(local_mgf)]
            proc = subprocess.run(command, cwd=config_dir, capture_output=True, text=True)
            log_path = (config_dir / f"{mgf.stem}.comet.log").resolve()
            log_path.write_text(
                "COMMAND: " + " ".join(command) + "\n\nSTDOUT:\n" + proc.stdout + "\n\nSTDERR:\n" + proc.stderr,
                encoding="utf-8",
            )
            record = {
                "config": config_name,
                "mgf": mgf.name,
                "mgf_sha256": sha256(mgf),
                "precursor_tolerance_ppm": precursor_ppm,
                "fragment_bin_tolerance_da": fragment_tol,
                "params_file": str(params),
                "params_sha256": sha256(params),
                "default_params_generation_log": generated_params_log,
                "return_code": proc.returncode,
                "log": str(log_path),
                "outputs": [p.name for p in config_dir.glob(mgf.stem + "*") if p.is_file()],
            }
            manifest["searches"].append(record)
            if proc.returncode != 0:
                failures.append({"mgf": mgf.name, "config": config_name, "return_code": proc.returncode, "stdout": proc.stdout[-2000:], "stderr": proc.stderr[-2000:]})
    (args.outdir / "comet_run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"search_count": len(manifest["searches"]), "failures": failures, "comet_sha256": manifest["comet_binary_sha256"], "database_sha256": manifest["database_sha256"]}, indent=2))
    if failures:
        raise RuntimeError(f"{len(failures)} Comet search(es) failed; inspect comet_run_manifest.json and per-file logs.")

if __name__ == "__main__":
    main()
