# Public Dataset Recovery Notes — SIMALR

**Revision branch:** simalr-revision-2027  
**Updated:** 2026-12-26  
**Status:** metadata reconnaissance only; files have not yet been downloaded or analyzed in this environment.

## 1. Primary bulk islet dataset: GSE251911

NCBI GEO identifies GSE251911 as RNA-seq of primary human pancreatic islets exposed ex vivo to inflammatory cytokines or ER stress. The series reports 58 samples and makes two supplementary raw-count matrices available:
- GSE251911_CYT_RNA-seq_Raw_Count_Matrix.txt.gz
- GSE251911_ERS_RNA-seq_Raw_Count_Matrix.txt.gz

The GEO record describes the cytokine condition as IL-1β + IFN-γ, compared with untreated control; the ER-stress condition is thapsigargin compared with DMSO. The record describes 24-hour exposure. GEO sample-level records report paired-end 2×150 bp RNA-seq aligned to GRCh38/hg38 with STAR and counted using QoRTs.

Source: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251911

### Critical metadata reconciliation
The repository script labels the contrast generically as Cytokines and derives treatment and donor labels from sample names. The manuscript and related analyses must be checked carefully for any statement that TNF-α was included in this GSE251911 cytokine cocktail. The GEO series summary describes IL-1β + IFN-γ; do not state TNF-α was part of this experiment unless the sample metadata or original protocol independently confirms it.

The repository's reported 19 paired donors must be verified from the actual matrix columns and sample records. The series total of 58 samples spans the two stress experiments and must not be mistaken for the cytokine contrast sample count.

## 2. GSE235683 is not merely a generic annotation resource

GEO search identifies GSE235683 as “Interferons are the key cytokines acting on pancreatic islets in type 1 diabetes”, a separate 18-sample RNA-seq study of EndoC-βH1 beta cells treated with individual cytokines and controls. It is relevant as a possible independent cytokine-response resource, but its experimental system differs from primary human islets in GSE251911.

The original DESeq2 script reads GSE235683_processed_data.tsv to build an Ensembl-to-gene-symbol map. We must inspect the actual supplementary file and verify its columns and identifier versions before retaining that use. It should not be described as a matched primary-islet cohort.

Source: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE235683

## 3. Potential cell-context resource: GSE251730

GEO identifies GSE251730 as single-cell RNA-seq of cytokine-treated human islet cells, including 6-hour and 18-hour cytokine exposures. Sample-level supplementary matrices are available. This may help investigate cell-type context, but its treatment design and timing differ from GSE251911; it is not automatically a direct validation cohort for the same 24-hour cytokine condition.

Source: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251730

## 4. Retrieval and reproducibility policy

NCBI GEO documents public supplementary-file and FTP download routes. The revision should use scripted downloads, record retrieval dates and checksums, preserve the compressed source files where licensing and repository size permit, and document exact file names. GEO records and sample metadata should be retrieved alongside the matrices.

NCBI download guidance: https://www.ncbi.nlm.nih.gov/geo/info/download.html

## 5. Immediate verification checklist

- [ ] Download both GSE251911 count matrices.
- [ ] Retrieve all GSE251911 sample metadata and build an explicit sample sheet.
- [ ] Confirm donor identifiers, treatment labels, sample counts, pairing, and missing pairs.
- [ ] Confirm cytokine cocktail composition from the GEO protocol and original publication.
- [ ] Download and inspect the exact GSE235683 processed supplementary file used by the original script.
- [ ] Determine whether GSE235683 is needed only for annotation mapping or whether it was also used in biological analyses.
- [ ] Evaluate GSE251730 as a distinct cell-context analysis, not a direct matched replication.
- [ ] Record checksums and accession provenance before analysis.

No expression values, differential-expression results, or SIMALR-specific findings are claimed in this note. This is a public-record metadata audit only.


## 6. Primary-study protocol verified against the peer-reviewed paper

The peer-reviewed Cell Metabolism article corresponding to this dataset specifies the inflammatory treatment as **25 U/mL IL-1β plus 1,000 U/mL IFN-γ for 24 hours**, compared with untreated control. It does not describe TNF-α in this cocktail. This corrects any manuscript wording that attributes TNF-α to the GSE251911 experiment.

The paper frames these exposures as models of islet stress relevant to **type 2 diabetes**, not as a T1D case-control experiment. Therefore, the GSE251911 result can support a statement about cytokine responsiveness of human islets under this ex-vivo condition; by itself it cannot establish T1D-specific induction or a T1D disease mechanism.

The published study also reports that donor material was used across multiple assays and that sample numbers differ by assay. Do not infer the RNA-seq biological n from the overall donor count, the GEO series' total sample count, or SRA run count. The exact RNA-seq donor pairing must be reconstructed from the RNA-seq sample metadata, donor table, and count-matrix columns.

Primary article: Sokolowski et al., *Cell Metabolism* (2024), DOI: 10.1016/j.cmet.2024.09.006, https://pmc.ncbi.nlm.nih.gov/articles/PMC11798411/

## 7. Single-cell context resource: interpret conservatively

