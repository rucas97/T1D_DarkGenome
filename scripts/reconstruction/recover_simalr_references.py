#!/usr/bin/env python3
"""Recover public SIMALR reference sequences and inventory MassIVE files.

This script deliberately inventories MassIVE before downloading large spectra.
It downloads the pinned GENCODE v46 lncRNA FASTA/GTF and RefSeq NR_149097.1,
extracts records for ENSG00000226004, and writes SHA-256 provenance.
Python standard library only.
"""
from __future__ import annotations

import argparse
import ftplib
import gzip
import hashlib
import json
import re
import shutil
import urllib.request
from pathlib import Path

GENCODE_BASE = "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_46"
GENCODE_FILES = {
    "lncrna_fasta": f"{GENCODE_BASE}/gencode.v46.lncRNA_transcripts.fa.gz",
    "gtf": f"{GENCODE_BASE}/gencode.v46.annotation.gtf.gz",
}
REFSEQ_FASTA = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    "?db=nuccore&id=NR_149097.1&rettype=fasta&retmode=text"
)
GENE_ID = "ENSG00000226004"
MASSIVE_HOST = "massive-ftp.ucsd.edu"
MASSIVE_DIR = "/v01/MSV000093843"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_gzip(path: Path) -> None:
    """Read the entire gzip stream so truncated downloads cannot pass silently."""
    with gzip.open(path, "rb") as handle:
        while handle.read(1024 * 1024):
            pass


def download(url: str, destination: Path, *, compressed: bool = False,
             attempts: int = 3) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".part")
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "SIMALR-reconstruction/1.1"}
            )
            with urllib.request.urlopen(request, timeout=120) as response, temporary.open("wb") as out:
                shutil.copyfileobj(response, out)
                expected = response.headers.get("Content-Length")
            actual = temporary.stat().st_size
            if expected is not None and actual != int(expected):
                raise IOError(f"Content-Length mismatch: received {actual}, expected {expected}")
            if actual == 0:
                raise IOError("Downloaded empty file")
            if compressed:
                validate_gzip(temporary)
            temporary.replace(destination)
            return {
                "url": url, "path": str(destination), "bytes": actual,
                "sha256": sha256(destination), "validated_gzip": compressed,
                "attempt": attempt,
            }
        except Exception as exc:
            last_error = exc
            temporary.unlink(missing_ok=True)
    raise RuntimeError(f"Download failed after {attempts} attempts: {url}: {last_error!r}")


def fasta_records(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        header, seq = None, []
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(seq)
                header, seq = line[1:], []
            else:
                if header is None:
                    raise ValueError("FASTA sequence before header")
                seq.append(line)
        if header is not None:
            yield header, "".join(seq)


def extract_gene_fasta(source: Path, destination: Path, gene_id: str):
    matches = []
    for header, sequence in fasta_records(source):
        if gene_id in header:
            matches.append((header, sequence))
    if not matches:
        raise RuntimeError(f"No FASTA records contained {gene_id}; inspect annotation and source release")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as out:
        for header, sequence in matches:
            out.write(f">{header}\n")
            for i in range(0, len(sequence), 60):
                out.write(sequence[i:i + 60] + "\n")
    return [{"header": h, "length_nt": len(s)} for h, s in matches]


def extract_gene_gtf(source: Path, destination: Path, gene_id: str):
    destination.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with gzip.open(source, "rt", encoding="utf-8") as inp, destination.open("w", encoding="utf-8") as out:
        for line in inp:
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 9 and re.search(rf'gene_id "{re.escape(gene_id)}(?:\.[0-9]+)?"', fields[8]):
                out.write(line)
                count += 1
    if count == 0:
        raise RuntimeError(f"No GTF features found for {gene_id}")
    return count


def massive_inventory(destination: Path):
    rows = []
    ftp = ftplib.FTP(MASSIVE_HOST, timeout=45)
    ftp.login()
    ftp.cwd(MASSIVE_DIR)

    def walk(directory: str, relative: str = ""):
        ftp.cwd(directory)
        entries = []
        try:
            ftp.retrlines("LIST", entries.append)
        except ftplib.all_errors:
            ftp.cwd("..")
            return
        for entry in entries:
            parts = entry.split(maxsplit=8)
            if len(parts) < 9:
                continue
            name = parts[8]
            if name in {".", ".."}:
                continue
            is_dir = entry.startswith("d")
            rel = f"{relative}/{name}".strip("/")
            if is_dir:
                walk(name, rel)
            else:
                size = None
                try:
                    size = ftp.size(name)
                except ftplib.all_errors:
                    pass
                rows.append({"relative_path": rel, "size_bytes": size})
        ftp.cwd("..")

    try:
        walk(".", "")
    finally:
        ftp.quit()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as out:
        json.dump(rows, out, indent=2)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=Path("data/reference/simalr_recovery"))
    parser.add_argument("--skip-massive", action="store_true", help="Download references but do not inventory MassIVE FTP")
    args = parser.parse_args()
    out = args.outdir
    manifest = {
        "gene_id": GENE_ID,
        "retrieved_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "sources": [], "massive_inventory": None,
    }

    fasta_gz = out / "gencode.v46.lncRNA_transcripts.fa.gz"
    gtf_gz = out / "gencode.v46.annotation.gtf.gz"
    refseq = out / "NR_149097.1.fasta"
    download_errors = {}
    for key, url, destination, compressed in [
        ("gencode_lncRNA_fasta", GENCODE_FILES["lncrna_fasta"], fasta_gz, True),
        ("gencode_gtf", GENCODE_FILES["gtf"], gtf_gz, True),
        ("refseq_fasta", REFSEQ_FASTA, refseq, False),
    ]:
        try:
            manifest["sources"].append(download(url, destination, compressed=compressed))
        except Exception as exc:
            download_errors[key] = repr(exc)

    if fasta_gz.exists():
        try:
            validate_gzip(fasta_gz)
            manifest["gencode_simalr_records"] = extract_gene_fasta(
                fasta_gz, out / "SIMALR_GENCODE_v46.fa", GENE_ID
            )
        except Exception as exc:
            manifest["gencode_fasta_extraction_error"] = repr(exc)
    if gtf_gz.exists():
        try:
            validate_gzip(gtf_gz)
            manifest["gencode_gtf_feature_count"] = extract_gene_gtf(
                gtf_gz, out / "SIMALR_GENCODE_v46.gtf", GENE_ID
            )
        except Exception as exc:
            manifest["gencode_gtf_extraction_error"] = repr(exc)
    if refseq.exists():
        manifest["refseq_records"] = [
            {"header": h, "length_nt": len(s)} for h, s in fasta_records(refseq)
        ]
    if download_errors:
        manifest["download_errors"] = download_errors

    if not args.skip_massive:
        try:
            manifest["massive_inventory"] = massive_inventory(out / "MSV000093843_ftp_inventory.json")
        except Exception as exc:
            manifest["massive_inventory_error"] = repr(exc)

    out.mkdir(parents=True, exist_ok=True)
    (out / "recovery_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
