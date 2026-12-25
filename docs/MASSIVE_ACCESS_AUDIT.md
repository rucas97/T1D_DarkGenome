# MassIVE MSV000093843 access and search-space audit

**Status date:** 2026-12-26  
**Dataset:** MSV000093843  
**MassIVE dataset task:** `b0735941bba047119c03dec7596e8820`  
**Execution status:** GNPS2 inventory recovered; a controlled islet HLA-DR MGF, blank-control mzIdentML, and dataset parameter XML downloaded and validated; targeted SIMALR re-search not yet performed.

## 1. Repository access finding

The authoritative MassIVE dataset summary resolves to:

`https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?task=b0735941bba047119c03dec7596e8820`

It identifies the accession as **MSV000093843**, titled *The Antigen Presentation Landscape of Cytokine-Stressed Human Pancreatic Islets*. The record is marked **Partial Public**. The browser-facing page does not populate a visible number-of-files, total-size, or spectra count. A separate GNPS2 dataset-cache query has now recovered a machine-readable inventory of 157 file records. The Partial Public label therefore does not mean that no files are available; it remains important to distinguish indexed metadata from verified file downloads.

The MassIVE summary describes the study as MHC-I and MHC-II (HLA-DR, HLA-DQ, HLA-DP) peptide elution from cytokine-treated human islets and homologous spleen donors. The record displays a CC0 1.0 dataset license. The MassIVE summary also warns that this imported dataset may not contain all raw spectra originally deposited in PRIDE and that available spectra may consist only of processed peak lists suitable for reanalysis.

## 2. What this means for the SIMALR test

The resource is biologically relevant, and a limited public subset is now demonstrably downloadable. The following remain separate requirements for a complete, controlled SIMALR re-search:
- original vendor raw files, or an open peak-list representation such as mzML/mzXML/mgf;
- sample/fraction metadata linking each file to tissue, donor, treatment, and HLA immunoaffinity fraction;
- original identification result files and search parameters;
- control-bead and isotype-control results needed to reproduce nonspecific-peptide filtering.

If only processed peak lists are available, a custom search may still be feasible, but its limitations must be documented. If no spectra are publicly accessible, request the missing files from the lead contact or locate the corresponding original ProteomeXchange/PRIDE deposit.

## 3. Published search-space caveat refined

The published methods include a conventional human UniProt search and additional custom sequence searches for selected fusion peptides. The principal human-proteome search cannot assign a novel SIMALR ORF peptide to SIMALR unless that sequence is explicitly present in the search database. Thus, the paper's reported peptide inventory is not a comprehensive negative test for hypothetical lncRNA ORFs.

A custom re-search must use the verified transcript-sense SIMALR ORFs, a documented human proteome, contaminants, and an appropriate decoy construction. The search database and FDR strategy must be frozen before searching. Results must be checked against the study's control-bead and isotype-control evidence.

## 4. Immediate access workflow

1. GNPS2 inventory and a controlled subset download have succeeded; the remaining files should be retrieved selectively, not in bulk.
2. Obtain the corresponding islet HLA-DR/DQ/DP MGF and mzIdentML files, then expand to the second islet set and relevant blanks.
3. Determine whether the vendor RAW files are fully downloadable; the initial byte-range probe returned HTTP 200 but the server did not honor the range header, so only 4 KB was read and no full RAW file was downloaded.
4. Record exact filenames, file sizes, SHA-256 checksums, sample mapping, and licensing.
5. Freeze a custom target-decoy search database and validation plan before running the SIMALR search.

## 5. Related Patch-seq dataset note

GSE270484 sample records identify human donor islet cells, Smart-seq2, GRCh38 alignment, and htseq-count gene counts. Individual GEO sample pages state that supplementary files are not provided and raw reads are in SRA. The BioProject record lists 958 SRA experiments, but that is a library/run count, not 958 independent human donors. Donor is the biological unit, and the actual cell/sample metadata must be reconciled before disease comparisons.

## 6. Provenance sources

- MassIVE dataset summary: `https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?task=b0735941bba047119c03dec7596e8820`
- MassIVE file browser: `https://massive.ucsd.edu/ProteoSAFe/dataset_files.jsp?task=b0735941bba047119c03dec7596e8820`
- OmicsDI record: `https://www.omicsdi.org/dataset/massive/MSV000093843`
- GEO sample examples: GSM8343730, GSM8343805, GSM8343784, GSM8344171.
- BioProject: PRJNA1126733.

