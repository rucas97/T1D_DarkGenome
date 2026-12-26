#!/usr/bin/env python3
"""Build a deduplicated target FASTA for the SIMALR HLA-II spectral search.

Inputs are a pinned human Swiss-Prot FASTA, SIMALR ORF table, GENCODE v46
lncRNA transcript FASTA, MZID identification files, and versioned cRAP FASTAs.
The lncRNA background is a deterministic length/composition-matched sample of
complete transcript-sense ORFs, not a reverse-complement translation.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

AA = "ACDEFGHIKLMNPQRSTVWY"
CODON_TABLE = {
    "TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L",
    "ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V",
    "TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P",
    "ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A",
    "TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q",
    "AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E",
    "TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R",
    "AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G",
}
STOP = {"TAA", "TAG", "TGA"}


def open_text(path):
    path = Path(path)
    return gzip.open(path, "rt", encoding="utf-8", errors="replace") if path.suffix == ".gz" else path.open("r", encoding="utf-8", errors="replace")


def read_fasta(path):
    header = None
    chunks = []
    with open_text(path) as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(chunks).upper()
                header, chunks = line[1:], []
            elif header is not None:
                chunks.append("".join(line.split()))
    if header is not None:
        yield header, "".join(chunks).upper().replace("U", "T")


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def aa_frequency(sequence):
    n = max(len(sequence), 1)
    return [sequence.count(aa) / n for aa in AA]


def js_divergence(p, q):
    middle = [(x + y) / 2 for x, y in zip(p, q)]
    def kl(a, b):
        total = 0.0
        for x, y in zip(a, b):
            if x > 0:
                total += x * math.log2(x / y)
        return total
    return 0.5 * kl(p, middle) + 0.5 * kl(q, middle)


def enumerate_orfs(sequence, min_aa=8, max_aa=80):
    seq = sequence.upper().replace("U", "T")
    for frame in range(3):
        starts = []
        for pos in range(frame, len(seq) - 2, 3):
            codon = seq[pos:pos + 3]
            if codon not in CODON_TABLE:
                starts = []
                continue
            if codon == "ATG":
                starts.append(pos)
            if codon in STOP:
                for start in starts:
                    peptide = "".join(CODON_TABLE[seq[i:i + 3]] for i in range(start, pos, 3))
                    if min_aa <= len(peptide) <= max_aa:
                        yield {
                            "start_nt": start + 1,
                            "end_nt_inclusive": pos + 3,
                            "frame": frame + 1,
                            "length_aa": len(peptide),
                            "peptide_aa": peptide,
                        }
                starts = []


def read_mzid_auxiliary(mzid_dir, human_by_id):
    auxiliary = {}
    sources = defaultdict(set)
    mzid_reports = []
    for path in sorted(Path(mzid_dir).glob("*.mzid")):
        try:
            root = ET.parse(path).getroot()
        except Exception as exc:
            mzid_reports.append({"file": path.name, "status": "parse_error", "error": str(exc)})
            continue
        db_count = 0
        search_dbs = []
        for el in root.iter():
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "SearchDatabase":
                search_dbs.append({
                    "id": el.attrib.get("id"),
                    "name": next(((x.text or "").strip() for x in el if x.tag.rsplit("}", 1)[-1] == "DatabaseName"), ""),
                    "numDatabaseSequences": el.attrib.get("numDatabaseSequences"),
                })
            elif tag == "DBSequence":
                db_count += 1
                accession = el.attrib.get("accession", "")
                sequence = ""
                for child in el:
                    if child.tag.rsplit("}", 1)[-1] == "Seq":
                        sequence = (child.text or "").strip().upper()
                        break
                if sequence and (accession not in human_by_id or human_by_id.get(accession) != sequence):
                    key = (accession, sequence)
                    auxiliary[key] = sequence
                    sources[key].add(path.name)
        mzid_reports.append({
            "file": path.name,
            "status": "parsed",
            "dbsequence_count": db_count,
            "search_databases": search_dbs,
        })
    records = []
    for index, ((accession, sequence), source_files) in enumerate(sorted(auxiliary.items()), 1):
        records.append({
            "id": f"AUX_{index:05d}",
            "category": "MZID_auxiliary",
            "original_id": accession,
            "header": accession,
            "sequence": sequence,
            "source": ";".join(sorted(source_files)),
        })
    return records, mzid_reports


def add_record(unique, record):
    seq = record["sequence"].upper()
    if not seq or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for ch in seq):
        return
    key = seq
    if key not in unique:
        unique[key] = {"sequence": seq, "aliases": []}
    unique[key]["aliases"].append(record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--human-fasta", type=Path, required=True)
    parser.add_argument("--orfs-tsv", type=Path, required=True)
    parser.add_argument("--lncrna-fasta", type=Path, required=True)
    parser.add_argument("--mzid-dir", type=Path, required=True)
    parser.add_argument("--crap-dir", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--background-per-candidate", type=int, default=500)
    parser.add_argument("--background-max-aa", type=int, default=80)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    human = []
    human_by_id = {}
    for header, sequence in read_fasta(args.human_fasta):
        if not sequence:
            continue
        accession = header.split()[0]
        human_by_id[accession] = sequence
        human.append({"id": accession, "category": "human_SwissProt_2019_02", "original_id": accession, "header": header, "sequence": sequence, "source": args.human_fasta.name})

    candidates = []
    with args.orfs_tsv.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            seq = row["peptide_aa"].strip().upper()
            candidates.append({
                "id": f"SIMALR_ORF_{len(candidates)+1:02d}",
                "category": "SIMALR",
                "original_id": row["transcript_id"],
                "header": row["transcript_id"],
                "sequence": seq,
                "source": f"nt={row['start_nt']}-{row['end_nt_inclusive']};frame={row['frame']};aa={row['length_aa']}",
                "transcript_id": row["transcript_id"],
                "start_nt": row["start_nt"],
                "end_nt_inclusive": row["end_nt_inclusive"],
                "frame": row["frame"],
            })
    candidate_sequences = {x["sequence"] for x in candidates}
    candidate_freqs = {x["id"]: aa_frequency(x["sequence"]) for x in candidates}
    candidate_lengths = {x["id"]: len(x["sequence"]) for x in candidates}

    auxiliary, mzid_reports = read_mzid_auxiliary(args.mzid_dir, human_by_id)

    contaminant_records = []
    contaminant_files = []
    for path in sorted(Path(args.crap_dir).glob("*")):
        if not path.is_file() or not (path.name.lower().endswith(".fasta") or path.name.lower().endswith(".fasta.gz")):
            continue
        file_count = 0
        for header, sequence in read_fasta(path):
            if sequence:
                contaminant_records.append({
                    "id": f"CRAP_{len(contaminant_records)+1:04d}",
                    "category": "cRAP_contaminant",
                    "original_id": header.split()[0],
                    "header": header,
                    "sequence": sequence,
                    "source": path.name,
                })
                file_count += 1
        contaminant_files.append({"file": path.name, "records": file_count, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})

    # Keep the best matching background ORF per transcript for each SIMALR ORF.
    best_by_transcript = {candidate["id"]: {} for candidate in candidates}
    seen_background_sequences = set()
    total_background_orf_rows = 0
    eligible_background_transcripts = 0
    for header, nucleotide_sequence in read_fasta(args.lncrna_fasta):
        transcript_id = header.split()[0]
        if "ENSG00000226004" in header or "SIMALR" in header:
            continue
        eligible_background_transcripts += 1
        for orf in enumerate_orfs(nucleotide_sequence, min_aa=8, max_aa=args.background_max_aa):
            total_background_orf_rows += 1
            sequence = orf["peptide_aa"]
            if sequence in candidate_sequences or sequence in seen_background_sequences:
                continue
            seen_background_sequences.add(sequence)
            frequency = aa_frequency(sequence)
            for candidate in candidates:
                cid = candidate["id"]
                length_penalty = abs(len(sequence) - candidate_lengths[cid]) / max(candidate_lengths[cid], 1)
                score = length_penalty + js_divergence(frequency, candidate_freqs[cid])
                previous = best_by_transcript[cid].get(transcript_id)
                if previous is None or score < previous["score"]:
                    best_by_transcript[cid][transcript_id] = {
                        "score": score,
                        "transcript_id": transcript_id,
                        "sequence": sequence,
                        "start_nt": orf["start_nt"],
                        "end_nt_inclusive": orf["end_nt_inclusive"],
                        "frame": orf["frame"],
                        "length_aa": orf["length_aa"],
                        "matched_candidate": cid,
                    }

    selected_background = {}
    background_selection_rows = []
    for candidate in candidates:
        cid = candidate["id"]
        selected = sorted(best_by_transcript[cid].values(), key=lambda x: (x["score"], x["transcript_id"]))[:args.background_per_candidate]
        for item in selected:
            seq = item["sequence"]
            if seq not in selected_background:
                selected_background[seq] = {
                    "id": f"BG_LNCRNA_{len(selected_background)+1:05d}",
                    "category": "matched_lncRNA_ORF",
                    "original_id": item["transcript_id"],
                    "header": item["transcript_id"],
                    "sequence": seq,
                    "source": f"nt={item['start_nt']}-{item['end_nt_inclusive']};frame={item['frame']};matched={cid};score={item['score']:.6f}",
                }
            background_selection_rows.append(item)

    all_records = human + auxiliary + candidates + list(selected_background.values()) + contaminant_records
    unique = {}
    for record in all_records:
        add_record(unique, record)

    fasta_path = args.outdir / "SIMALR_target_decoy_search_targets.fasta"
    mapping_path = args.outdir / "SIMALR_target_database_mapping.tsv"
    with fasta_path.open("w", encoding="utf-8") as fasta, mapping_path.open("w", encoding="utf-8", newline="") as mapping:
        writer = csv.DictWriter(mapping, fieldnames=["target_id", "category", "original_id", "header", "length_aa", "sequence_sha256", "source"], delimiter="\t")
        writer.writeheader()
        for index, (sequence, bundle) in enumerate(sorted(unique.items(), key=lambda x: hashlib.sha256(x[0].encode()).hexdigest()), 1):
            target_id = f"T{index:07d}"
            fasta.write(f">{target_id}\n")
            for i in range(0, len(sequence), 60):
                fasta.write(sequence[i:i+60] + "\n")
            seq_hash = sha256_text(sequence)
            for alias in bundle["aliases"]:
                writer.writerow({
                    "target_id": target_id,
                    "category": alias["category"],
                    "original_id": alias["original_id"],
                    "header": alias["header"],
                    "length_aa": len(sequence),
                    "sequence_sha256": seq_hash,
                    "source": alias["source"],
                })

    background_path = args.outdir / "SIMALR_matched_lncRNA_background_ORFs.tsv"
    with background_path.open("w", encoding="utf-8", newline="") as handle:
        fields = ["matched_candidate", "transcript_id", "start_nt", "end_nt_inclusive", "frame", "length_aa", "score", "sequence"]
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in background_selection_rows:
            writer.writerow(row)

    summary = {
        "human_fasta": str(args.human_fasta),
        "human_sequence_records": len(human),
        "human_fasta_sha256": hashlib.sha256(args.human_fasta.read_bytes()).hexdigest(),
        "mzid_files": mzid_reports,
        "mzid_auxiliary_unique_sequences": len(auxiliary),
        "mzid_auxiliary_accessions": [x["original_id"] for x in auxiliary],
        "candidate_simalr_orfs": len(candidates),
        "candidate_orf_lengths_aa": [len(x["sequence"]) for x in candidates],
        "lncrna_transcripts_scanned": eligible_background_transcripts,
        "lncrna_complete_orf_rows": total_background_orf_rows,
        "lncrna_unique_orf_sequences": len(seen_background_sequences),
        "matched_background_per_candidate": args.background_per_candidate,
        "matched_background_unique_sequences": len(selected_background),
        "contaminant_files": contaminant_files,
        "contaminant_input_records": len(contaminant_records),
        "combined_unique_target_sequences": len(unique),
        "original_mzid_database_sequence_count": 42484,
        "combined_fasta": str(fasta_path),
        "combined_fasta_bytes": fasta_path.stat().st_size,
        "combined_fasta_sha256": hashlib.sha256(fasta_path.read_bytes()).hexdigest(),
        "mapping_tsv": str(mapping_path),
        "mapping_tsv_sha256": hashlib.sha256(mapping_path.read_bytes()).hexdigest(),
        "interpretation": "Reconstructed proxy database: 2019_02 human Swiss-Prot plus MZID-observed auxiliary proteins, matched lncRNA ORFs, and versioned cRAP contaminants. Not the exact 20190409 FASTA.",
    }
    (args.outdir / "SIMALR_target_database_build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("human_sequence_records", "mzid_auxiliary_unique_sequences", "candidate_simalr_orfs", "lncrna_complete_orf_rows", "lncrna_unique_orf_sequences", "matched_background_unique_sequences", "contaminant_input_records", "combined_unique_target_sequences", "combined_fasta_sha256")}, indent=2))


if __name__ == "__main__":
    main()
