#!/usr/bin/env python3
"""Download public GEO inputs and accession metadata for the SIMALR audit.

This script downloads submitter-provided supplementary files and SOFT metadata.
It does not normalize, filter, or analyze expression data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://ftp.ncbi.nlm.nih.gov/geo/series"
ACCESSIONS = {
    "GSE251911": {
        "bucket": "GSE251nnn",
        "files": [
            "GSE251911_CYT_RNA-seq_Raw_Count_Matrix.txt.gz",
            "GSE251911_ERS_RNA-seq_Raw_Count_Matrix.txt.gz",
        ],
    },
    "GSE235683": {
        "bucket": "GSE235nnn",
        "files": [],  # Retrieve supplementary file listing/metadata first; do not guess filename.
    },
}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "SIMALR-reconstruction/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response, dest.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/public")
    args = parser.parse_args()
    root = Path(args.out)
    manifest = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "source": "NCBI GEO FTP",
        "files": [],
        "notes": [
            "Supplementary count matrices are submitter-provided files.",
            "Sample metadata must be reconciled against the SOFT family record and sample-level GEO records.",
            "No expression analysis is performed by this script.",
        ],
    }

    for accession, info in ACCESSIONS.items():
        series_dir = root / accession
        soft_url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={accession}&targ=self&form=soft"
        soft_path = series_dir / f"{accession}_family.soft.gz"
        download(soft_url, soft_path)
        manifest["files"].append({
            "accession": accession,
            "kind": "SOFT metadata",
            "url": soft_url,
            "path": str(soft_path),
            "bytes": soft_path.stat().st_size,
            "sha256": sha256(soft_path),
        })

        for filename in info["files"]:
            url = f"{BASE}/{info['bucket']}/{accession}/suppl/{filename}"
            dest = series_dir / filename
            download(url, dest)
            manifest["files"].append({
                "accession": accession,
                "kind": "submitter supplementary count matrix",
                "url": url,
                "path": str(dest),
                "bytes": dest.stat().st_size,
                "sha256": sha256(dest),
            })

    root.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "download_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path}")
    print(f"Downloaded {len(manifest['files'])} files; verify the manifest before analysis.")

if __name__ == "__main__":
    main()
