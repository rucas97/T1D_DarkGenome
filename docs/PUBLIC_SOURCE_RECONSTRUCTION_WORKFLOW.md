# Public-source reconstruction workflow: next execution sequence

**Branch:** `simalr-revision-2027`  
**Status:** scripts and tests authored; not executed in a local or CI runtime yet.

## Why this route

The user has authorized continuation without local copies of the original MassIVE exports. The reconstruction therefore starts from independently obtainable public sources. It must not pretend to reproduce the historical 7,507/4,474 analysis until the original inputs or a fully equivalent source export are recovered.

## Stage A — Recover transcript reference inputs

Run:

```bash
python scripts/reconstruction/recover_simalr_references.py --outdir data/reference/simalr_recovery
```

The script attempts to retrieve:
- GENCODE v46 lncRNA transcript FASTA;
- GENCODE v46 annotation GTF;
- RefSeq NR_149097.1 FASTA;
- a recursive anonymous FTP inventory for MassIVE MSV000093843.

It extracts GENCODE records and GTF features for ENSG00000226004 and writes a SHA-256 recovery manifest. If the GENCODE FASTA has no record for the gene ID, stop and inspect the release file and transcript identifier mapping rather than substituting the current RefSeq transcript.

MassIVE FTP inventory is metadata-only: no raw spectra are downloaded automatically. The inventory script records file paths and sizes where the FTP server exposes them. If anonymous FTP is unavailable or incomplete, record the error and do not infer that the dataset contains no files.

## Stage B — Reconstruct transcript-sense ORFs

After verifying the GENCODE records and sequence orientation:

```bash
python scripts/reconstruction/transcript_sense_orf_finder.py \
  --fasta data/reference/simalr_recovery/SIMALR_GENCODE_v46.fa \
  --output results/orfs/SIMALR_GENCODE_v46_transcript_sense.tsv \
  --min-aa 8
```

Run the same workflow on RefSeq NR_149097.1 as a separate sensitivity analysis. Do not merge transcript isoforms or annotation sources without retaining their identities. The current ORF finder reports complete ATG-to-stop ORFs only; incomplete ORFs and alternative start codons require separate prespecified sensitivity analyses.

## Stage C — Build peptide windows and compare to observed ligands

```bash
python scripts/reconstruction/build_candidate_peptides.py \
  --orfs results/orfs/SIMALR_GENCODE_v46_transcript_sense.tsv \
  --output results/immunopeptidomics/SIMALR_GENCODE_v46_8_15mers.tsv \
  --min-length 8 --max-length 15
```

Once an observed peptide export is recovered or independently obtained, inspect its schema and select the correct peptide column explicitly:

```bash
python scripts/reconstruction/compare_peptide_lists.py \
  --observed data/immunopeptidomics/observed_ligands.tsv \
  --observed-column peptide_sequence \
  --candidates results/immunopeptidomics/SIMALR_GENCODE_v46_8_15mers.tsv \
  --candidate-column peptide \
  --output-prefix results/immunopeptidomics/SIMALR_GENCODE_v46
```

The comparison produces distinct outputs for:
- exact full-sequence matches;
- exact candidate-as-subsequence matches within longer HLA-II ligands;
- I/L-equivalent matches, because leucine and isoleucine are generally isobaric in conventional tandem MS;
- one-substitution matches between candidate 9-aa core windows and every 9-aa window within observed ligands.

The one-substitution report is exploratory only. It must not be presented as a detected peptide. Its chance-match rate should be estimated using composition-preserving decoys or a suitable empirical null before interpretation.

## Stage D — MassIVE file selection

The MassIVE FTP base path convention is documented by MassIVE tooling as `ftp://massive-ftp.ucsd.edu/v01/MSV000093843`. Inspect the inventory for:
- `search/` or `result/` identification exports;
- `peak/` or `ccms_peak/` peak lists;
- `raw/` vendor spectra;
- `ccms_parameters/params.xml`;
- control/isotype and sample/fraction metadata.

Do not bulk-download all raw vendor files until their availability, total size, and license are known. Prefer peak lists or mzML where suitable. Preserve sample/fraction mappings and control data.

## Stage E — Reproducibility gates

Before any biological conclusion:
1. Run all unit tests in a clean Python environment.
2. Record Python version, exact command, commit SHA, input checksums, output checksums, and logs.
3. Manually inspect the extracted transcript sequences and compare their exon structure with GENCODE v46 GTF.
4. Confirm the observed-peptide export's source, search database, FDR, controls, and sequence normalization.
5. Keep historical manuscript result, corrected transcript-sense reanalysis, and custom spectrum re-search as separate result classes.

## Current status

No source sequence or MassIVE file has yet been downloaded or analysed by these scripts. The new scripts and tests are committed but remain unexecuted. No corrected ORF count, peptide match, detection, or non-detection is claimed.


## 6. Automated code validation

A GitHub Actions workflow was added at `.github/workflows/simalr-reconstruction-tests.yml`. Run **51856670419** completed successfully on 2026-12-26. The job ran the complete `python -m unittest discover -s tests -p "test_*.py" -v` suite using Python 3.11. All test steps completed successfully.

This validates the tested parsing, ORF enumeration, candidate-window, peptide normalization/matching helper behavior under the synthetic unit tests. It does **not** validate data retrieval from GENCODE, NCBI, or MassIVE, and it does not constitute a biological result or an execution of the complete reconstruction against real project data.
