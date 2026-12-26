#!/usr/bin/env python3
"""Inventory public GNPS2/MassIVE file metadata for a single accession.

The complete returned CSV is retained as provenance. A compact format/path
summary is generated without downloading any spectra. Network failures are
recorded rather than interpreted as evidence that files do not exist.
"""
import argparse
import csv
import json
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accession", default="MSV000093843")
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    query = urllib.parse.urlencode({
        "_size": "max",
        "dataset__exact": args.accession,
    })
    url = f"https://datasetcache.gnps2.org/datasette/database/filename.csv?{query}"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "SIMALR-public-data-audit/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            payload = response.read()
            metadata = {
                "url": url,
                "status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "content_length_header": response.headers.get("Content-Length"),
                "bytes_received": len(payload),
            }
        raw_path = args.outdir / f"{args.accession}_GNPS2_filename_inventory.csv"
        raw_path.write_bytes(payload)
        text = payload.decode("utf-8-sig")
        rows = list(csv.DictReader(text.splitlines()))
        if not rows:
            raise ValueError("Inventory response contained no CSV data rows")
        fields = list(rows[0])
        path_field = next(
            (name for name in ("filepath", "filename", "file_path", "path") if name in fields),
            None,
        )
        if path_field is None:
            raise ValueError(f"Could not identify a path column; returned columns: {fields}")
        paths = [str(row.get(path_field, "")).strip() for row in rows]
        extensions = Counter(
            Path(path.split("?", 1)[0]).suffix.lower() or "[no extension]"
            for path in paths if path
        )
        summary = {
            **metadata,
            "accession": args.accession,
            "rows": len(rows),
            "columns": fields,
            "path_column": path_field,
            "extension_counts": dict(sorted(extensions.items())),
            "file_paths": paths,
        }
        (args.outdir / f"{args.accession}_GNPS2_inventory_summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        print(json.dumps({
            "accession": args.accession,
            "rows": len(rows),
            "path_column": path_field,
            "extension_counts": dict(sorted(extensions.items())),
        }, indent=2))
    except Exception as exc:
        error = {
            "accession": args.accession,
            "url": url,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "interpretation": "Inventory retrieval failed; file availability remains unresolved.",
        }
        (args.outdir / f"{args.accession}_GNPS2_inventory_error.json").write_text(
            json.dumps(error, indent=2), encoding="utf-8"
        )
        print(json.dumps(error, indent=2))


if __name__ == "__main__":
    main()
