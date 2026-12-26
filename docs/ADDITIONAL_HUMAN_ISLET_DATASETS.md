# Additional human-islet datasets relevant to SIMALR

## GSE270484 — T1D donor islet Patch-seq

NCBI GEO identifies GSE270484 as Patch-seq data from T1D donor islets and non-diabetic matched controls. Individual GEO sample records describe human donor islet cells profiled with Smart-seq2, aligned to GRCh38 with STAR, and quantified with htseq-count. Raw sequencing reads are linked through SRA; the individual records reviewed did not provide a processed supplementary count file.

Examples inspected:
- GSM8343805: T1D donor islet cell, Smart-seq2, GRCh38.
- GSM8344171: non-diabetic donor islet cell, Smart-seq2, GRCh38.

This resource is potentially useful as an independent, disease-context expression check, but it must be treated cautiously:
1. Patch-seq samples are individual islet cells; cell identity and donor-level replication must be reconstructed from the full sample metadata and source publication.
2. It is not a macrophage-specific dataset. It cannot establish macrophage-restricted SIMALR expression.
3. It is not the same cohort or protocol as GSE251911 cytokine-treated primary islets.
4. Before differential expression, verify donor matching, cell labels, sequencing batch, library quality, and the actual number of independent donors/cells in each group. Cells are not independent biological replicates.
5. SIMALR/LINC02528 may be low abundance and susceptible to dropout in single-cell or low-input Smart-seq data. A zero count is not evidence of biological absence.

A later JCI study also cites GSE270484 among its raw sequencing resources. This supports the dataset's continued relevance but does not substitute for reproducing its sample-level analysis.

## GSE254985 / PRJNA1072975 — cytokine-treated islet CITE-seq and immunopeptidomics study

The associated 2025 Cell Reports study, “The antigen presentation landscape of cytokine-stressed human pancreatic islets” (DOI 10.1016/j.celrep.2025.115927), reports more than 4,300 naturally processed islet peptides presented by 60 MHC molecules, including MHC-I and MHC-II analyses. It is a high-value external resource for checking whether any transcript-sense SIMALR candidates occur among observed ligands.

Important constraints:
- The paper's reported peptide universe is not itself a downloadable sequence list; recover the supplementary tables or MassIVE identification exports before matching.
- Preserve HLA class, donor/sample, modification, FDR, and peptide-spectrum evidence when available.
- An exact sequence match is evidence of an observed ligand sequence, not automatically proof that SIMALR is its source. Search the human proteome and alternative transcript/ORF databases for shared sequences.
- An absent match is interpretable only after confirming that the relevant search database included the candidate SIMALR ORFs and that the exported result list is complete.
- The study's 48-hour cytokine exposure differs from GSE251911's 24-hour IL-1β + IFN-γ treatment. Do not describe them as identical experimental conditions.

## Execution status

A separate GitHub Actions workflow, `.github/workflows/simalr-public-reconstruction.yml`, now performs a pinned-reference retrieval and transcript-sense ORF/peptide-window reconstruction on the revision branch. It uploads input references, SHA-256 manifest, ORF catalogues, and candidate peptide windows as a temporary workflow artifact. The first run is tracked at:

https://github.com/rucas97/T1D_DarkGenome/actions/runs/51856917322

At the time this document was authored, the run was queued. No real-data output is claimed until the run completes successfully and the artifact is inspected.
