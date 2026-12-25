# SIMALR targeted MS/MS re-search protocol

**Status:** protocol specification; no SIMALR-targeted Comet search has yet been run.

## 1. Objective

Re-search publicly accessible islet HLA-II MS/MS peak lists with a search database that explicitly contains the transcript-sense SIMALR ORFs. The objective is to test whether spectra compatible with SIMALR-derived peptides can be detected under a controlled target-decoy design. This is distinct from comparing SIMALR candidates with peptide sequences assigned in the original Swiss-Prot-only search.

## 2. Verified pilot inputs

MassIVE accession: MSV000093843.

The initial pilot contains three cytokine-stressed human-islet HLA-II fractions and one matched blank:
- HLA-DR Set 1: 1,393 MGF spectra.
- HLA-DQ Set 1: 995 MGF spectra.
- HLA-DP Set 1: 1,108 MGF spectra.
- Blank Set 1: 917 MGF spectra.

All four MGF files and their four mzIdentML files were downloaded successfully and matched the indexed byte sizes. The corresponding mzIdentML spectrum-identification-result counts equal the MGF spectrum counts.

The MZID files record a 42,484-sequence database named SwissProt_Human_20190409_v31.fasta. The official 2019_02 human Swiss-Prot archive reconstructs 42,435 sequences (49 fewer than the MZID count) and matches every human DBSequence sequence observed in the four pilot MZID files. Six auxiliary/contaminant/construct sequences are also present in the MZID files but absent from the human-only FASTA. The 2019_02 set is the closest prior official release tested, but is not the exact original. The MZID files record Mascot in Proteome Discoverer 2.1.1.21 and Scaffold 5.2.2.

## 3. Search-parameter discrepancy

The article methods describe non-specific searches with 10 ppm precursor tolerance and 0.05 Da fragment tolerance. The four recovered mzIdentML files consistently record:
- non-specific enzyme specificity;
- ±5 ppm precursor tolerance;
- ±0.025 Da fragment tolerance;
- N-terminal glutamine pyroglutamate (−17.026548 Da);
- methionine oxidation (+15.994915 Da).

The discrepancy is unresolved. Therefore, the pilot will use two explicitly labelled sensitivity configurations rather than silently choosing one:
1. **MZID-recorded configuration:** 5 ppm precursor / 0.025 Da fragment.
2. **Article-method configuration:** 10 ppm precursor / 0.05 Da fragment.

Both configurations must use the same database, peptide-length range, modifications, decoy strategy, and spectrum inputs.

## 4. Search engine

Use the Linux Comet MS/MS search engine, version 2026.03, as an independent search engine. This is not an exact reproduction of the original Mascot/Scaffold pipeline. Record the binary release, download URL, and SHA-256 checksum.

The pilot will search MGF peak lists. No vendor RAW file is downloaded in full; MGF is a usable MS/MS input but does not retain all raw instrument-level information.

## 5. Search-space construction

The combined target database must contain:

1. **Human background proteome:** use the exact 20190409 FASTA if it can be obtained. If not, use the 2019_02 human Swiss-Prot reconstruction (42,435 sequences) as the closest prior-release proxy, add the six auxiliary proteins observed in the MZID files and a documented cRAP contaminant set, and label the search as a reconstructed proxy—not an exact reproduction. A pinned current human Swiss-Prot release can be added as a separate modern-database sensitivity analysis.
2. **SIMALR candidates:** the nine complete transcript-sense ORFs from GENCODE v46 SIMALR-201 and SIMALR-202. Preserve transcript and ORF coordinates in a separate mapping table. The five RefSeq NR_149097.1 ORFs are a sensitivity set; avoid duplicating identical sequences in the FASTA.
3. **Noncoding background:** complete transcript-sense ORFs from GENCODE v46 lncRNA transcripts, deduplicated by amino-acid sequence. Report the number of background ORFs and their length distribution. This guards against interpreting random short-ORF matches as SIMALR-specific.
4. **Contaminants:** a documented common-contaminant FASTA, with source and checksum.
5. **Decoys:** Comet concatenated target-decoy search, with an explicit decoy prefix. Decoys must be generated for the full combined target database, not only the SIMALR candidates.

No reverse-complement translation of SIMALR cDNA is permitted unless a separately annotated antisense transcript is independently supported.

## 6. Comet search configuration

Use non-specific cleavage (search_enzyme_number = 0, Cut_everywhere), with zero missed cleavages. Search peptide lengths 8–25 aa so that the search includes the predicted 8–15mer candidates while allowing longer naturally presented HLA-II ligands.

