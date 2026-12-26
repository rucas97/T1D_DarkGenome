#!/usr/bin/env python3
"""Recover the publicly available PMC supplements for a single PMCID from the PMC AWS bucket.

The script deliberately uses the current PMC Article Datasets S3 layout rather than
retired oa_package/FTP endpoints. It downloads only the named supplementary files,
records source URLs and checksums, and validates XLSX/PDF container integrity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com"
EXPECTED = [
    "NIHMS2107237-supplement-1.pdf",
    *[f"NIHMS2107237-supplement-{i}.xlsx" for i in range(2, 10)],
]


def fetch(url: str, attempts: int = 4) -> bytes:
    last_error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "SIMALR-public-reconstruction/1.0"}
            )
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Unable to retrieve {url}: {last_error}")


def article_prefixes(pmcid: str) -> list[str]:
    query = urllib.parse.urlencode({"list-type": "2", "prefix": f"{pmcid}."})
    root = ET.fromstring(fetch(f"{BUCKET}/?{query}"))
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    prefixes = [
        node.text for node in root.findall(".//s3:CommonPrefixes/s3:Prefix", ns)
        if node.text
    ]
    if not prefixes:
        # Some S3-compatible responses may omit CommonPrefixes; infer versions
        # from object keys, without assuming a particular version number.
        keys = [
            node.text for node in root.findall(".//s3:Contents/s3:Key", ns)
            if node.text
        ]
        prefixes = sorted({key.split("/", 1)[0] + "/" for key in keys if "/" in key})
    return sorted(prefixes)


def md5_from_url(url: str) -> str | None:
    value = urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("md5")
    return value[0].lower() if value else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pmcid", default="PMC12624573")
    parser.add_argument("--outdir", default="data/reference/pmc_supplements/PMC12624573")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    prefixes = article_prefixes(args.pmcid)
    if not prefixes:
        raise RuntimeError(f"No PMC article version found for {args.pmcid}")

    records = []
    missing = set(EXPECTED)
    for prefix in prefixes:
        version_prefix = prefix.rstrip("/")
        metadata_name = f"{prefix}{version_prefix.rsplit('/', 1)[-1]}.json"
        metadata_url = f"{BUCKET}/{urllib.parse.quote(metadata_name, safe='/')}"
        metadata = json.loads(fetch(metadata_url))
        for item in metadata.get("media_urls", []):
            url = item if isinstance(item, str) else item.get("url", "")
            if not url:
                continue
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme == "s3":
                url = f"https://{parsed.netloc}.s3.amazonaws.com{parsed.path}"
                if parsed.query:
                    url += f"?{parsed.query}"
            name = Path(urllib.parse.urlparse(url).path).name
            if name not in missing:
                continue
            data = fetch(url)
            path = outdir / name
            path.write_bytes(data)
            digest = hashlib.md5(data).hexdigest()
            expected_md5 = md5_from_url(url)
            if expected_md5 and digest != expected_md5:
                path.unlink(missing_ok=True)
                raise RuntimeError(f"MD5 mismatch for {name}: {digest} != {expected_md5}")
            if name.endswith(".xlsx"):
                valid = zipfile.is_zipfile(path)
            else:
                valid = data.startswith(b"%PDF-")
            if not valid:
                path.unlink(missing_ok=True)
                raise RuntimeError(f"Container integrity check failed for {name}")
            records.append({
                "file": name,
                "source_url": url,
                "bytes": len(data),
                "md5": digest,
                "sha256": hashlib.sha256(data).hexdigest(),
                "container_valid": valid,
                "pmc_version_prefix": prefix,
            })
            missing.remove(name)

    manifest = {
        "pmcid": args.pmcid,
        "article_version_prefixes": prefixes,
        "expected_files": EXPECTED,
        "recovered_files": records,
        "missing_files": sorted(missing),
        "status": "complete" if not missing else "partial",
    }
    (outdir / "recovery_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))
    if missing:
        raise RuntimeError(f"Missing expected PMC supplements: {', '.join(sorted(missing))}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
