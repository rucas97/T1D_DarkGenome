# Figure legends and source mapping

The three SVG figures in `release/figures/` are newly generated V2 draft figures. Existing files in `results/figures/` are preserved historical outputs; they are not automatically approved for V2.

## Figure 1. Transcript-sense SIMALR ORF candidates
`release/figures/figure1_transcript_orfs.svg`. Schematic of the two GENCODE v46 transcript models and nine complete transcript-sense ORF candidates. Coordinates are transcript coordinates. Nested candidates are retained. ORF enumeration is computational and does not demonstrate translation. Source table: `results/orfs/SIMALR_GENCODE_v46_transcript_sense.tsv`.

## Figure 2. Comparison with published peptide tables
`release/figures/figure2_peptide_table_comparison.svg`. Eight published peptide-table categories and zero sequence matches under exact full-sequence, contiguous-subsequence, I/L-equivalent, and exact 9-mer-core comparisons. This is a comparison against assigned peptide strings, not a raw-spectrum re-search.

## Figure 3. Evidence ladder
`release/figures/figure3_evidence_ladder.svg`. Separates computational ORF candidates from translation, processing, HLA presentation, T-cell recognition, and disease relevance. Only ORF enumeration and published-table string comparison were assessed in this package.

## Historical figures retained
`results/figures/` includes Figure6 composite, per-donor expression plots, phyloP, chromatin, enrichment and pathway figures. Their source data, model assumptions and interpretation must be rechecked before use. The per-donor expression figure inherits the unresolved expression reconstruction status.
