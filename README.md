# SIMALR / T1D Dark Genome — V2 research package

**Status: DRAFT FOR SCIENTIFIC AND AUTHOR REVIEW. Not ready for Research Square upload.**

This repository contains the version-controlled reassessment package for the SIMALR preprint. The revision is intentionally conservative: transcript-oriented ORF reconstruction and comparison with published peptide tables are reported separately from translation, natural presentation, immune recognition, and disease causality.

## V2 manuscript
- [Draft manuscript (PDF)](release/SIMALR_V2_manuscript_DRAFT.pdf)
- [Editable manuscript source](release/SIMALR_V2_manuscript_DRAFT.md)
- [V1-to-V2 change log](release/V1_TO_V2_CHANGELOG.md)
- [Evidence-status register](release/EVIDENCE_STATUS.md)
- [Supplementary-materials guide](release/SUPPLEMENTARY_MATERIALS.md)
- [Figure legends and source mapping](release/FIGURE_LEGENDS.md)
- [Release manifest](release/RELEASE_MANIFEST.md)

## Revised interpretation
The corrected GENCODE v46 transcript-sense screen identifies nine candidate ORFs and 962 unique overlapping 8-15-aa peptide sequences. No exact full-sequence, contiguous-subsequence, I/L-equivalent, or exact 9-mer-core matches were found against the published peptide tables inspected from Nanaware et al. This is a comparison against already assigned peptide strings, not a raw-spectrum re-search. It cannot establish absence of translation or natural presentation.

The proposed micropeptide-mediated antigen hypothesis is **not supported by the evidence currently available**. It is not claimed to be biologically impossible or definitively disproven.

## Critical verification boundary
The expression-analysis review identifies unresolved sample mapping, pairing, filtering, and annotation assumptions. The archived 19-donor table and reported DESeq2 coefficient are retained as historical derived outputs, but the raw-count/sample-sheet reconstruction has not yet been independently completed. These values are not promoted to independently reproduced V2 findings.

The original preprint's reported MassIVE comparison also has a provenance gap in the tracked repository. A separate public-supplement comparison is documented and reproducible at the sequence-table level, with limitations stated in the manuscript.

## Repository map
- `docs/` scientific audit, provenance, transcript and dataset reviews.
- `data/reference/` pinned transcript reference sequence(s).
- `scripts/` original exploratory scripts and reconstruction code.
- `scripts/reconstruction/` transcript, peptide, GEO and immunopeptidomics utilities.
- `results/orfs/` candidate ORF tables.
- `results/immunopeptidomics/` comparison summaries and derived outputs.
- `results/tables/` historical analysis tables and findings log.
- `results/figures/` existing mixed-generation figure exports; see release figure status.
- `release/` V2 manuscript, figures and submission-package documentation.

Do not treat every historical output in `results/` as a V2 result. See the evidence-status register. Third-party raw data remain at their original repositories unless redistribution is permitted.

Preprint V1: https://www.researchsquare.com/article/rs-11454023/latest
Revision branch: https://github.com/rucas97/T1D_DarkGenome/tree/simalr-revision-2027