No peptide detection or non-detection result is claimed.


## 7. GNPS2 inventory and controlled download verification (2026-12-26)

The GNPS2 dataset-cache endpoint returned HTTP 200 and a complete CSV inventory for MSV000093843:
- 157 file records in total.
- 52 vendor .raw files, approximately 37.66 GB combined.
- 52 .mgf peak-list files, approximately 236.31 MB combined.
- 52 .mzid identification-result files, approximately 699.46 MB combined.
- One ccms_parameters/params.xml file (35,670 bytes).

The dataset-cache rows report file_processed=No, zero parsed spectra_ms1/spectra_ms2, and blank instrument vendor/model fields for all 157 entries. These are GNPS2 indexing fields; they are not evidence that the underlying MGF or RAW files contain no spectra.

### 7.1 Files downloaded and integrity checked

A controlled download through the MassIVE/ProteoSAFe route recovered:
- ccms_parameters/params.xml: 35,670 bytes; SHA-256 a38727937a0de91f3763b44c2e2aaa58f6853617fb9873b995ae52c2ea85dedc.
- peak/20201202_Lumos_Stern_Islet_Set1_DR_2.mzid_20201202_Lumos_Stern_Islet_Set1_DR_2.MGF: 1,760,948 bytes; SHA-256 7fc82b6ab297a87822cd681225a1f4196aa7dbd861c38a861ccb402a169c1914. It contains 1,393 balanced BEGIN IONS / END IONS blocks and is a valid MS/MS peak-list input.
- library/20201202_Lumos_Stern_Islet_Set1_blank_1.mzid: 4,090,107 bytes; SHA-256 53f9ab0684d2bb52dd2758b03b0199df269020bc95c189b83b64773b78da61e2.

The blank-control mzIdentML file contains 917 SpectrumIdentificationResult elements, 997 SpectrumIdentificationItem elements, 1,004 DBSequence elements, 816 Peptide elements, and 1,405 PeptideEvidence elements. It identifies Mascot in Proteome Discoverer 2.1.1.21 and Scaffold 5.2.2. Its search database includes SwissProt_Human_20190409_v31.fasta (42,484 sequences), not a SIMALR ORF database.

The same blank-control mzIdentML protocol records:
- non-specific enzyme specificity and zero missed cleavages;
- precursor tolerance of ±5 ppm;
- fragment tolerance of ±0.025 Da;
- variable N-terminal glutamine-to-pyroglutamate modification (−17.026548 Da);
- variable methionine oxidation (+15.994915 Da).

This is direct evidence from one file only. The published methods section describes tolerances of 10 ppm and 0.05 Da; the discrepancy must be reconciled across individual mzIdentML files before selecting parameters for a reproduction. Do not assume every run used identical settings.

### 7.2 Parameter-file and sample-design information

The downloaded params.xml describes the dataset as MHC-I and MHC-II (HLA-DR, HLA-DQ, HLA-DP) bound-peptide elution from cytokine-treated human pancreatic islets and homologous spleen donors. It lists oxidized methionine and N-terminal glutamine pyroglutamate as variable modifications. Its raw_files, peak_list_files, and library_files fields provide sample-level file mapping for the dataset.

### 7.3 Interpretation and next steps

The controlled MGF download establishes that at least one islet HLA-DR MS/MS peak list is publicly retrievable and structurally valid. The initial RAW-file probe for raw/20201202_Lumos_Stern_Islet_Set1_DR_2.raw received HTTP 200; only 4,096 bytes were read, and the server did not honor the HTTP Range request. This is a connectivity check, not a complete RAW-file download.

The GNPS2 download-link endpoint intermittently returned HTTP 429. The repository's direct MassIVE/ProteoSAFe download route succeeded for the files above. Additional targeted downloads should use the verified direct route with checksums and limited scope.

No SIMALR-specific spectra search has been run yet. The MGF file is now a viable input for a controlled re-search, but the DR mzIdentML, remaining HLA-II MGF files, second-set replicates, and matched controls should be recovered before drawing any dataset-level conclusion.


### 7.4 Expanded islet HLA-II Set 1 pilot

A second automated run recovered all nine requested files (the parameter XML plus MGF and mzIdentML pairs for DR, DQ, DP, and the blank control). Every downloaded file matched the GNPS2 inventory byte size. The four MGF files contain valid, balanced ion blocks:

