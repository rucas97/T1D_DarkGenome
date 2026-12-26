# V1 → V2 change log

**Status:** proposed changes; reconcile against the exact V1 PDF and author metadata before submission.

## Main scientific changes

1. **Title and framing:** replace the affirmative micropeptide/antigen framing with a transcript-level reassessment. The V2 draft does not state that SIMALR is a validated protein-coding transcript.
2. **Transcript orientation:** use transcript-sense cDNA in three frames. Do not treat reverse-complement ORFs of a transcript-oriented FASTA as a second SIMALR translation orientation merely because the genomic locus is on the minus strand.
3. **Candidate ORF set:** replace legacy six-frame candidate counts with the pinned GENCODE v46 transcript-sense screen (nine ORFs; 1,170 overlapping 8–15-aa windows; 962 unique sequences). Retain RefSeq NR_149097.1 as a sensitivity reference (five ORFs; 594 windows; 422 unique sequences).
4. **Immunopeptidomics:** distinguish the original preprint's reported MassIVE analysis (not independently reproducible from the tracked repository snapshot) from the new comparison against published Nanaware et al. supplementary peptide tables.
5. **Negative-result language:** report zero sequence matches only within the published assigned peptide strings and matching modes actually inspected. Do not infer absence of translation or natural HLA presentation.
6. **HLA prediction:** do not transfer legacy six-frame prediction counts or binders to the corrected transcript-sense ORF set. They are not validated V2 results.
7. **Expression:** retain the legacy 19-donor and DESeq2 values as archived historical outputs only. The raw-count/sample-sheet reconstruction must be completed before those numerical estimates can be described as independently reproduced.
8. **Disease and locus interpretation:** do not claim T1D specificity, macrophage origin in bulk islet RNA-seq, direct NF-κB/STAT3 regulation, TNFAIP3-locus causality, or T-cell recognition without direct evidence.
9. **Raw-spectrum search:** provisional Comet/Sage work is not used as primary evidence because scoring/FDR validation and positive-control recovery have not been completed.

## Required before Research Square upload

- Recover the exact V1 PDF and compare the revised text line-by-line.
- Restore exact author order, affiliations, corresponding-author details, funding, competing interests, ethics statements, and contribution statements.
- Verify all references and complete the GSE251911 source-study citation.
- Complete and archive the GEO sample sheet and expression rerun, or remove all unverified numerical expression estimates from the manuscript.
- Generate final figure panels from the V2-approved data and ensure legends match the final files.
- Check all supplementary files, file names, captions, and references in the manuscript.
- Upload as a revision of the existing Research Square record if the platform supports it; do not create a duplicate record unless required.
