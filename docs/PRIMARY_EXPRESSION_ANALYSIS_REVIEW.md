# Primary Expression Analysis — Reconstruction Review

**Branch:** `simalr-revision-2027`  
**Status:** source-code review complete; raw data and sample metadata not yet executed/reconciled.

## 1. What the original SIMALR script does

The original `scripts/04_deseq2_stress.R`:

- Reads the GSE251911 cytokine and ER-stress count matrices from local, untracked paths.
- Parses donor IDs from column names using `^Islet_([0-9]+)_.*$`.
- Labels a sample as treated when its name contains a supplied treatment substring; every other sample is labelled control.
- Fits separate paired DESeq2 models with `~ donor + treatment`.
- Applies a row filter based on the smaller treatment-group sample count and shrinks LFCs with apeglm.
- Uses a gene-symbol map read from a separate GSE235683 processed-data file.

This is a coherent starting hypothesis for a paired reanalysis, but its assumptions need explicit verification before it can be rerun.

### Script-level risks to resolve

1. **Sample naming assumptions:** the donor regex must match every matrix column exactly, with no missing or duplicate donor assignments.
2. **Control assignment:** the `control_label` function argument is passed but never used. Any sample name not matching the treatment substring becomes a control, even if an unexpected third condition is present.
3. **Pairing:** `~ donor + treatment` is valid only if each donor contributes the intended control and treated sample and the design matrix is full rank. Pair completeness must be checked, not assumed.
4. **Input format:** the original script reads uncompressed `.txt` files, whereas the public GEO supplementary matrices are distributed as `.txt.gz`. The revision should retain the compressed originals and read them directly or create checksum-tracked decompressed copies.
5. **Annotation provenance:** the Ensembl-to-symbol map is sourced from GSE235683. Its exact file, identifier version, duplicate handling, and suitability for the GSE251911 annotation release need separate review.
6. **Filtering and estimand:** the count threshold and DESeq2 model are not identical to the source study's published pipeline. Filtering choices and the precise coefficient must be documented and sensitivity-tested.

## 2. Distinction from the source publication's analysis

The peer-reviewed GSE251911 source study (Sokolowski et al., *Cell Metabolism*, 2024; DOI: 10.1016/j.cmet.2024.09.006) reports an analysis using ERCC spike-in normalization, RUVSeq, surrogate-variable analysis, and edgeR, with adjustment for age, sex, batch, BMI, and unwanted-variation terms. The methods also state that non-protein-coding genes were filtered out before their principal differential-expression analysis.

Therefore:

- The SIMALR DESeq2 analysis is an **independent reanalysis** of the public counts, not an exact reproduction of the source paper's statistical workflow.
- The source paper's protein-coding-gene DE tables cannot directly validate a lncRNA result that was excluded from that analysis.
- We should retain the paired DESeq2 model as one prespecified analysis if pairing is verified, then add sensitivity analyses that account for available covariates and normalization/technical structure.
- We should not force the source paper's workflow onto SIMALR if the required ERCC counts, donor covariates, or metadata are unavailable; document the limitation instead.

## 3. Biological interpretation boundary

The source experiment exposed primary human islets for 24 hours to 25 U/mL IL-1β plus 1,000 U/mL IFN-γ, compared with untreated controls. It is an ex-vivo cytokine-stress model framed by the source authors in relation to T2D-relevant islet stress. It is not a T1D case-control study and does not contain TNF-α in the described cocktail.

A robust SIMALR response in this dataset would support cytokine responsiveness in this experimental context. It would not, by itself, establish T1D specificity, macrophage specificity, or a causal mechanism at the T1D-associated 6q23 locus.

## 4. Required checks before fitting any model

- [ ] Parse all GEO GSM records and preserve original metadata fields.
- [ ] Record exact count-matrix column names and map them to GEO accessions where possible.
- [ ] Reconcile matrix samples against sample titles, donor identifiers, treatment characteristics, and the source publication's donor table.
- [ ] Produce a manually reviewed sample sheet with one row per matrix column and explicit donor, condition, batch, sex, age, and other available covariates.
- [ ] Assert exactly the intended two conditions in each contrast; do not use a catch-all "else = control" rule.
- [ ] Assert one treated and one control sample per donor for the paired analysis; report incomplete pairs rather than silently dropping them.
- [ ] Check design-matrix rank and residual degrees of freedom.
- [ ] Preserve raw counts and all excluded samples with reasons.
- [ ] Run the original paired DESeq2 workflow only after the above checks pass.
- [ ] Compare SIMALR effect size and uncertainty across prespecified sensitivity models; do not select a model based only on significance.

## 5. Current execution status

The revision branch contains a GEO retrieval script and a SOFT metadata audit script. These have been committed but have **not yet been executed against downloaded GEO files** in this environment. No sample pairing, count-matrix identity, or expression result is currently claimed as independently reproduced.


## 6. Legacy per-donor result retained in the repository

The original branch contains `results/tables/SIMALR_per_donor_corrected.csv`, with 19 donor-labelled rows. All 19 reported log2 fold changes are positive; the arithmetic mean of the stored values is approximately +5.0596, with a range of +3.3559 to +6.5034. This numerically accounts for the manuscript's rounded +5.06 summary.

This is a useful reconciliation target, **not an independent reproduction**. The CSV is a derived output and does not establish that the source matrix columns were correctly paired or that the donor labels map correctly to GEO sample records. The reconstructed pipeline must regenerate the table from the public counts and a reviewed sample sheet, then compare donor-by-donor values with this legacy output.


## 7. GEO parser regression caught during code review

A follow-up inspection against NCBI's documented SOFT grammar found that sample records begin with `^SAMPLE = GSM...`, not `SAMPLE = GSM...`. The initial parser pattern omitted the caret and would therefore have returned zero sample records on a valid family SOFT file. This was corrected on the revision branch, and a regression fixture now tests multiple sample records and repeated `!Sample_characteristics_ch1` fields.

This is an important reason we are treating code review and test fixtures as separate checkpoints. The regression test has been committed but has **not** been executed in a local Python environment here. NCBI's SOFT format documentation confirms the record structure: https://www.ncbi.nlm.nih.gov/geo/info/soft.html