GSE251730 contains 23 GEO samples across untreated, individual cytokines, cytokine combinations, and time points (6 h and 18 h), with three experimental replicates represented in the sample naming. The associated publication reports heterogeneous and generally blunted cytokine responses in human islets, with a small cytokine-responsive population. This makes the dataset useful for testing whether SIMALR is detectable in particular islet cell populations, but not a direct replication of the 24-hour bulk GSE251911 contrast. Any cell-type claim must account for sparse lncRNA detection, replicate structure, and the possibility that the transcript is not captured in the single-cell 3' assay.

GSE251730 article: Stancill et al., *Function* (2024), DOI: 10.1093/function/zqae015, https://pubmed.ncbi.nlm.nih.gov/38985000/


## 8. Newly identified high-priority resource: GSE254985 and MSV000093843

A later, directly relevant study was identified during the expanded audit:

- **GSE254985** — CITE-seq / single-cell RNA-seq from cytokine-treated human donor islets, 48-hour cytokine cocktail; GEO reports nine records representing mRNA, antibody-derived tag (ADT), and hashtag oligo (HTO) libraries. The listed mRNA records include donor 20276 untreated and cytokine-treated samples, plus a 21024 mRNA sample. This is not a large multi-donor paired expression cohort. It is useful for cell-context exploration, but its donor-level replication is limited.
- The associated peer-reviewed paper is Nanaware et al., *Cell Reports* (2025), DOI: 10.1016/j.celrep.2025.115927, PMID 40684438.
- Critically, the same paper reports an **MHC immunopeptidomics** study of cytokine-treated human cadaveric islets: six non-diabetic donors, 48-hour exposure to IFN-γ, IL-1β, and TNF-α, and more than 4,300 peptides assigned across 60 MHC molecules. It reports both MHC-I and MHC-II peptide identifications and makes the mass-spectrometry dataset available as **MassIVE MSV000093843**.
- This resource is potentially much more relevant to the micropeptide hypothesis than the older immunopeptidomics cross-reference described in the original findings log. It must be searched directly for the full SIMALR peptide candidate set, not only exact 15-mer windows: MHC-II ligands can be nested peptides of variable length and may have modifications or sequence variants.
- The manuscript's previous statement that no SIMALR peptide was found in a public islet immunopeptidomics dataset must be revisited after this newer dataset is searched. Until then, neither a positive nor a negative result should be claimed.
- The 48-hour cytokine cocktail in this immunopeptidomics study includes TNF-α, IL-1β, and IFN-γ. Do not conflate it with GSE251911's 24-hour IL-1β + IFN-γ condition, which does not list TNF-α.

### Required next analyses

1. Obtain the published supplementary peptide tables and/or MassIVE search-result files, with full provenance and file hashes.
2. Normalize peptide strings conservatively (uppercase amino-acid sequence; retain modified and unmodified forms as separate records).
3. Compare all transcript-sense SIMALR-derived ORFs and candidate peptides against observed MHC-I and MHC-II sequences, including nested MHC-II ligands and allowed modifications.
4. Record the exact sample, HLA allele assignment, peptide-spectrum evidence, FDR/confidence fields, and whether the sequence occurs in isotype/bead controls as well as MHC immunoprecipitates.
5. Distinguish a sequence match from evidence of a SIMALR translation product: a matching peptide sequence alone does not prove its source protein when the sequence is shared by another protein or database entry.
6. Reassess any "no natural presentation detected" claim only after this resource and the original dataset have both been audited.

**Source records:** GEO GSE254985; MassIVE MSV000093843; Nanaware et al. 2025, DOI 10.1016/j.celrep.2025.115927.


## 9. Independent T1D beta-cell transcriptome resources

The same 2025 Cell Reports study also deposits **GSE255255**, a sorted human beta-cell RNA-seq dataset. GEO lists 24 records: 17 non-diabetic donors, three T1D donors, and four cytokine-exposure samples from two additional non-diabetic donors (two matched before/after pairs). The donor-level T1D group is small (n=3), so it is an exploratory disease-context check rather than definitive validation. The per-sample records report RSEM gene-level results and GENCODE hg38 v34 processing.

A separate earlier resource, **GSE121863**, compares sorted beta cells from 12 non-diabetic donors with four T1D donors. This is also relevant to testing whether SIMALR is detectable or altered in beta cells in established T1D. It does not test macrophage expression, and low/no beta-cell expression would not rule out a macrophage-restricted signal.

These resources should be analyzed separately from the GSE251911 cytokine-treated bulk-islet comparison:
- GSE251911: paired ex-vivo cytokine response in primary whole islets.
- GSE255255: sorted beta-cell T1D versus non-diabetic comparison (small T1D n), plus a separate two-donor cytokine pair.
- GSE121863: sorted beta-cell T1D versus non-diabetic comparison (n=4 T1D, n=12 non-diabetic).

For each, inspect the exact annotation version and whether the transcript ID ENSG00000226004 / SIMALR is represented in the quantified feature set. Distinguish "not quantified/not detected" from "quantified with no differential expression." Do not combine normalized expression values from different studies into one model without a justified harmonization strategy.

**Sources:** GSE255255; GSE121863; Nanaware et al. 2025, DOI 10.1016/j.celrep.2025.115927.
