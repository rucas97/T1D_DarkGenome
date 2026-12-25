# SIMALR comparison with MassIVE mzIdentML pilot identifications

**Scope:** four publicly retrievable Set1 MZID files from MassIVE MSV000093843: islet DP, DQ, DR, and blank. This is a comparison of the peptide sequences assigned by the original Mascot/Proteome Discoverer search, not a search of raw spectra.

## Input and search provenance

- Candidate set: 962 unique 8–15mer sequences derived from the nine complete transcript-sense SIMALR ORFs in GENCODE v46.
- Original MZID files: four Set1 pilot files.
- Original search software: Mascot in Proteome Discoverer 2.1.1.21; Scaffold 5.2.2.
- Original search database: SwissProt_Human_20190409_v31.fasta, reported as 42,484 sequences.
- Original search modifications: variable methionine oxidation (+15.994915 Da) and pyroglutamate (-17.026548 Da); neither was marked fixed.
- The original search database did not include the reconstructed SIMALR ORFs, so these MZID results cannot establish that SIMALR-derived peptides were absent from the underlying spectra.

## Results

| MZID file | PSM items | Pass-threshold PSMs | Unique observed peptides | Exact matches | Candidate subsequence pairs | I/L-equivalent full matches | Exact 9mer core matches |
|---|---:|---:|---:|---:|---:|---:|---:|
| Islet Set1 DP_3 | 1,173 | 327 | 220 | 0 | 0 | 0 | 0 |
| Islet Set1 DQ_4 | 1,110 | 391 | 242 | 0 | 0 | 0 | 0 |
| Islet Set1 DR_2 | 1,445 | 499 | 354 | 0 | 0 | 0 | 0 |
| Islet Set1 blank_1 | 997 | 244 | 194 | 0 | 0 | 0 | 0 |
| **Total PSMs** | **4,725** | **1,461** | **599 combined unique** | **0** | **0** | **0** | **0** |

No exact sequence matches, candidate-as-subsequence matches, I/L-equivalent full-sequence matches, or exact 9mer-core matches were found among pass-threshold MZID peptide assignments in these four files.

## Interpretation

This is a reproducible negative comparison against the four pilot MZID identification lists. It is consistent with the earlier supplementary-table comparison, but it is not an independent raw-spectrum test: the original database was Swiss-Prot-only and did not contain the SIMALR ORF candidates. A peptide absent from the original search database could not have been assigned as a SIMALR product by that original search.

The next experimental-computational test is the separate Comet re-search in which SIMALR ORFs are explicitly present in the target-decoy search database alongside the human proteome, observed auxiliary sequences, contaminants, and matched lncRNA ORF controls. These four MZID files are only the Set1 pilot; the full MassIVE inventory contains 52 MZID files and must be evaluated separately before any dataset-wide conclusion.