| Fraction | MGF spectra | mzIdentML spectrum-identification results | mzIdentML PSM items | Unique peptide sequences |
|---|---:|---:|---:|---:|
| Islet HLA-DR | 1,393 | 1,393 | 1,445 | 1,095 |
| Islet HLA-DQ | 995 | 995 | 1,110 | 797 |
| Islet HLA-DP | 1,108 | 1,108 | 1,173 | 885 |
| Islet blank | 917 | 917 | 997 | 792 |
| **Total** | **4,413** | **4,413** | **4,725** | — |

All four mzIdentML files independently report the same 42,484-sequence human Swiss-Prot database, Mascot in Proteome Discoverer 2.1.1.21, Scaffold 5.2.2, non-specific cleavage, ±5 ppm precursor tolerance, ±0.025 Da fragment tolerance, N-terminal pyroglutamate, and methionine oxidation.

A sequence-level comparison was performed against the peptide sequences recorded in each of these four mzIdentML files. For both the GENCODE v46 and RefSeq candidate sets, the comparison found:
- zero exact full-sequence overlaps;
- zero I/L-equivalent full-sequence overlaps;
- zero exact 9-mer-core overlaps.

This is a reproducible negative comparison against the peptides assigned by the original Swiss-Prot-only search. It does not test whether unassigned spectra could represent SIMALR products, because SIMALR ORFs were not present in the recorded search database.

The four MGF files are now a validated, small pilot set for a custom target-decoy search: three islet HLA-II fractions plus the matched blank. The next search must use the full human background database, candidate SIMALR ORFs, matched background lncRNA ORFs, contaminants, and decoys. The original-era Swiss-Prot FASTA recovery remains unresolved; the MZID database sequence count (42,484) is pinned for that recovery task.


### 7.5 Archived Swiss-Prot release comparison

The official UniProt 2019_03 Swiss-Prot-only archive was recovered from the previous-releases directory. Archive size: 1,428,784,816 bytes; archive SHA-256: 7282ee5b61ab35a042dc102cd4a21749194f0f82d3f7301e10b94b754c64e645.

Filtering its canonical and alternative-splice FASTA members to human sequences yielded:
- 20,418 canonical human records;
- 22,014 human alternative-splice records;
- 42,432 combined sequence records;
- filtered FASTA size 29,157,774 bytes;
- filtered FASTA SHA-256 3ea44c611de4973c9087c4d8a85eff2f0b2abb018d084f044e3cbeb60cb145a5.

This is 52 sequences fewer than the 42,484 database sequences reported by the MassIVE mzIdentML files. It is therefore a nearby-release proxy, not the exact original FASTA.

A direct comparison of the four recovered mzIdentML files with the 2019_03 human FASTA identified 11 unique accession/sequence pairs that were absent or sequence-different. These included engineered/custom sequences (D27Kif5a, KIF5A_Isoform2, ShortKif5a, dCas9_mCherry_APEX2), bovine albumin, and human protein sequence/isoform differences (including FBN1, GAGE1/GAGE4, and TMPSD). The mzIdentML DBSequence records point to the original 2019 database file, so these entries were part of the recorded search database rather than merely annotations added after the search.

This shows that the original database was not a strict human-only Swiss-Prot set, despite its filename. The 2019_03 archive alone cannot reproduce it. The 2019_02 archive is being checked as the closest earlier official release; the exact 20190409 FASTA remains unrecovered. Until the original FASTA or a fully reconciled equivalent is available, any custom SIMALR search using the 2019_03 set must be labelled a nearby-release reconstruction and include documented auxiliary/contaminant sequences.


### 7.6 Closest prior-release database comparison: UniProt 2019_02

The official 2019_02 Swiss-Prot-only archive was also recovered. Filtering its canonical and alternative-splice FASTA members to human sequences yielded:
- 20,420 canonical human records;
- 22,015 human alternative-splice records;
- 42,435 combined sequence records;
- archive size 1,423,072,023 bytes; archive SHA-256 4c2d7f6da0efd0b896c7410c1004e49936cdf5160864ef0fff118083972ff176;
- filtered FASTA size 29,159,786 bytes; SHA-256 0778eada0104e91e9719b749dea2de367b7be16711e655084eef338789768380.

This is 49 sequences fewer than the 42,484 sequences reported in the original mzIdentML SearchDatabase. It is the closest prior official release tested and is closer by count than 2019_03.