Common settings:
- monoisotopic precursor and fragment masses;
- peptide length 8–25 aa;
- variable methionine oxidation: +15.994915 Da on M;
- variable N-terminal glutamine pyroglutamate: −17.026548 Da, restricted to peptide N-terminal Q;
- maximum variable modifications per peptide: 3;
- I/L treated as isobaric during spectral search; preserve I/L ambiguity in downstream sequence mapping;
- concatenated target-decoy search enabled;
- output pepXML, text results, and Percolator PIN files;
- retain sufficient ranked hits per spectrum for candidate-specific review.

The two tolerance configurations are:
- MZID-recorded: 5 ppm precursor and 0.025 Da fragment bin tolerance.
- Article-method: 10 ppm precursor and 0.05 Da fragment bin tolerance.

The exact Comet parameter files must be committed with the results. Do not infer unreported parameters such as isotope-error settings or spectrum filters; document the chosen values as independent-analysis settings.

## 7. Statistical and biological acceptance criteria

- Estimate PSM-level and peptide-level target-decoy q-values. Report the number of spectra, target PSMs, decoy PSMs, unique peptides, and q-value distributions.
- Report SIMALR candidate matches separately from all other ORFs. A candidate match must pass the pre-specified FDR threshold (1% for the primary analysis).
- A SIMALR peptide must be unique to SIMALR relative to the human proteome and the lncRNA background to support a SIMALR-specific interpretation. Shared sequences are ambiguous.
- Inspect fragment-ion coverage, precursor mass error, charge state, spectrum quality, and competing peptide assignments for every candidate PSM.
- Compare islet HLA-II hits with the matched blank. A candidate also observed in blank is not considered islet-specific without further evidence.
- Do not infer natural translation or antigen presentation from a computationally assigned match alone; validate the spectrum and consider independent evidence.

## 8. Interpretation boundaries

A negative search in the four-file pilot would mean only that no candidate passed the specified search and FDR criteria in those spectra. It would not establish that SIMALR is untranslated or never presented.

A positive candidate PSM would be preliminary evidence only. It would require spectrum-level review, uniqueness assessment, control comparison, replication in additional donors/fractions, and ideally orthogonal validation.

## 9. Next execution steps

1. Resolve the exact 2019 Swiss-Prot FASTA or document why it is unavailable; request the exact file from the study authors if necessary.
2. Pin a complete human background FASTA, SIMALR ORFs, lncRNA background ORFs, contaminants, and checksums.
3. Download the Comet binary and pin its checksum.
4. Run both tolerance configurations on the DR, DQ, DP, and blank Set 1 MGF files.
5. Compute q-values and produce a per-spectrum candidate audit table before expanding to the remaining islet datasets.


### 6.1 Exact Comet parameter syntax

The Comet 2026.03 parameter format supports the following modification definitions:
- variable_mod01 = 15.994915 M 0 3 -1 0 0 63.998283
- variable_mod02 = -17.026548 Q 0 1 0 2 0 0.0

The second line restricts pyroglutamate formation to peptide N-terminal glutamine. The first permits methionine oxidation without a terminal-position restriction.

The non-specific enzyme definition is:
- search_enzyme_number = 0
- [COMET_ENZYME_INFO]
- 0. Cut_everywhere 0 - -

Use peptide_mass_units = 2 for ppm precursor tolerance. In Comet 2026.03, set peptide_mass_tolerance_lower = -5 and peptide_mass_tolerance_upper = 5 for the MZID-recorded run; use -10 and +10 for the article-method run. Set fragment_bin_tol = 0.025 or 0.05 for the respective sensitivity run, fragment_bin_offset = 0.0, and theoretical_fragment_ions = 0 for high-resolution fragment data. The precursor_tolerance_type parameter applies only to amu/mmu tolerances and should remain at its default for ppm searches. isotope_error = 0 is an explicit independent-analysis setting because the original isotope-error setting is not reported in the recovered metadata.

Comet parameter references:
- Release 2026.03: https://uwpr.github.io/Comet/releases/release_202603.html
- Variable modifications: https://uwpr.github.io/Comet/parameters/parameters_202603/variable_modXX.html
- Search enzyme: https://uwpr.github.io/Comet/parameters/parameters_202402/search_enzyme_number.html
- Peptide length range: https://uwpr.github.io/Comet/parameters/parameters_202402/peptide_length_range.html


### 5.1 Contaminant reference

