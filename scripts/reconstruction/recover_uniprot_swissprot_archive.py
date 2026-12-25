#!/usr/bin/env python3
"""Download the archived 2019_03 Swiss-Prot-only bundle and recover human FASTA sequences.

The official UniProt release directory exposes a Swiss-Prot-only tarball. This
script extracts only the Swiss-Prot FASTA and alternative-splice FASTA members,
filters human sequences, and compares the resulting sequence count with the
42,484 entries recorded in the MassIVE mzIdentML files. The archive itself is
temporary and is not uploaded as a workflow artifact.
"""
import argparse
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

BASE_URL = "https://ftp.uniprot.org/pub/databases/uniprot/previous_releases"
TARGET_COUNT = 42484


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_human_fasta(stream):
    records = []
    header = None
    chunks = []
    def save():
        if header and ("OX=9606" in header or "Homo sapiens" in header or "_HUMAN" in header):
            seq = "".join(chunks).replace(" ", "").upper()
            if seq:
                records.append((header, seq))
    for raw in stream:
        line = raw.decode("utf-8", "replace").rstrip() if isinstance(raw, bytes) else raw.rstrip()
        if line.startswith(">"):
            save()
            header = line
            chunks = []
        elif header:
            chunks.append(line.strip())
    save()
    return records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outdir", type=Path, required=True)
    p.add_argument("--workdir", type=Path, default=Path("/tmp/uniprot-sprot-archive"))
    p.add_argument("--release", default="2019_03", choices=["2019_02", "2019_03", "2019_04"])
    a = p.parse_args()
    a.outdir.mkdir(parents=True, exist_ok=True)
    a.workdir.mkdir(parents=True, exist_ok=True)
    url = f"{BASE_URL}/release-{a.release}/knowledgebase/uniprot_sprot-only{a.release}.tar.gz"
    report = {"url": url, "release": a.release, "target_sequence_count_from_mzid": TARGET_COUNT, "status": "unresolved"}
    archive = a.workdir / f"uniprot_sprot-only{a.release}.tar.gz"
    try:
        proc = subprocess.run([
            "curl", "--fail", "--location", "--silent", "--show-error",
            "--retry", "5", "--retry-delay", "5", "--retry-all-errors",
            "--connect-timeout", "30", "--max-time", "1800",
            "--output", str(archive), url,
        ], capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"curl failed ({proc.returncode}): {proc.stderr[-2000:]}")
        report["archive_bytes"] = archive.stat().st_size
        report["archive_sha256"] = sha256(archive)

        with tarfile.open(archive, "r:gz") as tf:
            names = [m.name for m in tf.getmembers() if m.isfile()]
            report["archive_member_count"] = len(names)
            report["fasta_members"] = [n for n in names if "fasta" in n.lower() and ("sprot" in n.lower())]
            canonical_members = [n for n in report["fasta_members"] if "varsplic" not in n.lower() and "human" not in n.lower()]
            human_members = [n for n in report["fasta_members"] if "human" in n.lower() and "varsplic" not in n.lower()]
            isoform_members = [n for n in report["fasta_members"] if "varsplic" in n.lower()]
            canonical_member = human_members[0] if human_members else (canonical_members[0] if canonical_members else None)
            if not canonical_member:
                raise RuntimeError("No Swiss-Prot canonical FASTA member found in archive")
            chosen = [canonical_member] + isoform_members[:1]
            report["selected_members"] = chosen
            all_records = []
            for idx, name in enumerate(chosen):
                member = tf.getmember(name)
                src = tf.extractfile(member)
                if src is None:
                    raise RuntimeError(f"Could not read archive member {name}")
                data = src.read()
                if name.lower().endswith(".gz"):
                    data = gzip.decompress(data)
                records = read_human_fasta(io.BytesIO(data))
                report.setdefault("member_counts", {})[name] = {
                    "member_bytes": len(data),
                    "human_records": len(records),
                }
                all_records.extend(records)

        seen = set()
        unique = []
        for header, seq in all_records:
            key = (header.split()[0], seq)
            if key not in seen:
                seen.add(key)
                unique.append((header, seq))
        fasta = a.outdir / f"SwissProt_Human_{a.release}_canonical_plus_isoforms.fasta"
        with fasta.open("w", encoding="utf-8") as out:
            for header, seq in unique:
                out.write(header + "\n")
                for i in range(0, len(seq), 60):
                    out.write(seq[i:i+60] + "\n")
        report.update({
            "canonical_and_isoform_records": len(unique),
            "matches_mzid_database_sequence_count": len(unique) == TARGET_COUNT,
            "fasta_bytes": fasta.stat().st_size,
            "fasta_sha256": sha256(fasta),
            "fasta_path": str(fasta),
            "status": "recovered",
        })
    except Exception as exc:
        report["status"] = "download_or_parse_failed"
        report["error"] = f"{type(exc).__name__}: {exc}"
    (a.outdir / "uniprot_sprot_2019_03_archive_recovery.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("status", "archive_bytes", "archive_member_count", "fasta_members", "selected_members", "canonical_and_isoform_records", "matches_mzid_database_sequence_count", "error")}, indent=2))


if __name__ == "__main__":
    main()