Crucially, comparison of all DBSequence records in the four pilot mzIdentML files against the 2019_02 human FASTA found **zero human accession sequence mismatches**. All 4,168 DBSequence records were accounted for by the 2019_02 human FASTA except six unique auxiliary accession/sequence pairs:
- D27Kif5a (1,037 aa);
- KIF5A_Isoform2 (943 aa);
- ShortKif5a (998 aa);
- dCas9_mCherry_APEX2 (2,061 aa);
- P02652-2 / APOA2_HUMAN (103 aa);
- P02769 / ALBU_BOVIN (607 aa).

These six sequences are present in the mzIdentML identification records but absent from the human-only 2019_02 FASTA. The original database therefore included at least some auxiliary/contaminant/construct sequences in addition to the human Swiss-Prot set. The 49-sequence total discrepancy is not fully explained; 43 further entries are not accounted for by the six auxiliary sequences observed in this four-file pilot.

**Decision for the pilot search:** use the 2019_02 human FASTA as the closest prior-release human background, add the six MZID-observed auxiliary sequences and a versioned contaminant FASTA, and label the database as a reconstructed proxy. Do not call it the exact original 20190409 FASTA. The original FASTA or a complete list of its additional 49 sequences should still be requested from the study authors if exact reproduction is required.


### 7.7 Full GNPS2/MassIVE file inventory recovered

The GNPS2 Datasette filename inventory endpoint returned HTTP 200 and 157 rows for MSV000093843:
- 52 MGF peak-list files;
- 52 mzIdentML identification files;
- 52 vendor RAW files;
- 1 XML search-parameter file.

The four-file Set1 pilot (DP, DQ, DR, blank) was downloaded from MassIVE with HTTP 200. Each downloaded MGF and mzIdentML file matched the byte size recorded in the inventory. The MGF files contained 1,393, 995, 1,108, and 917 spectra respectively. This confirms that at least these pilot files are publicly retrievable; the remaining 48 MGF/mzIdentML pairs and all 52 RAW files have not yet been bulk-downloaded or independently integrity-checked.

**Scope note:** the initial Comet workflow is a four-MGF pilot, not a full 52-file reanalysis. If the pilot search is technically validated, expand to the relevant islet DR/DQ/DP and matched blank/spleen controls, with W632/class-I files retained as a separate comparison set. Do not generalize pilot results to the entire MassIVE dataset.


### 7.8 Dataset-level sample mapping from ccms_parameters/params.xml

The public params.xml confirms the dataset description: MHC-I and MHC-II (HLA-DR, HLA-DQ, HLA-DP) peptide elution from cytokine-treated human pancreatic islets and homologous spleen donors. Its peak_list_files, library_files, and raw_files mappings enumerate the same 52 MGF, 52 MZID, and 52 RAW entries. The file also records the study-level variable modifications as oxidized methionine and N-terminal glutamine pyroglutamate. It is an upload/workflow manifest, not a complete search-parameter file; detailed precursor/fragment tolerances and modification definitions are recovered from the MZID records.


### 7.9 Inventory size and retrieval plan

Inventory-reported aggregate sizes:
- 52 MGF peak lists: 236.3 MB.
- 52 MZID identification files: 699.5 MB.
- 52 vendor RAW files: 37.66 GB.
- 1 workflow params XML: 35.7 KB.

The full MGF/MZID set is feasible to retrieve for a staged reanalysis; the 37.66 GB vendor RAW set is intentionally deferred because the public MGF peak lists are already available. A size-verified downloader is now committed at scripts/reconstruction/download_massive_mgf_mzid.py. It has not yet been run across the complete inventory. The current pilot remains restricted to four verified Set1 files.


### 7.10 Preliminary sample-class inventory

Cross-referencing the 52 MGF paths with the params.xml upload mapping gives the following filename-based grouping (not donor-level inference):
- Islet HLA-II fractions: 18 files (DR/DQ/DP across six acquisition sets).
- Islet blanks: 6 files.
- Islet W632 fractions: 7 files.
- Additional islet LB3_1 file: 1.
- Spleen HLA-II fractions: 12 files (DR/DQ/DP across four acquisition sets).
- Spleen blanks: 4 files.
- Spleen W632 fractions: 4 files.

This grouping is useful for designing the expanded search: prioritize islet DR/DQ/DP, compare against islet blanks, and retain spleen and W632 data as separate tissue/class controls. The labels do not establish independent donor counts; donor/sample metadata must be recovered before biological replication claims.