Use the three widely used cRAP FASTA files archived by Gatto (2025), Zenodo record 15115102: GPM cRAP, Cambridge Centre for Proteomics cRAP, and MaxQuant contaminants. The record is CC BY 4.0. Download each file unchanged, record SHA-256 checksums, and deduplicate identical sequences when building the combined target FASTA.

Source: https://doi.org/10.5281/zenodo.15115102


### 6.2 Precursor charge range

The four pilot MGF files contain precursor charge states up to 8+. Comet's documented default maximum precursor charge is 6, so the search explicitly sets min_precursor_charge = 2 and max_precursor_charge = 9 (the documented maximum allowed value) to avoid silently excluding the observed 7+ and 8+ spectra.


### 6.3 Comet command-line invocation

Comet expects the parameter-file option as a single argument in the form -P/path/to/comet.params, immediately followed by the input MGF path. Do not insert a space between -P and the parameter-file path.


The four pilot mzIdentML files also specify a 63.998283 Da fragment neutral loss for methionine oxidation. The Comet oxidation entry therefore includes this value in its eighth field. They do not specify fixed cysteine carbamidomethylation; override Comet's default add_C_cysteine value to 0.0. For ppm precursor searches, set precursor_tolerance_type = 0 (MH+ default); the m/z tolerance type is not used for ppm settings.


### 6.4 MGF compatibility normalization

The recovered MassIVE MGF files encode PEPMASS as precursor m/z only, without the optional precursor-intensity token. The Comet-specific normalizer adds a neutral placeholder intensity of 1.0 only where that token is absent, removes optional COM/INSTRUMENT/RTINSECONDS metadata, and preserves every TITLE, CHARGE, precursor m/z, and fragment m/z/intensity pair. It writes a per-file SHA-256 manifest. Original MGF files remain unchanged; normalized copies are used only for the Comet run. This is a parser-compatibility transformation, not a change to measured fragment peaks.


### 6.5 Search-engine scaling note

The pilot starts with a plain FASTA Comet search so the initial target-decoy configuration is transparent. Comet 2026.03 supports peptide-index (PI) and fragment-ion-index (FI) searches, but FI is not an automatic solution for this experiment: Comet's published benchmark for a human no-enzyme search with 7–15 aa peptides and no variable modifications reports approximately 45 GB RAM during search and 105 GB during index creation. This pilot uses 8–25 aa peptides and two variable modifications, so FI indexing is not feasible on a standard GitHub-hosted runner. The Comet documentation itself cautions against large no-enzyme searches with variable modifications and recommends another search engine for such workloads. If plain FASTA Comet runtime is unacceptable, evaluate a search engine designed for unspecific digestion or move the FI/PI workflow to a high-memory environment; do not switch search modes without matched validation. In Comet 2026.03, index_search_type only controls index creation for a not-yet-existing .idx database; it does not turn a plain FASTA search into an indexed search. The -i option builds FI and -j builds PI.

References:
- https://uwpr.github.io/Comet/releases/release_202603.html
- https://uwpr.github.io/Comet/parameters/parameters_202603/index_search_type.html
- https://uwpr.github.io/Comet/notes/20241001_FI.html


## 7. Independent Sage 0.14.7 search

A second search-engine implementation is included as an independent check because the Comet documentation cautions that large no-enzyme searches with variable modifications can be computationally expensive. Sage v0.14.7 is the latest stable release in the release history inspected for this revision; it supports MGF input (added in v0.14.6), non-specific digestion (database.enzyme.cleave_at = ""), variable modifications, internal target-decoy generation, and built-in PSM/peptide q-values.

The Sage pilot uses the same combined target FASTA and normalized MGF files, with:
- 8–25 aa peptide length, no enzyme, 300–5000 Da peptide mass range;
- variable methionine oxidation (+15.994915 Da) and N-terminal pyroglutamate on Q (-17.026548 Da);
- no fixed modifications, internal decoys, and 2 CPU threads;
- 5 ppm / 0.025 Da and 10 ppm / 0.05 Da tolerance configurations.

**Important difference:** Sage's documented variable-modification configuration does not expose the 63.998283 Da fragment neutral loss recorded for methionine oxidation in the MZID metadata. Sage results are therefore an independent search-engine sensitivity analysis, not an exact reproduction of the original Mascot search or the Comet configuration. The Sage release is pinned to v0.14.7 rather than the v0.15.0 beta series.

References:
- https://github.com/lazear/sage/releases/tag/v0.14.7
- https://sage.lazear.org/docs/configuration/database
- https://sage.lazear.org/docs/configuration/tolerance
- https://sage.lazear.org/docs/configuration/spectra
