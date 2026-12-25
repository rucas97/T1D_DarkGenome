# SIMALR Scientific Reconstruction and Journal Audit Plan

**Branch:** simalr-revision-2027  
**Repository:** rucas97/T1D_DarkGenome  
**Purpose:** Full reconstruction and independent scientific audit of the SIMALR computational immunogenomics project, targeting a journal submission.

## 1. Governing principles

1. Preserve original analyses, manuscript, and outputs as historical records; do not overwrite or silently replace them.
2. Separate original reported results, independently reproduced results, corrected analyses, and new analyses.
3. Trace every result to source data, metadata, code, parameters, software versions, and outputs.
4. Do not describe predictions as experimental observations. HLA binding prediction is not proof of endogenous translation, antigen processing, HLA presentation, or T-cell recognition.
5. Record negative, null, failed, and non-reproducible results.
6. Make no disease-specific, cell-type-specific, causal, or mechanistic claim unless the relevant analysis directly supports it.
7. A pipeline is not reproduced until executed from documented inputs in a clean, recorded environment.

## 2. Work packages and audit tests

### WP0 — Repository and study inventory
- Inventory scripts, notebooks, raw/intermediate/derived data, figures, tables, manuscript files, and external dependencies.
- Record Git commit, file checksums, data source/accession, retrieval date, genome build, annotation release, and provenance.
- Identify missing, untracked, manually generated, or externally hosted inputs.
- Reconstruct original execution order and dependencies.
- Deliverables: repository inventory, workflow graph, provenance manifest, missing-input register.

### WP1 — Public-data acquisition and sample metadata
- Retrieve cited public datasets from authoritative archives where possible.
- Verify accession, platform, organism, tissue, treatment, disease status, donor/sample identifiers, replicate structure, and inclusion/exclusion criteria.
- Reconcile sample metadata against manuscript and scripts.
- Check duplicate samples, donor overlap, batch effects, and incompatible cohorts.
- Preserve raw data or provide reproducible retrieval scripts and checksums.
- Deliverables: machine-readable sample sheet, dataset manifest, data acquisition scripts.

### WP2 — RNA-seq quality control and differential expression
- Reconstruct the paired donor design and verify donor blocking.
- Inspect raw counts, library sizes, sample relationships, outliers, gene filtering, normalization, dispersion, and model diagnostics.
- Re-run the primary cytokine-stimulation analysis from raw or authoritative processed inputs.
- Reconcile the DESeq2 treatment coefficient with per-donor descriptive log2 fold changes; document estimands and pseudocount handling.
- Conduct sensitivity analyses for outliers, filtering, alternative reasonable model specifications, and influential donors.
- Correctly control multiple testing and report effect sizes, confidence intervals where appropriate, and adjusted p-values.
- Deliverables: reproducible QC report, differential-expression tables, SIMALR-focused report, sensitivity analysis.

### WP3 — SIMALR transcript identity and sequence provenance
- Verify gene/transcript identifier, aliases, genomic coordinates, genome assembly, strand, transcript isoforms, exon structure, and annotation release.
- Retrieve transcript-oriented cDNA sequences from an authoritative annotation source.
- Confirm sequence identity and checksum; distinguish genomic orientation from transcript sequence orientation.
- Determine whether the original analysis used a transcript, gene-level aggregate, or custom sequence.
- Do not treat the reverse complement of transcript cDNA as a SIMALR-encoded sequence. Analyze an antisense transcript only if independently annotated or supported.
- Deliverables: transcript reference FASTA, transcript metadata table, sequence validation report.

### WP4 — ORF reconstruction and translation audit
- Rebuild ORF discovery from verified transcript sequences in the biologically appropriate orientation.
- Specify start codons, stop codons, frame handling, minimum ORF length, nested start handling, incomplete ORFs, and transcript isoform handling.
- Test documented parameters and quantify candidate-count changes under defensible alternatives.
- Independently translate every retained ORF and verify peptide sequence, coordinates, frame, and source transcript.
- Compare reconstructed ORFs with the original ORF catalogue and classify each difference.
- Deliverables: corrected ORF finder, unit tests, ORF catalogue, original-versus-corrected comparison.

### WP5 — Peptide/HLA-II prediction audit
- Reconstruct peptide-generation rules, peptide lengths, sliding-window logic, allele panel, predictor versions, thresholds, and input formats.
- Trace every predicted peptide to a verified transcript-sense ORF.
- Remove duplicate and overlapping peptide records appropriately while preserving provenance.
- Re-run the original predictor where available and an independent predictor using documented versions and parameters.
- Report allele-specific outputs, binding metrics, thresholds, prediction disagreements, and candidate redundancy.
- Evaluate background expectations and effects of peptide length, allele panel, and threshold selection.
- Deliverables: complete peptide prediction tables, reproducible predictor wrappers, candidate evidence table.

