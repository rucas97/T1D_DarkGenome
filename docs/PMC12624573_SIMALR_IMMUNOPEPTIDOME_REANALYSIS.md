# SIMALR reanalysis against the published islet immunopeptidome

## Status and scope

A first sequence-level reanalysis was performed against the public supplementary workbooks for Nanaware et al., *The antigen presentation landscape of cytokine-stressed human pancreatic islets* (PMC12624573). The supplement package was recovered from the PMC Open Access S3 archive and passed the recovery script's file-integrity checks. The full automated extraction/comparison step has been added to `.github/workflows/simalr-public-reconstruction.yml`. Its first end-to-end CI run completed successfully; a subsequent parser correction was made after identifying that decimal points inside PTM mass shifts must not be mistaken for flanking-residue delimiters. The corrected workflow is being rerun.

This is a comparison against **published identified-peptide tables**, not a re-search of raw mass-spectrometry spectra.

## Candidate sequence set

The GENCODE v46 transcript-sense reconstruction contains two annotated SIMALR transcript models:

- SIMALR-201 / ENST00000417932.1 (573 nt)
- SIMALR-202 / ENST00000689325.1 (359 nt)

The three-frame, ATG-to-first-in-frame-stop ORF screen identified nine candidate ORFs (nested starts retained). The peptide-window generator produced 1,170 overlapping 8–15-aa rows, representing **962 unique candidate sequences** across the two transcript models. The independent RefSeq NR_149097.1 sensitivity set contains 594 window rows and **422 unique sequences**; those 422 are represented within the GENCODE candidate set.

These are computational ORF candidates only. They are not evidence of translation.

## Published peptide tables inspected

Supplementary Table 5 contains the islet-eluted peptide identifications:

| Fraction | Table rows | Unique normalized sequences |
|---|---:|---:|
| HLA-DR | 527 | 521 |
| HLA-DP | 59 | 55 |
| HLA-DQ | 192 | 190 |
| MHC-II combined (deduplicated across DR/DP/DQ) | 778 | 742 |
| MHC-I | 3,766 | 3,573 |

Additional independent supplement tables were also inspected:

- Supplementary Table 7, islet immunopeptidome PTM list: 2,015 parseable peptide rows; 948 unique base sequences after removal of flanking-residue notation and parenthesized modification-mass annotations. The parser treats decimal points inside mass-shift annotations (for example, +15.99) separately from the flanking-residue delimiters.
- Supplementary Table 8, Figure 4A peptide list: 1,112 rows; 1,111 unique sequences.
- Supplementary Table 8, HPAP eluted-peptide list: 583 rows; 553 unique sequences.

Counts refer to rows or unique normalized peptide strings in the workbook sheets; they are not donor-independent biological replicate counts.

## Initial sequence comparison

The 962 unique GENCODE 8–15mer candidates and the 422 unique RefSeq candidates were compared against the normalized peptide strings from the tables above.

- No exact full-sequence matches were found.
- No candidate 8–15mer was found as an exact contiguous subsequence of a longer published ligand.
- The same absence of exact and contiguous-subsequence matches was observed in the PTM-normalized islet list and the two selected peptide lists from Supplementary Table 8.

The primary Table 5 result therefore includes **zero exact candidate matches among the 778 MHC-II entries (742 unique sequences)** and zero exact candidate matches among the 3,766 MHC-I entries (3,573 unique sequences). No candidate sequence was embedded as a contiguous substring in those ligand sequences either.

The comparison deliberately does not count one-substitution matches as peptide detections. I/L-equivalent and exact 9-mer-core summaries are generated separately by the automated workflow because mass spectrometry cannot ordinarily distinguish leucine from isoleucine by precursor mass alone; those are secondary sequence-equivalence analyses, not exact matches.

## Critical limitation of the original spectral search

The source article's STAR Methods state that raw files were peak-processed with Proteome Discoverer 2.1 and searched with Mascot against UniProt_Human databases downloaded on 08/05/2016 and 04/09/2019. Scaffold then assigned peptide/protein probabilities; the reported FDR threshold was 1%. The described search database was a conventional human protein database, not a custom translation of the SIMALR transcript ORFs.

Consequently, the absence of SIMALR candidates from the published assigned-peptide tables is not a valid test of whether their spectra exist in the raw data. If SIMALR ORFs were absent from the search database, spectra from those products could remain unassigned or be assigned to unrelated candidates. This is the central reason to pursue a targeted re-search rather than interpreting the table-level negative result as evidence against translation.

A rigorous targeted re-search should use a concatenated database containing (i) the exact UniProt human reference release(s) documented by the study, (ii) the nine transcript-sense SIMALR ORFs from the two GENCODE v46 transcript models, (iii) an explicitly justified set of alternative ORFs/contaminants, and (iv) a target-decoy strategy. Search settings should reproduce the study's no-enzyme specificity, precursor/fragment tolerances, and allowed variable modifications as closely as the raw acquisition and conversion permit. The resulting SIMALR-spectrum assignments must be evaluated at peptide-spectrum-match and peptide-level FDR, with manual inspection and uniqueness/source-protein checks. Adding a small number of ORFs can change competition and FDR behavior; a controlled background ORF set and decoys are essential.

## Interpretation and limitations

This result does **not** demonstrate that SIMALR is untranslated, that SIMALR-derived peptides are never naturally presented, or that the original preprint's historical MassIVE analysis was incorrect.

The present result is narrower: no exact sequence-level evidence for the transcript-sense GENCODE/RefSeq candidate set was found in the published peptide strings inspected here. The published peptide identifications were generated in the context of the source study's search and protein-assignment workflow; unless SIMALR ORFs were represented in its search database, absence from the assigned peptide list cannot exclude an unsearched novel ORF. A targeted re-search of the raw spectra with a documented custom database would be required to address that question directly. The source paper's documented UniProt-only search strategy makes this limitation concrete, rather than merely hypothetical.

Further constraints:

1. HLA-II ligands can be longer than 15 aa; therefore both full-string matching and candidate-as-subsequence matching were evaluated.
2. PTM-normalized matching is exploratory and does not recreate the original spectral search or localization confidence.
3. A sequence match alone would not prove SIMALR as its source if the peptide were shared with another transcript/protein. No such match was observed here.
4. The published study's MHC-II eluates cannot be assigned exclusively to beta cells; cell-of-origin ambiguity remains.
5. HLA binding prediction, ORF plausibility, translation, processing, natural presentation, and T-cell recognition remain distinct evidentiary steps.

## Reproducibility

The new extractor is `scripts/reconstruction/extract_pmc_immunopeptidomics.py`. It preserves source row identifiers and sample metadata, writes class-separated ligand TSVs, normalizes PTM annotations separately, and reports exact full-sequence, proper-subsequence, I/L-equivalent, and exact 9-mer-core comparisons in separate outputs.

The public-source workflow now installs the pinned `openpyxl` parser dependency, runs the extraction/comparison for both GENCODE and RefSeq candidate sets, and archives the source supplements and derived outputs. The workflow artifact is retained for 30 days by GitHub Actions; the supplements themselves remain publicly available from PMC.
