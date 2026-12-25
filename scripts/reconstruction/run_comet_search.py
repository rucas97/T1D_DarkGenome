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

def write_params(path, database, precursor_ppm, fragment_tol, threads):
    lines = [
        "# Comet 2026.03 SIMALR non-specific HLA-II search",
        f"database_name = {Path(database).resolve()}",
        "decoy_search = 1",
        "decoy_prefix = DECOY_",
        f"num_threads = {threads}",
        "peptide_mass_tolerance = " + str(precursor_ppm),
        "peptide_mass_units = 2",
        "mass_type_parent = 1",
        "mass_type_fragment = 1",
        "isotope_error = 0",
        "search_enzyme_number = 0",
        "search_enzyme2_number = 0",
        "num_enzyme_termini = 2",
        "allowed_missed_cleavage = 0",
        "peptide_length_range = 8 25",
        "digest_mass_range = 300 5000",
        f"fragment_bin_tol = {fragment_tol}",
        "fragment_bin_offset = 0.0",
        "theoretical_fragment_ions = 0",
        "variable_mod01 = 15.994915 M 0 3 -1 0 0 0.0",
        "variable_mod02 = -17.026549 Q 0 1 0 2 0 0.0",
        "max_variable_mods_in_peptide = 3",
        "require_variable_mod = 0",
        "equal_I_and_L = 1",
        "num_results = 50",
        "spectrum_batch_size = 15000",
        "output_txtfile = 1",
        "output_pepxmlfile = 1",
        "output_percolatorfile = 1",
        "sample_enzyme_number = 0",
        "",
        "[COMET_ENZYME_INFO]",
        "0. Cut_everywhere 0 - -",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comet", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--mgf-dir", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()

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

    mgf_files = sorted(args.mgf_dir.glob("*.MGF"))
    if not mgf_files:
        raise SystemExit(f"No MGF files found in {args.mgf_dir}")

    configs = [
        ("mzid_recorded_5ppm_0p025Da", 5, 0.025),
        ("article_method_10ppm_0p05Da", 10, 0.05),
    ]
    for config_name, precursor_ppm, fragment_tol in configs:
        config_dir = args.outdir / config_name
        config_dir.mkdir(parents=True, exist_ok=True)
        params = config_dir / "comet.params"
        write_params(params, database, precursor_ppm, fragment_tol, args.threads)
        for mgf in mgf_files:
            local_mgf = config_dir / mgf.name
            shutil.copy2(mgf, local_mgf)
            command = [str(comet), "-P", str(params), str(local_mgf)]
            proc = subprocess.run(command, cwd=config_dir, capture_output=True, text=True)
            log_path = config_dir / f"{mgf.stem}.comet.log"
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
                "return_code": proc.returncode,
                "log": str(log_path),
                "outputs": [p.name for p in config_dir.glob(mgf.stem + "*") if p.is_file()],
            }
            manifest["searches"].append(record)
            if proc.returncode != 0:
                (args.outdir / "comet_run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                raise RuntimeError(f"Comet failed for {mgf.name} under {config_name}: {proc.stderr[-2000:]}")
    (args.outdir / "comet_run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"search_count": len(manifest["searches"]), "comet_sha256": manifest["comet_binary_sha256"], "database_sha256": manifest["database_sha256"]}, indent=2))

if __name__ == "__main__":
    main()
