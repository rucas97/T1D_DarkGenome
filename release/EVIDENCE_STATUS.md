# V2 evidence-status register

This register prevents archived or exploratory outputs from being mistaken for confirmed V2 evidence.

| Evidence item | Current status | Permitted interpretation in V2 |
|---|---|---|
| RefSeq NR_149097.1 transcript sequence | Pinned and sequence-checked | Reference transcript for sensitivity analysis |
| GENCODE v46 SIMALR transcripts | Pinned transcript FASTA; two transcript models | Annotation-specific reference models |
| Transcript-sense ORF reconstruction | Deterministic output with regression tests | Candidate ORFs only; not translation evidence |
| GENCODE candidate set | 9 ORFs; 1,170 8–15mer rows; 962 unique sequences | Computational candidates |
| RefSeq candidate set | 5 ORFs; 594 windows; 422 unique sequences | Independent transcript-reference sensitivity set |
| Published Nanaware supplementary peptide tables | Extracted and compared by documented sequence-matching workflow | No matching strings in the tables inspected; not raw-spectrum evidence |
| Original preprint MassIVE comparison | Reported in V1; source files and exact matching implementation not present in reviewed repo snapshot | Provenance unresolved; do not claim independently reproduced |
| Archived 19-donor expression table | Derived CSV exists; 19/19 positive; mean approximately +5.06 log2FC | Historical reported output only |
| Archived DESeq2 estimate | V1/repository finding log reports +6.31, adjusted p 2.9e-45 | Historical reported output only; raw-count/model reconstruction incomplete |
| Legacy six-frame HLA predictions | Based on obsolete candidate generation | Excluded from V2 claims |
| Comet/Sage raw-spectrum pilot | Exploratory; scoring/FDR and positive-control recovery unresolved | Excluded from primary V2 conclusions |
| T1D specificity | Not established | Do not claim |
| Macrophage origin in bulk islet data | Not established | Do not claim |
| Natural translation | Not established | Do not claim |
| Natural HLA presentation | Not established | Do not claim |
| T-cell recognition / autoantigen status | Not established | Do not claim |
| Causal SIMALR mechanism at TNFAIP3 locus | Not established | Do not claim |

## Key interpretation boundary

Zero sequence matches against published assigned peptide strings is a bounded negative result. It is not evidence that SIMALR cannot be translated, that SIMALR-derived peptides are never presented, or that no unassigned spectra could contain such peptides.