### WP6 — Disease relevance and cohort comparability
- Separate cytokine-inducible expression from T1D association.
- Audit every T1D, control, prediabetes, and T2D dataset for tissue, treatment, disease stage, platform, sample type, and processing comparability.
- Do not interpret cross-cohort contrasts as disease-specific effects where treatment or cohort differences are confounded.
- Search for suitable public datasets and define inclusion criteria before testing.
- Report unavailable or underpowered comparisons as limitations, not negative proof.
- Deliverables: cohort comparability matrix, disease-relevance analysis, sensitivity and limitation report.

### WP7 — Cell-type and macrophage attribution
- Determine whether available datasets directly measure SIMALR in macrophages or other relevant islet immune/stromal populations.
- Inspect single-cell or single-nucleus data availability, detection limits, dropout, cell annotation, and donor replication.
- Distinguish bulk-islet expression from cell-of-origin evidence.
- Assess PBMC observations separately from islet observations.
- Deliverables: cell-context evidence matrix, cell-type analysis where data permit, explicit confidence grading.

### WP8 — Locus and regulatory-mechanism audit
- Verify the relationship between SIMALR coordinates and cited 6q23/TNFAIP3 risk variants using a consistent genome build.
- Review variant-to-gene evidence, eQTL/sQTL, colocalization, allele-specific expression, chromatin contacts, and relevant regulatory annotations.
- Distinguish proximity, correlation, motif matches, and overlapping ChIP-seq signal from direct causal regulation.
- Evaluate NF-κB/STAT3 claims against actual experiments and datasets; do not infer direct regulation from motif or correlation alone.
- Deliverables: locus evidence table, genome-build-aware locus figure, mechanism evidence grading.

### WP9 — Experimental evidence and negative findings
- Audit immunopeptidomics datasets, search space, HLA context, tissue/cell type, assay sensitivity, and peptide detectability.
- Reconstruct knockdown/perturbation analysis, controls, knockdown efficiency, replicate structure, statistical power, and interpretation of null results.
- Separate lack of detection from evidence of biological absence.
- Identify the minimum experimental evidence needed to establish translation, natural presentation, and T-cell recognition.
- Deliverables: experimental-evidence matrix, negative-results report, prioritized validation recommendations.

### WP10 — Statistical and computational integrity
- Review independent biological units, technical replicates, pseudoreplication, multiple testing, missing data, and selection bias.
- Check scripts for hidden session dependencies, undefined functions, hard-coded paths, silent error handling, and non-deterministic steps.
- Add unit tests for sequence orientation, translation, peptide mapping, sample pairing, and key statistical calculations.
- Pin software and external-tool versions; record random seeds where relevant.
- Deliverables: test suite, environment lock/manifest, statistical audit report.

### WP11 — Figures, tables, and manuscript reconstruction
- Regenerate all figures and tables directly from validated outputs.
- Check labels, legends, statistical annotations, sample counts, axis definitions, and source-data consistency.
- Remove broken placeholders and formatting defects.
- Rewrite title, abstract, results, discussion, and limitations to match final evidence.
- Make claims no stronger than the weakest necessary link in the evidence chain.
- Deliverables: journal-ready figures, tables, source data, revised manuscript, supplementary methods.

## 3. Initial high-risk issues flagged for verification

These are audit leads from preliminary code/manuscript review, not final conclusions until reconstruction is complete:

- The original ORF workflow appears to scan both transcript cDNA and its reverse complement. Reverse-complement ORFs must not be attributed to SIMALR without independent antisense-transcript evidence.
- The original ORF script may define a helper operator after its first use, creating a standalone execution risk.
- The original ORF strategy may not enumerate nested start codons; test the biological and computational consequences.
- The paired RNA-seq design appears to include donor blocking; verify against the actual sample sheet and raw data.
- Per-donor descriptive fold changes and the DESeq2 coefficient are different estimands and must be distinguished.
- The T2D comparison appears to use a separate cohort/condition and cannot by itself establish T1D specificity.
- Bulk islet data do not establish macrophage-specific expression.
- HLA-II predictions do not establish endogenous translation or antigen presentation.
- The immunopeptidomics cross-check and perturbation results require source-data and execution-level verification.
- Existing figures/tables and missing intermediate inputs must be reconciled against the manuscript.

## 4. Decision gates

**Gate 1 — Reproducibility:** Can the core expression result be reproduced from documented inputs and a clean environment?

**Gate 2 — Transcript and ORF validity:** Do candidate ORFs exist in verified SIMALR transcript sequences in the correct orientation?

**Gate 3 — Peptide prediction robustness:** Do candidates remain after exact ORF mapping and independent prediction?

**Gate 4 — Biological interpretation:** What is supported about cytokine inducibility, T1D relevance, cell origin, and locus mechanism?

**Gate 5 — Journal readiness:** Are claims, figures, methods, limitations, and supplementary materials fully supported and reproducible?

At each gate, record PASS, CONDITIONAL, or FAIL with evidence and consequences for the manuscript.

## 5. Planned branch structure

~~~text
docs/
  SIMALR_SCIENTIFIC_AUDIT_PLAN.md
  data_provenance.md
  audit_decisions.md
  claim_evidence_matrix.md
  journal_strategy.md
data/
  manifests/
  metadata/
  references/
scripts/
  reconstruction/
  validation/
