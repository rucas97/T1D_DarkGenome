#!/usr/bin/env python3
"""Probe a small, controlled subset of public MassIVE files for SIMALR reanalysis.

Downloads the dataset parameter XML and matched islet MGF/mzIdentML files for
one HLA-II set plus its blank control. A RAW file is checked with a byte-range
request only; the large collection is never bulk
downloaded by this script. All failures are recorded in JSON.
"""
import argparse
import hashlib
import json
import subprocess
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ACCESSION = "MSV000093843"
SAMPLES = [
    "20201202_Lumos_Stern_Islet_Set1_DR_2",
    "20201202_Lumos_Stern_Islet_Set1_DQ_4",
    "20201202_Lumos_Stern_Islet_Set1_DP_3",
    "20201202_Lumos_Stern_Islet_Set1_blank_1",
]


FTP_BASE_CACHE = {}

def resolve_usi(usi: str, timeout: int = 30) -> str:
    parts = usi.split(":", 2)
    if len(parts) != 3 or parts[0] != "mzspec":
        raise ValueError(f"Unrecognized USI: {usi}")
    accession, relative_path = parts[1], parts[2]

    # Direct ProteoSAFe file URLs are returned by the GNPS2 resolver for this
    # accession and were verified against successful downloads in the probe.
    direct_query = urllib.parse.urlencode({
        "forceDownload": "true",
        "file": f"f.{accession}/{relative_path}",
    })
    return f"https://massive.ucsd.edu/ProteoSAFe/DownloadResultFile?{direct_query}"

def stream_download(url: str, destination: Path, expected_size: int | None) -> dict:
    digest = hashlib.sha256()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    if url.startswith("ftp://"):
        command = [
            "curl", "--silent", "--show-error", "--fail",
            "--ssl-reqd", "--ftp-pasv", "--insecure",
            "--connect-timeout", "30", "--max-time", "180",
            "--output", str(temporary), url,
        ]
        proc = subprocess.run(command, capture_output=True, text=True)
        if proc.returncode != 0:
            temporary.unlink(missing_ok=True)
            raise RuntimeError(f"MassIVE FTPS download failed ({proc.returncode}): {proc.stderr[-1000:]}")
        protocol = "FTP over TLS"
        final_url = url
        content_type = None
        content_length = None
        status = "transfer-complete"
    else:
        request = urllib.request.Request(url, headers={"User-Agent": "SIMALR-public-data-audit/1.0"})
        last_error = None
        for attempt in range(5):
            temporary.unlink(missing_ok=True)
            try:
                with urllib.request.urlopen(request, timeout=120) as response, temporary.open("wb") as out:
                    status = response.status
                    final_url = response.geturl()
                    content_type = response.headers.get("Content-Type")
                    content_length = response.headers.get("Content-Length")
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)
                last_error = None
                break
            except urllib.error.HTTPError as exc:
                last_error = exc
                if exc.code not in (429, 500, 502, 503, 504) or attempt == 4:
                    temporary.unlink(missing_ok=True)
                    raise
                time.sleep(5 * (attempt + 1))
            except Exception:
                temporary.unlink(missing_ok=True)
                raise
        if last_error is not None:
            temporary.unlink(missing_ok=True)
            raise last_error
        protocol = "HTTP"
    total = temporary.stat().st_size
    with temporary.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    temporary.replace(destination)
    return {
        "status": "downloaded",
        "protocol": protocol,
        "http_status": status,
        "final_url": final_url,
        "content_type": content_type,
        "content_length_header": content_length,
        "bytes_downloaded": total,
        "expected_bytes": expected_size,
        "size_matches_inventory": expected_size is None or total == expected_size,
        "sha256": digest.hexdigest(),
        "path": str(destination),
    }

