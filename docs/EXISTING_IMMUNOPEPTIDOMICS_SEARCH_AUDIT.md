# Audit of the manuscript's existing SIMALR immunopeptidomics search

**Source manuscript:** Research Square preprint, version dated 2026-10-21/22  
**Dataset:** MassIVE MSV000093843  
**Status:** manuscript-level method audit; original downloaded identification files, candidate FASTA/table, and search code are not currently present in the retrieved project artifacts.

## 1. What the manuscript actually reports

The manuscript reports that four islet identification files were downloaded from MSV000093843:
- HLA-DR
- HLA-DQ
- HLA-DP
- pan-class I

It states that 7,507 unique peptide sequences were extracted and searched against:
- 4,474 SIMALR ORF-derived 8–15-mers;
- 14 predicted HLA-II binding cores;
- 10 strongest predicted binders;
- one-mismatch fuzzy matching on the cores.

The manuscript reports no SIMALR-derived sequence detected.

This is an existing reported analysis and must be preserved as such. It is not yet independently reproduced in the current audit environment.

## 2. Key issue: candidate search space inherits the six-frame ORF problem

The manuscript's Methods explicitly state that all SIMALR ORFs were translated in three forward and three reverse frames. The original repository script `scripts/17_micropeptide_orf_finder.R` confirms reverse-complement scanning.

Because the supplied FASTA is a transcript sequence, reverse-complement ORFs are not automatically SIMALR translation products. The 4,474 candidate 8–15-mers therefore need to be partitioned by provenance:
- transcript-sense ORFs;
- reverse-complement-only ORFs;
- ORFs with a verified independent antisense transcript (if any);
- duplicate sequences and shared sequences.

The 23 strong predicted binders should also be mapped individually to their source ORF, transcript coordinates, orientation, and peptide windows. The fact that the manuscript reports a negative search against a candidate set containing unsupported reverse-complement products does not invalidate the negative result for the subset of biologically valid transcript-sense peptides, but that subset must be explicitly reconstructed and tested.

## 3. Key issue: the reported immunopeptidomics search is not reproducible from the manuscript alone

The manuscript does not identify:
- exact four identification filenames and file versions;
- whether these were original MassIVE identification exports, author-supplied supplementary tables, or reanalysis outputs;
- the accession/sample/fraction mapping for each file;
- the peptide-sequence column and normalization rules;
- treatment of modified peptidoforms, leucine/isoleucine ambiguity, non-canonical amino acids, contaminants, and duplicate records;
- the exact fuzzy-match algorithm, mismatch position rules, and whether matching was anchored to the 14 cores or whole peptides;
- the number of candidate sequences after deduplication and orientation filtering;
- the search script, command, environment, and checksums.

The reported 7,507 unique sequences should therefore be treated as a manuscript-reported count, not a verified count, until source files and extraction code are recovered.

## 4. Important interpretation distinction

The existing analysis is a sequence comparison against peptide identifications that had already been assigned by the source dataset's proteomics search pipeline. It is not the same as re-searching raw mass spectra against a custom database containing SIMALR ORFs.

A conventional human-proteome search cannot assign a novel lncRNA-derived sequence to SIMALR if the candidate sequence was absent from the search database. Therefore:
- “No match among the 7,507 reported peptide identifications” is the defensible description of the existing analysis, conditional on verifying the extraction.
- “No SIMALR peptide was present in the immunopeptidome” is too strong.
- A custom raw-spectrum/peak-list search with a frozen database containing validated transcript-sense ORFs is a distinct, more direct analysis, if the deposited spectra and metadata are accessible.

The MassIVE record currently appears as **Partial Public** and its browser-facing file page does not expose a usable file inventory. This conflicts with the manuscript's historical statement that four identification files were downloaded. The files may have been accessible at the time of the original analysis, may have been retrieved through another route, or may no longer be publicly exposed. We must recover the original local artifacts or establish an alternative public source before claiming reproduction.

## 5. Cytokine-condition mismatch to resolve

The manuscript describes the MassIVE study's 48-hour IFN-γ + IL-1β + TNF-α treatment as “the same cytokine cocktail used in our RNA-seq analyses.” However, the primary GSE251911 GEO metadata describes its 24-hour cytokine arm as IL-1β + IFN-γ, without TNF-α. These are related inflammatory conditions, not identical treatments. The revised manuscript must distinguish the MassIVE study's 48-hour triple-cytokine exposure from GSE251911's 24-hour two-cytokine exposure.

## 6. Required reconstruction outputs

Create and preserve:
1. `results/immunopeptidomics/source_file_manifest.tsv`
2. `results/immunopeptidomics/identified_peptides_raw.tsv`
3. `results/immunopeptidomics/identified_peptides_unique.tsv`
4. `results/orfs/orf_catalogue_transcript_sense.tsv`
5. `results/immunopeptidomics/candidate_8_15mers_transcript_sense.tsv`
6. `results/immunopeptidomics/match_report_exact.tsv`
7. `results/immunopeptidomics/match_report_core_fuzzy.tsv`
8. `results/immunopeptidomics/legacy_vs_corrected_candidate_comparison.tsv`
9. A script and unit tests covering parsing, normalization, exact matching, fuzzy matching, and orientation provenance.

Every input and output must have a SHA-256 checksum and source metadata. Report the existing manuscript result separately from the corrected reanalysis. Do not overwrite the original claim or data artifacts.

## 7. Current decision

**Existing negative sequence comparison: CONDITIONAL / NOT REPRODUCED.**  
**Corrected transcript-sense comparison: NOT RUN.**  
**Custom raw-spectrum re-search: ACCESS FEASIBILITY UNRESOLVED.**

No new peptide detection or non-detection result is claimed.
