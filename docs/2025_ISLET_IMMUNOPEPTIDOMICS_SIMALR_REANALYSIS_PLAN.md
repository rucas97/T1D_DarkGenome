# 2025 islet immunopeptidomics resource: SIMALR reanalysis assessment

## Source study

Nanaware et al., “The antigen presentation landscape of cytokine-stressed human pancreatic islets,” Cell Reports 44, 115927 (2025), DOI: 10.1016/j.celrep.2025.115927.

The study analyzed cytokine-treated human cadaveric islets from six non-diabetic donors. Islets were cultured for 48 hours with IFN-γ, IL-1β, and TNF-α. The paper reports 3,766 unique MHC-I peptides and 778 unique MHC-II peptides from islets (527 HLA-DR, 192 HLA-DQ, 59 HLA-DP). Four spleen samples were analyzed in parallel.

## Direct relevance to SIMALR

The paper's limitations section explicitly states that the investigators did not comprehensively search for defective ribosomal products, unconventional open reading frames, or spliced/hybrid peptides. This makes the dataset a relevant opportunity for a targeted SIMALR candidate reanalysis, but it does not imply that SIMALR peptides were present or absent.

The study reports its MS data under MassIVE accession MSV000093843. It does not report original analysis code. Its resource-availability statement says additional information needed for reanalysis can be requested from the lead contact.

## Critical design and interpretation constraints

1. The cytokine condition is 48 h IFN-γ + IL-1β + TNF-α. This is not interchangeable with the 24 h IL-1β + IFN-γ condition in GSE251911.
2. The islet preparations contain multiple cell types. The authors explicitly state that they cannot assign each eluted peptide to a specific cell type. Immune cells, including macrophages and dendritic cells, may contribute substantially to MHC-II presentation despite their low abundance.
3. The study reports background peptide byproducts from physiological secretory-hormone processing. Any SIMALR candidate matching must be assessed against blank/isotype controls and the exact source-protein mapping.
4. A peptide sequence match is not sufficient to assign SIMALR as its source. Search against the complete human proteome and transcript-derived candidate database, then evaluate uniqueness, isobaric ambiguity, modifications, FDR, and spectrum-level evidence.
5. A negative match against published identified peptide tables is not equivalent to a negative raw-spectrum re-search. Search-database composition and search settings determine what can be identified.
6. HLA binding prediction, peptide identification, natural MHC presentation, and T-cell recognition are distinct evidence levels and must not be conflated.

## Proposed reanalysis sequence

### Stage 1: Supplementary tables
Recover the nine supplementary files listed by the PMC article. Inspect workbook sheet names, column schemas, donor/sample identifiers, peptide sequence columns, HLA assignments, intensity values, and control annotations. Determine which files contain the full eluted peptide lists versus derived summaries/candidate tables.

### Stage 2: MassIVE file inventory
Recover the complete MSV000093843 file inventory, including identification exports, raw vendor files, search result formats, sample mappings, and any blank/isotype-control files. Preserve original file names, sizes, checksums, and download timestamps.

### Stage 3: Candidate comparison
Compare transcript-sense GENCODE v46 and RefSeq SIMALR peptide windows against the published islet MHC-I and MHC-II peptide tables. Report exact sequence matches separately from nested peptide families, one-substitution matches, and matches found in controls. Map all exact matches against the canonical human proteome and relevant alternative ORFs to assess source ambiguity.

### Stage 4: Raw-spectrum re-search feasibility
Determine whether the raw spectra and required metadata are publicly downloadable. If so, design a target-decoy search database containing canonical human proteins plus frozen transcript-sense SIMALR ORFs, appropriate contaminants, and decoys. Preserve a canonical-proteome-only comparator. Set peptide- and spectrum-level FDR controls, account for HLA class-specific peptide lengths and modifications, and report all search parameters. Do not claim a SIMALR-derived peptide unless spectrum-level evidence and source uniqueness are defensible.

## Current status

- Article and its data-availability statement verified.
- MassIVE accession MSV000093843 confirmed.
- Supplementary file identifiers recovered from the PMC article record: NIHMS2107237-supplement-1.pdf and supplements 2–9 in XLSX format.
- Actual workbook contents have not yet been inspected.
- Complete MassIVE file inventory and raw-spectrum accessibility remain unresolved.
- No SIMALR peptide detection or non-detection claim is made in this document.


## Additional repository-access route identified

The MassIVE FTP proxy documentation describes a public file-log index:
- `https://massiveproxy.gnps2.org/ftpfilelog/datasets/MSV000093843.json`
- `https://massiveproxy.gnps2.org/ftpfilelog/datasets/MSV000093843/files?format=txt`

The proxy also documents dataset-relative file downloads through `https://massiveproxy.gnps2.org/massiveproxy/MSV000093843/<collection>/<path>`, resolving the underlying MassIVE FTP partition, including the separate `z01` storage used for `ccms_peak` files. This is a promising alternative to the previously unsuccessful direct FTP inventory. The dataset-specific index has not yet been retrieved or independently inspected, so file availability remains unverified.
