# MassIVE MSV000093843 access and search-space audit

**Status date:** 2026-12-26  
**Dataset:** MSV000093843  
**MassIVE dataset task:** `b0735941bba047119c03dec7596e8820`  
**Execution status:** metadata inspected; file download and spectral re-search not performed.

## 1. Repository access finding

The authoritative MassIVE dataset summary resolves to:

`https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?task=b0735941bba047119c03dec7596e8820`

It identifies the accession as **MSV000093843**, titled *The Antigen Presentation Landscape of Cytokine-Stressed Human Pancreatic Islets*. The record is marked **Partial Public**. The page does not populate a visible number-of-files, total-size, or spectra count. Its Browse Dataset Files page likewise exposes no usable file listing in the browser view. Therefore, public metadata confirmation must not be confused with verified access to raw spectra or search-result files.

The MassIVE summary describes the study as MHC-I and MHC-II (HLA-DR, HLA-DQ, HLA-DP) peptide elution from cytokine-treated human islets and homologous spleen donors. The record displays a CC0 1.0 dataset license. The MassIVE summary also warns that this imported dataset may not contain all raw spectra originally deposited in PRIDE and that available spectra may consist only of processed peak lists suitable for reanalysis.

## 2. What this means for the SIMALR test

The resource is biologically relevant, but its current public file availability is not yet sufficient to claim that a custom SIMALR search can be run. The following are separate access requirements:
- original vendor raw files, or an open peak-list representation such as mzML/mzXML/mgf;
- sample/fraction metadata linking each file to tissue, donor, treatment, and HLA immunoaffinity fraction;
- original identification result files and search parameters;
- control-bead and isotype-control results needed to reproduce nonspecific-peptide filtering.

If only processed peak lists are available, a custom search may still be feasible, but its limitations must be documented. If no spectra are publicly accessible, request the missing files from the lead contact or locate the corresponding original ProteomeXchange/PRIDE deposit.

## 3. Published search-space caveat refined

The published methods include a conventional human UniProt search and additional custom sequence searches for selected fusion peptides. The principal human-proteome search cannot assign a novel SIMALR ORF peptide to SIMALR unless that sequence is explicitly present in the search database. Thus, the paper's reported peptide inventory is not a comprehensive negative test for hypothetical lncRNA ORFs.

A custom re-search must use the verified transcript-sense SIMALR ORFs, a documented human proteome, contaminants, and an appropriate decoy construction. The search database and FDR strategy must be frozen before searching. Results must be checked against the study's control-bead and isotype-control evidence.

## 4. Immediate access workflow

1. Attempt the MassIVE FTP route and inspect the dataset directory manifest.
2. If the dataset is genuinely partial-public with no downloadable spectra, inspect the associated ProteomeXchange/PRIDE record and request missing files from the lead contact.
3. Obtain supplementary source tables from the published article where available; treat these as published identifications, not as a substitute for raw-spectrum re-search.
4. Record exact filenames, file sizes, checksums, access date, sample mapping, and licensing.
5. Do not run or report a custom search until the source files and sample mapping pass integrity checks.

## 5. Related Patch-seq dataset note

GSE270484 sample records identify human donor islet cells, Smart-seq2, GRCh38 alignment, and htseq-count gene counts. Individual GEO sample pages state that supplementary files are not provided and raw reads are in SRA. The BioProject record lists 958 SRA experiments, but that is a library/run count, not 958 independent human donors. Donor is the biological unit, and the actual cell/sample metadata must be reconciled before disease comparisons.

## 6. Provenance sources

- MassIVE dataset summary: `https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?task=b0735941bba047119c03dec7596e8820`
- MassIVE file browser: `https://massive.ucsd.edu/ProteoSAFe/dataset_files.jsp?task=b0735941bba047119c03dec7596e8820`
- OmicsDI record: `https://www.omicsdi.org/dataset/massive/MSV000093843`
- GEO sample examples: GSM8343730, GSM8343805, GSM8343784, GSM8344171.
- BioProject: PRJNA1126733.

No peptide detection or non-detection result is claimed.
