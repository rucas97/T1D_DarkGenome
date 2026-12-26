#!/usr/bin/env python3
"""Download public MassIVE MGF/MZID files from a GNPS2 inventory with size/hash verification."""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download_one(row, accession, outdir, retries):
    relative = row["filepath"].strip()
    expected = int(row["size"])
    destination = outdir / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size == expected:
        return {
            "filepath": relative, "status": "already_verified_size",
            "http_status": "", "bytes_downloaded": expected,
            "expected_bytes": expected, "size_matches_inventory": True,
            "sha256": sha256(destination), "final_url": "",
        }

    encoded_file = urllib.parse.quote(f"f.{accession}/{relative}", safe="")
    url = "https://massive.ucsd.edu/ProteoSAFe/DownloadResultFile?forceDownload=true&file=" + encoded_file
    request = urllib.request.Request(url, headers={"User-Agent": "SIMALR-MassIVE-public-reconstruction/1.0"})
    last_error = None
    for attempt in range(retries + 1):
        temporary = destination.with_suffix(destination.suffix + ".part")
        try:
            with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as output:
                status = response.status
                final_url = response.geturl()
                while True:
                    block = response.read(1024 * 1024)
                    if not block:
                        break
                    output.write(block)
            actual = temporary.stat().st_size
            if actual != expected:
                raise IOError(f"Downloaded {actual} bytes; inventory records {expected}")
            os.replace(temporary, destination)
            return {
                "filepath": relative, "status": "downloaded",
                "http_status": status, "bytes_downloaded": actual,
                "expected_bytes": expected, "size_matches_inventory": True,
                "sha256": sha256(destination), "final_url": final_url,
            }
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            try:
                temporary.unlink(missing_ok=True)
            except Exception:
                pass
            if attempt < retries:
                time.sleep(2 ** attempt)
    return {
        "filepath": relative, "status": "failed",
        "http_status": "", "bytes_downloaded": 0,
        "expected_bytes": expected, "size_matches_inventory": False,
        "sha256": "", "final_url": url, "error": last_error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory-csv", type=Path, required=True)
    parser.add_argument("--accession", default="MSV000093843")
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--extensions", nargs="+", default=[".mgf", ".mzid", ".xml"])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--retries", type=int, default=3)
    args = parser.parse_args()

    with args.inventory_csv.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    wanted = {x.lower() if x.startswith(".") else "." + x.lower() for x in args.extensions}
    selected = [row for row in rows if Path(row["filepath"]).suffix.lower() in wanted]
    if not selected:
        raise SystemExit(f"No files with extensions {sorted(wanted)} in inventory")

    args.outdir.mkdir(parents=True, exist_ok=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(download_one, row, args.accession, args.outdir, args.retries) for row in selected]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            print(json.dumps({
                "filepath": result["filepath"],
                "status": result["status"],
                "bytes_downloaded": result["bytes_downloaded"],
                "expected_bytes": result["expected_bytes"],
            }))

    results.sort(key=lambda x: x["filepath"])
    with (args.outdir / "massive_download_manifest.tsv").open("w", encoding="utf-8", newline="") as handle:
        fields = ["filepath", "status", "http_status", "bytes_downloaded", "expected_bytes", "size_matches_inventory", "sha256", "final_url", "error"]
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
    summary = {
        "accession": args.accession,
        "inventory_csv": str(args.inventory_csv),
        "selected_extensions": sorted(wanted),
        "selected_files": len(selected),
        "downloaded_or_verified": sum(x["status"] in {"downloaded", "already_verified_size"} for x in results),
        "failed": [x for x in results if x["status"] == "failed"],
        "total_bytes": sum(x["bytes_downloaded"] for x in results),
        "results": results,
    }
    (args.outdir / "massive_download_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({
        "selected_files": summary["selected_files"],
        "downloaded_or_verified": summary["downloaded_or_verified"],
        "failed": len(summary["failed"]),
        "total_mb": round(summary["total_bytes"] / 1_000_000, 2),
    }, indent=2))
    if summary["failed"]:
        raise SystemExit(f"{len(summary['failed'])} MassIVE files failed download or size verification.")


if __name__ == "__main__":
    main()
