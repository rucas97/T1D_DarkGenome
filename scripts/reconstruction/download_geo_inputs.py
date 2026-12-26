#!/usr/bin/env python3
"""Download public GEO inputs for the SIMALR reconstruction.

Downloads submitter count matrices for GSE251911 and compressed family SOFT
records for the primary series plus two possible contextual resources. Every
download is staged to a temporary file and recorded with size and SHA-256.
This script does not analyze expression data or infer donor pairing.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import time
import urllib.error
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
        "purpose": "primary bulk-islet cytokine and ER-stress RNA-seq",
    },
    "GSE235683": {
        "bucket": "GSE235nnn",
        "files": [],
        "purpose": "separate EndoC-betaH1 cytokine study; metadata only pending file audit",
    },
    "GSE251730": {
        "bucket": "GSE251nnn",
        "files": [],
        "purpose": "separate single-cell human-islet cytokine study; metadata only",
    },
    "GSE254985": {
        "bucket": "GSE254nnn",
        "files": [],
        "purpose": "CITE-seq human islets and associated cytokine-stressed immunopeptidomics study; metadata only",
    },
    "GSE255255": {
        "bucket": "GSE255nnn",
        "files": [],
        "purpose": "sorted human beta-cell RNA-seq from T1D and non-diabetic donors; metadata only",
    },
    "GSE121863": {
        "bucket": "GSE12nnn",
        "files": [],
        "purpose": "sorted human beta-cell RNA-seq from T1D and non-diabetic donors; metadata only",
    },
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, dest: Path, retries: int = 3) -> None:
    """Download atomically; retain no partial destination after a failed transfer."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = dest.with_name(dest.name + ".part")
    request = urllib.request.Request(
        url, headers={"User-Agent": "SIMALR-reconstruction/1.1 (research data audit)"}
    )
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                with temporary.open("wb") as output:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
            if temporary.stat().st_size == 0:
                raise IOError(f"Empty response for {url}")
            temporary.replace(dest)
            return
        except (OSError, urllib.error.URLError) as exc:
            last_error = exc
            temporary.unlink(missing_ok=True)
            if attempt + 1 < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Failed to download {url}: {last_error}") from last_error


def verify_gzip(path: Path) -> None:
    # Consume the full stream so gzip CRC/truncation errors are detected.
    with gzip.open(path, "rb") as stream:
        while stream.read(1024 * 1024):
            pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/public")
    parser.add_argument(
        "--include-contextual-series",
        action="store_true",
        help="Also retrieve GSE235683 and GSE251730 SOFT metadata (no expression matrices).",
    )
    args = parser.parse_args()
    root = Path(args.out)
    manifest = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "source": "NCBI GEO FTP",
        "files": [],
        "notes": [
            "Count matrices are submitter-provided raw count tables.",
            "SOFT records preserve GEO sample-level metadata for explicit reconciliation.",
            "Donor pairing must be established from sample metadata and matrix headers; it is not inferred here.",
            "No normalization, filtering, differential expression, or biological analysis is performed.",
        ],
    }

    selected = ["GSE251911"]
    if args.include_contextual_series:
        selected.extend(["GSE235683", "GSE251730", "GSE254985", "GSE255255", "GSE121863"])

    for accession in selected:
        info = ACCESSIONS[accession]
        series_dir = root / accession
        soft_name = f"{accession}_family.soft.gz"
        soft_url = f"{BASE}/{info['bucket']}/{accession}/soft/{soft_name}"
        soft_path = series_dir / soft_name
        download(soft_url, soft_path)
        verify_gzip(soft_path)
        manifest["files"].append({
            "accession": accession,
            "purpose": info["purpose"],
            "kind": "GEO family SOFT metadata",
            "url": soft_url,
            "path": str(soft_path),
            "bytes": soft_path.stat().st_size,
            "sha256": sha256(soft_path),
        })

        for filename in info["files"]:
            url = f"{BASE}/{info['bucket']}/{accession}/suppl/{filename}"
            dest = series_dir / filename
            download(url, dest)
            verify_gzip(dest)
            manifest["files"].append({
                "accession": accession,
                "purpose": info["purpose"],
                "kind": "submitter supplementary count matrix",
                "url": url,
                "path": str(dest),
                "bytes": dest.stat().st_size,
                "sha256": sha256(dest),
            })

    root.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "download_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {manifest_path}")
    print(f"Downloaded and gzip-verified {len(manifest['files'])} files.")
    print("Next: run audit_geo_metadata.py; do not proceed to DE until pairing is resolved.")


if __name__ == "__main__":
    main()