results/
  qc/
  differential_expression/
  transcript_validation/
  orfs/
  hla_prediction/
  disease_relevance/
  cell_context/
  locus_mechanism/
  figures/
  tables/
tests/
  test_transcript_orientation.*
  test_orf_translation.*
  test_peptide_mapping.*
  test_sample_design.*
~~~

Large raw datasets and licensed external tools should not be committed unless redistribution is explicitly permitted. Use retrieval scripts, checksums, and documented local paths instead.

## 6. Required reporting format

Every major result must record:
- question and prespecified analysis;
- source dataset(s) and sample counts;
- code entry point and exact command;
- software/tool versions and parameters;
- output path and checksum;
- original result and reconstructed result;
- discrepancy explanation;
- interpretation and limitations;
- audit status.

## 7. Immediate next actions

1. Inventory the complete repository tree and relevant branches/commits.
2. Locate and verify the primary RNA-seq count matrix and sample metadata.
3. Locate the exact transcript FASTA and annotation release used by the original ORF workflow.
4. Reconstruct the original workflow before changing its scientific logic.
5. Build the corrected transcript-sense ORF workflow and unit tests.
6. Proceed to peptide/HLA prediction only after the ORF reference is validated.

Publication positioning is intentionally deferred until the evidence gates are complete. Select the journal target and article type based on the strongest defensible result, not the original hypothesis alone.


## Newly prioritized external validation: GSE254985 / MSV000093843

The 2025 Nanaware et al. study (Cell Reports; DOI: 10.1016/j.celrep.2025.115927) reports cytokine-treated human-islet MHC-I/MHC-II immunopeptidomics from six donors and deposits mass-spectrometry data under MassIVE MSV000093843. This is now a priority work package, because it provides a newer direct natural-presentation resource than the earlier cross-reference documented in the original findings log.

Required deliverables:
- accessioned and hashed supplementary peptide tables / MS search results;
- sequence-level matching of corrected transcript-sense SIMALR ORFs to observed ligands, including nested MHC-II peptides;
- sample/allele/control/FDR evidence for each candidate match;
- source-protein ambiguity analysis;
- revised positive, negative, or inconclusive natural-presentation conclusion.

Do not interpret a match as proof of SIMALR translation unless the peptide is uniquely attributable to SIMALR and the spectrum / control evidence supports it. Do not preserve a previous "not detected" statement without rechecking this dataset.


## Disease-context datasets added to the audit

Add independent sorted beta-cell datasets GSE255255 (17 ND, 3 T1D, plus two ND cytokine pairs) and GSE121863 (12 ND, 4 T1D) as separate exploratory analyses. Their role is to test whether SIMALR is quantified or differentially expressed in beta cells in established T1D—not to validate macrophage expression. Report feature availability, detection prevalence, expression distribution, effect estimate, uncertainty, and the small T1D sample sizes. Never equate absence from a beta-cell-only dataset with absence from whole islets or immune cells.


## 8. New mandatory gate: reconcile the existing immunopeptidomics claim

The original preprint reports a completed sequence-list comparison against four MSV000093843 identification files (HLA-DR, HLA-DQ, HLA-DP, pan-class I), with 7,507 unique identified peptides searched against 4,474 six-frame SIMALR ORF-derived 8–15-mers, 14 predicted binding cores, and 10 top binders. It reports no matches.

The tracked repository, however, contains a placeholder `scripts/42_immunopeptidomics_crosscheck.R` and a findings log that still lists immunopeptidomics as a future task. The source identification files, peptide list, candidate list, matching code, and checksums have not been recovered in the current audit. This is a provenance discrepancy, not proof that the manuscript analysis was never performed.

Before conducting a new raw-spectrum search:
1. Recover the four identification exports and exact source/provenance, or document why they cannot be recovered.
2. Recover the 7,507 identified-sequence list and the 4,474 candidate sequence list.
3. Recover or reconstruct the parser, normalization, exact-match, and fuzzy-match code.
4. Separate transcript-sense ORFs from reverse-complement-only ORFs; the legacy candidate set used all six reading frames.
5. Reproduce the manuscript-reported result as a distinct legacy analysis.
6. Run a corrected transcript-sense candidate comparison.
7. Consider a custom raw-spectrum search only if spectra and sample/fraction metadata are actually accessible.

The current MassIVE record is labelled Partial Public, and its browser-facing file inventory does not expose a usable listing. The MassIVE page also warns that imported datasets may not include all original raw spectra. Treat file availability as unresolved until verified.

A second metadata correction is required: GSE251911 is a 24-hour IL-1β + IFN-γ exposure, whereas the MassIVE study used 48-hour IFN-γ + IL-1β + TNF-α. These are not identical cytokine cocktails.

See:
- `docs/EXISTING_IMMUNOPEPTIDOMICS_SEARCH_AUDIT.md`
- `docs/IMMUNOPEPTIDOMICS_PROVENANCE_DISCREPANCY.md`
- `docs/MASSIVE_ACCESS_AUDIT.md`

**Decision status:** existing manuscript-reported negative search = conditional / not independently reproduced; corrected transcript-sense comparison = not run; custom raw-spectrum search = access feasibility unresolved.
