# Supplementary materials guide

The V2 supplement should be assembled from the following versioned repository assets. Do not add legacy HLA-prediction or raw-spectrum pilot outputs to the V2 main supplement as if they were validated.

## Supplementary tables

- **Table S1 — SIMALR transcript reference models.** RefSeq NR_149097.1 and GENCODE v46 ENST00000417932.1 / ENST00000689325.1; lengths, accession versions, orientation and source hashes. Supporting documents: `docs/SIMALR_TRANSCRIPT_REFERENCE_AUDIT.md`, `docs/SIMALR_GENCODE_V46_TRANSCRIPT_SENSE_ORF_SCREEN.md`.
- **Table S2 — Transcript-sense candidate ORFs.** `results/orfs/SIMALR_GENCODE_v46_transcript_sense.tsv`. The RefSeq ORF table is separately described in `docs/REFSEQ_TRANSCRIPT_SENSE_ORF_SCREEN.md`.
- **Table S3 — GENCODE peptide-table comparison summary.** `results/immunopeptidomics/PMC12624573_GENCODE_comparison_summary.tsv`.
- **Table S4 — RefSeq peptide-table comparison summary.** `results/immunopeptidomics/PMC12624573_RefSeq_comparison_summary.tsv`.
- **Table S5 — Expression analysis provenance and status.** Do not use archived per-donor output as a reproduced analysis. See `docs/PRIMARY_EXPRESSION_ANALYSIS_REVIEW.md`.

## Supplementary methods / notes

- Transcript-sense ORF definition and annotation sensitivity: `docs/SIMALR_GENCODE_V46_TRANSCRIPT_SENSE_ORF_SCREEN.md`, `docs/REFSEQ_TRANSCRIPT_SENSE_ORF_SCREEN.md`.
- Published immunopeptidomics extraction and comparison: `docs/PMC12624573_SIMALR_IMMUNOPEPTIDOME_REANALYSIS.md`.
- Historical MassIVE provenance discrepancy: `docs/IMMUNOPEPTIDOMICS_PROVENANCE_DISCREPANCY.md`.
- Expression source-code and reproducibility review: `docs/PRIMARY_EXPRESSION_ANALYSIS_REVIEW.md`.

## Data handling

Source supplementary workbooks are third-party materials. Cite the original article and retain source URLs/checksums in the reconstruction manifests. Do not redistribute large source files unless their licence and repository terms permit. Each derived table should retain its generation script, source identifier, and software requirements.

## Not included as validated V2 evidence

- Six-frame ORF-derived HLA predictions.
- Provisional Comet/Sage candidate spectrum assignments.
- The V1 MassIVE 7,507-peptide / 4,474-candidate comparison as an independently reproduced result.
- Legacy motif, chromatin, GWAS-proximity, or T1D-specificity claims that are not directly supported by the revised scope.
