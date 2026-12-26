# Exploratory Comet results: first five MassIVE MGF files

**Status:** partial, exploratory, not a biological negative result  
**MassIVE dataset:** MSV000093843  
**Workflow run:** [51882469031](https://github.com/rucas97/T1D_DarkGenome/actions/runs/51882469031)  
**Revision branch:** `simalr-revision-2027`  
**Search engine:** Comet 2026.03 rev. 0 (`fa08489`)  
**Target database SHA-256:** `e54fea948b08c77a195deb9db5b77cd71789bf57db1bdc5de209ae5f50312eca`

## Scope and interpretation

At the time of this report, five of the 52 inventoried MGF files had completed both Comet tolerance configurations. Each file was searched using (i) 5 ppm precursor / 0.025 Da fragment-bin tolerance and (ii) 10 ppm precursor / 0.05 Da fragment-bin tolerance. The target database contains the human reference proteome, auxiliary proteins, transcript-sense SIMALR ORFs, matched lncRNA ORF background sequences, and contaminants; Comet generated decoys using the `DECOY_` prefix.

The values below are the provisional output of `scripts/reconstruction/score_comet_pin.py`. It selects the highest-XCorr candidate per spectrum, then estimates target-decoy q-values from the resulting winners. This is an exploratory score-based estimator, **not a validated Percolator analysis**. The small number of spectra and high decoy fraction mean that the absence of 1% q-value passing PSMs cannot be interpreted as evidence that SIMALR is not translated.

## Per-file results

Counts are after the script's spectrum-level top-hit competition. “Targets” and “decoys” are the winning rows before q-value filtering.

| MGF file | Tolerance configuration | Spectra | Target winners | Decoy winners | Target PSMs at provisional 1% q |
|---|---|---:|---:|---:|---:|
| Islet LB3_1 | 10 ppm / 0.05 Da | 203 | 131 | 72 | 0 |
| Islet LB3_1 | 5 ppm / 0.025 Da | 198 | 143 | 55 | 0 |
| Islet W632 | 10 ppm / 0.05 Da | 350 | 240 | 110 | 0 |
| Islet W632 | 5 ppm / 0.025 Da | 344 | 238 | 106 | 0 |
| Islet blank | 10 ppm / 0.05 Da | 92 | 70 | 22 | 0 |
| Islet blank | 5 ppm / 0.025 Da | 92 | 69 | 23 | 0 |
| Islet DP | 10 ppm / 0.05 Da | 112 | 78 | 34 | 0 |
| Islet DP | 5 ppm / 0.025 Da | 112 | 80 | 32 | 0 |
| Islet DQ | 10 ppm / 0.05 Da | 25 | 18 | 7 | 0 |
| Islet DQ | 5 ppm / 0.025 Da | 25 | 19 | 6 | 0 |

No SIMALR-associated PSM passed the current provisional 1% PSM/peptide q-value filters in these five files.

## One low-scoring SIMALR candidate row

A single SIMALR-associated target row was present among the full PIN candidate lists:

- File: Islet W632
- Configuration: 10 ppm precursor / 0.05 Da fragment-bin tolerance
- Candidate peptide: `KRAGGATA`
- Protein mapping: `T0028539`, corresponding to SIMALR-202 ORF (18 aa; transcript-sense frame 2, nt 221–277)
- XCorr: 0.363
- Ion fraction: 0.0714 (1 of 14 theoretical fragment ions)
- Comet `lnExpect`: 5.028686 (E-value approximately 153)
- It was not the top-scoring match for its spectrum and did not pass the provisional FDR threshold.

A non-SIMALR decoy candidate, `KATAGGAR`, scored higher for the same precursor: XCorr 0.397, 2/14 ions, `lnExpect` 4.586743 (E-value approximately 98). This is not persuasive spectral support for SIMALR translation. It is retained as a traceable low-scoring candidate, not called a detection.

No SIMALR-associated PIN candidate row was found in the other nine file/configuration combinations completed so far.

## Important limitations and next validation gates

1. **Positive-control recovery is required.** Before interpreting a lack of SIMALR assignments, test whether this Comet configuration recovers confidently identified peptides from the original Mascot/Scaffold identifications when searching the corresponding MGF spectra. If known peptides are not recovered, the SIMALR negative result is not informative.
2. **Validate FDR with a standard rescoring pipeline.** Run Percolator (or another validated rescoring method) on the PIN files, document its version and settings, and compare its PSM/peptide q-values with the provisional XCorr-based estimates. Do not present the current estimator as final.
3. **Complete all 52 MGF files.** The workflow is still running; only five MGF files had completed at the time of writing. These are acquisition files/fractions, not 5 independent donors.
4. **Inspect candidate spectra manually** only after positive-control and FDR validation; retain all target and decoy candidates and matched-ion evidence.
5. **Keep the claim narrow.** The current result is “no convincing SIMALR spectral identification in the first five searched MGF files under the exploratory Comet analysis,” not “SIMALR is not translated” and not “SIMALR is absent from human islet immunopeptidomes.”

## Reproducibility references

- [Full MassIVE Comet workflow](../.github/workflows/simalr-full-massive-comet.yml)
- [Comet PIN scoring script](../scripts/reconstruction/score_comet_pin.py)
- [MGF normalization script](../scripts/reconstruction/normalize_mgf_for_comet.py)
- [Targeted spectral-search protocol](SIMALR_TARGETED_SPECTRAL_SEARCH_PROTOCOL.md)
- [Comet PIN output format and target/decoy labels](https://uwpr.github.io/Comet/parameters/parameters_202402/output_percolatorfile.html)

The original `master` branch is unchanged. This report belongs only to the reconstruction branch and should be updated as the full search and validation gates are completed.