def parse_mgf(path: Path) -> dict:
    begins = ends = 0
    titles = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if line == "BEGIN IONS":
                begins += 1
            elif line == "END IONS":
                ends += 1
            elif line.startswith("TITLE=") and len(titles) < 10:
                titles.append(line[6:])
    return {"begin_ions": begins, "end_ions": ends, "first_titles": titles}


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse_mzid(path: Path) -> dict:
    root = ET.parse(path).getroot()
    counts = {}
    for node in root.iter():
        name = local_name(node.tag)
        if name in {"DBSequence", "Peptide", "PeptideEvidence", "SpectrumIdentificationResult", "SpectrumIdentificationItem"}:
            counts[name] = counts.get(name, 0) + 1
    software = []
    databases = []
    modifications = []
    for node in root.iter():
        name = local_name(node.tag)
        if name == "AnalysisSoftware":
            software.append({"name": node.attrib.get("name"), "version": node.attrib.get("version")})
        elif name == "SearchDatabase":
            databases.append(dict(node.attrib))
        elif name == "SearchModification":
            modifications.append(dict(node.attrib))
    return {
        "root": local_name(root.tag),
        "counts": counts,
        "analysis_software": software,
        "search_databases": databases,
        "search_modifications": modifications[:30],
    }


def probe_raw_range(url: str) -> dict:
    if url.startswith("ftp://"):
        command = [
            "curl", "--silent", "--show-error", "--fail", "--head",
            "--ssl-reqd", "--ftp-pasv", "--insecure",
            "--connect-timeout", "30", "--max-time", "60", url,
        ]
        proc = subprocess.run(command, capture_output=True, text=True)
        return {
            "probe_type": "FTP metadata/HEAD",
            "succeeded": proc.returncode == 0,
            "return_code": proc.returncode,
            "response": proc.stdout[-2000:],
            "error": proc.stderr[-1000:] if proc.returncode else None,
            "range_honored": False,
        }
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "SIMALR-public-data-audit/1.0", "Range": "bytes=0-4095"},
    )
    last_error = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                sample = response.read(4096)
                return {
                    "probe_type": "HTTP byte range",
                    "http_status": response.status,
                    "content_range": response.headers.get("Content-Range"),
                    "accept_ranges": response.headers.get("Accept-Ranges"),
                    "content_type": response.headers.get("Content-Type"),
                    "bytes_read": len(sample),
                    "sha256_first_4k": hashlib.sha256(sample).hexdigest(),
                    "range_honored": response.status == 206,
                    "succeeded": response.status in (200, 206),
                }
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))
    raise last_error

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    import csv

    args.outdir.mkdir(parents=True, exist_ok=True)
    with args.inventory.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_path = {row["filepath"]: row for row in rows}
    report = {"accession": ACCESSION, "downloads": {}, "raw_range_probe": None, "errors": {}}

    targets = ["ccms_parameters/params.xml"]
    for sample in SAMPLES:
        targets.extend([
            f"peak/{sample}.mzid_{sample}.MGF",
            f"library/{sample}.mzid",
        ])

    resolved = {}
    for relative_path in targets:
        row = by_path.get(relative_path)
        if not row:
            report["errors"][relative_path] = "Path not present in inventory"
            continue
        try:
            direct_url = resolve_usi(row["usi"])
            resolved[relative_path] = direct_url
            output = args.outdir / "files" / relative_path
            result = stream_download(direct_url, output, int(row["size"]))
            if relative_path.endswith(".MGF"):
                result["mgf_qc"] = parse_mgf(output)
            elif relative_path.endswith(".mzid"):
                result["mzid_qc"] = parse_mzid(output)
            elif relative_path.endswith(".xml"):
                root = ET.parse(output).getroot()
                result["xml_root"] = local_name(root.tag)
            report["downloads"][relative_path] = result
        except Exception as exc:
            report["errors"][relative_path] = f"{type(exc).__name__}: {exc}"

    raw_path = "raw/20201202_Lumos_Stern_Islet_Set1_DR_2.raw"
    raw_row = by_path.get(raw_path)
    if raw_row:
        try:
            raw_url = resolve_usi(raw_row["usi"])
            report["raw_range_probe"] = {
                "filepath": raw_path,
                "inventory_size_bytes": int(raw_row["size"]),
                **probe_raw_range(raw_url),
            }
        except Exception as exc:
            report["raw_range_probe"] = {
                "filepath": raw_path,
                "error": f"{type(exc).__name__}: {exc}",
            }
    else:
        report["errors"][raw_path] = "Path not present in inventory"

    report["summary"] = {
        "requested_downloads": len(targets),
        "downloaded_files": sum(v.get("status") == "downloaded" for v in report["downloads"].values()),
        "failed_downloads": len(report["errors"]),
        "raw_file_probe_succeeded": bool(report.get("raw_range_probe", {}).get("succeeded")),
    }
    output_path = args.outdir / "MSV000093843_download_probe_report.json"
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
