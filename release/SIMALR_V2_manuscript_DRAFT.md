# SIMALR (LINC02528) at the 6q23 autoimmune susceptibility locus: transcript-level reconstruction and evaluation of candidate micropeptides in type 1 diabetes

**DRAFT FOR SCIENTIFIC AND AUTHOR REVIEW — NOT SUBMISSION-READY**

[AUTHOR LIST AND AFFILIATIONS TO BE RECONCILED WITH VERSION 1]

## Abstract

**Background:** SIMALR (LINC02528) is a long non-coding RNA previously characterized in human macrophages and located within the 6q23 autoimmune susceptibility region. An earlier preprint proposed that SIMALR-derived micropeptides might contribute to HLA class II antigen presentation in type 1 diabetes (T1D). We reassessed the transcript reference, candidate open reading frames (ORFs), and available published islet immunopeptidomics evidence.

**Methods:** We evaluated RefSeq NR_149097.1 and GENCODE v46 transcript models for SIMALR. Transcript-oriented cDNA sequences were scanned in three reading frames for complete ATG-to-first-in-frame-stop ORFs of at least eight amino acids. Overlapping 8–15-aa windows were compared with normalized peptide sequences in supplementary tables from a published cytokine-stressed human-islet immunopeptidomics study. The original repository, analysis scripts, and archived expression outputs were audited for provenance and reproducibility.

**Results:** The GENCODE v46 models yielded nine candidate ORFs and 962 unique overlapping 8–15-aa peptide sequences; the independent RefSeq transcript yielded five ORFs and 422 unique sequences, all represented within the GENCODE candidate set. No exact full-sequence, contiguous-subsequence, I/L-equivalent, or exact 9-mer-core matches were detected against the published peptide tables inspected. This comparison is limited to already assigned peptide sequences and cannot exclude peptides absent from the source study's search database. The archived repository contains a 19-donor expression summary reporting positive SIMALR changes in all donors, but the raw-count and sample-metadata reconstruction has not yet been independently completed; those expression estimates are therefore treated as legacy, unverified derived results rather than confirmed V2 findings. No evidence in the analyses reported here establishes natural translation, HLA presentation, T1D-specific immune recognition, or a causal role for SIMALR at the locus.

**Conclusions:** Transcript-sense ORFs can be enumerated computationally, but the available evidence does not support the proposed micropeptide-mediated antigen hypothesis. The hypothesis remains unsubstantiated rather than disproven.

**Keywords:** SIMALR; LINC02528; long non-coding RNA; type 1 diabetes; 6q23; TNFAIP3; open reading frame; immunopeptidomics; HLA class II.

## Introduction

Long non-coding RNAs (lncRNAs) are transcripts conventionally defined by the absence of established protein-coding capacity. Short open reading frames occur in many lncRNAs, however, and computational ORF enumeration alone cannot determine whether a transcript is translated or whether any translation product is stable, processed, naturally presented by HLA molecules, or recognized by T cells. Each of these is a distinct evidentiary step.

SIMALR, also annotated as LINC02528, is located in the 6q23 region containing the autoimmune-associated TNFAIP3 locus. Cynn and colleagues characterized SIMALR in human macrophages and linked it to macrophage survival through NTN1 (Netrin-1). That work provides biological context for SIMALR as a macrophage-associated lncRNA, but does not establish its cell of origin in bulk pancreatic-islet datasets or a causal connection to T1D susceptibility.

The initial preprint proposed that SIMALR might generate micropeptides with HLA class II-binding potential. The present revision narrows the question. We first resolve the transcript orientation and annotation models, then enumerate candidate ORFs only in transcript-sense sequence, and finally compare candidate peptide windows with publicly reported peptide strings from cytokine-stressed human islets. We distinguish sequence-level absence from raw-spectrum evidence and computational candidates from demonstrated translation or antigen presentation.

## Materials and methods

### Study design and evidence hierarchy

This is a computational reassessment of public sequence annotations, archived project outputs, and published supplementary immunopeptidomics tables. Evidence is classified as (i) deterministic reconstruction from pinned sequence inputs, (ii) comparison against published assigned peptide strings, or (iii) legacy derived output whose original inputs and complete execution path are not yet independently reproduced.

### Transcript references and orientation

SIMALR is identified as LINC02528 (HGNC:53554; Ensembl gene ENSG00000226004; NCBI Gene 105378020). The RefSeq transcript NR_149097.1 is 575 nt. GENCODE v46 contains two transcript models: ENST00000417932.1 (SIMALR-201; 573 nt) and ENST00000689325.1 (SIMALR-202; 359 nt). These FASTA sequences are already oriented 5′ to 3′ in transcript direction. The gene's negative genomic strand does not justify reverse-complementing a transcript-oriented cDNA sequence.

### ORF enumeration

Each transcript was scanned in its three transcript-sense reading frames. Candidate ORFs were required to begin with ATG, terminate at the first in-frame TAA, TAG, or TGA, and encode at least eight amino acids. Nested ATG starts were retained as separate candidates. Stop codons were included in nucleotide end coordinates but excluded from the translated peptide. This procedure enumerates sequence-derived candidates; it is not a translation assay.

### Peptide-window generation

All overlapping windows of 8–15 amino acids were generated from the candidate ORF peptide sequences. Repeated sequences were retained in provenance-aware row outputs and separately deduplicated for unique-sequence comparisons.

### Published immunopeptidomics comparison

Candidate windows were compared with normalized peptide strings in supplementary tables from Nanaware et al., “The antigen presentation landscape of cytokine-stressed human pancreatic islets” (Cell Reports, 2025; DOI: 10.1016/j.celrep.2025.115927). Tables included HLA-DR, HLA-DP, HLA-DQ, MHC-I, combined MHC-II, PTM-annotated islet peptides, and additional peptide lists. Matching modes were evaluated separately: exact full sequence, candidate as a contiguous subsequence of a longer ligand, I/L-equivalent sequence, and exact 9-mer core. This is a comparison against published assigned peptide strings, not a re-search of raw mass-spectrometry spectra.

### Repository and provenance audit

The original preprint's reported MassIVE peptide comparison was checked against the tracked repository. The reviewed repository snapshot did not contain the four reported identification files, the extracted 7,507-sequence list, the original 4,474-candidate list, or an executable matching implementation. The relevant historical script was a placeholder and the findings log listed the cross-check as a future step. This discrepancy does not prove that the analysis was never performed; it means it cannot currently be independently reproduced from the tracked project record.

### Expression-analysis provenance

The repository contains a derived 19-donor SIMALR table whose stored values are all positive and have a mean log2 fold change of approximately +5.06. The original script proposes a paired DESeq2 model, but source-code review identified unresolved sample-name, control-assignment, pairing, filtering, and annotation assumptions. The public-count reconstruction and sample-sheet validation have not yet been completed. Accordingly, these archived values are not treated as independently reproduced expression evidence in this revision.

## Results

### Transcript models and candidate ORFs

The GENCODE v46 transcript-sense scan identified nine complete candidate ORFs of at least eight amino acids: five in SIMALR-201 and four in SIMALR-202. The 1,170 overlapping 8–15-aa windows represented 962 unique sequences. SIMALR-201 contributed 594 window rows and 422 unique sequences; SIMALR-202 contributed 576 rows and 576 unique sequences. The independent RefSeq NR_149097.1 scan identified five ORFs and 594 windows representing 422 unique sequences; all RefSeq candidate windows were represented in the GENCODE set. These counts describe computational candidates and do not imply translation.

### Comparison with published islet peptide tables

The GENCODE candidate set (962 unique sequences) and RefSeq candidate set (422 unique sequences) were compared against the normalized published peptide strings. For the GENCODE set, the inspected tables included 521 unique HLA-DR sequences, 55 HLA-DP, 190 HLA-DQ, 3,573 MHC-I, 742 combined MHC-II, 948 PTM-normalized sequences, 1,111 sequences in an additional figure-associated table, and 553 HPAP-eluted sequences. No exact full-sequence, proper-subsequence, I/L-equivalent, or exact 9-mer-core matches were detected in any comparison. The RefSeq set likewise produced zero matches under each matching mode.

### Limits of the peptide-table comparison

The source study's assigned peptide tables reflect the database and search workflow used by that study. The source search database was not documented as containing the candidate SIMALR ORFs. A novel ORF absent from the search database cannot be assigned to SIMALR in the resulting identified-peptide list. Therefore, zero matches in the published tables cannot establish absence of SIMALR translation or natural presentation in the underlying spectra.

### Expression results retained as legacy output

The tracked per-donor table contains 19 positive SIMALR log2 fold-change values (mean approximately +5.06; range approximately +3.36 to +6.50). The original manuscript also reported a DESeq2 treatment coefficient of +6.31 with adjusted p = 2.9 × 10⁻⁴⁵. These values are retained as historical reported outputs, but are not presented as independently reproduced results because the source count matrix, sample mapping, and analysis model have not yet been fully reconciled and rerun within the revision workflow.

## Discussion

This reassessment changes the interpretation of the proposed SIMALR micropeptide hypothesis. The transcript reference and ORF candidate set can be reconstructed in a biologically appropriate orientation. The negative-strand genomic location of SIMALR does not create a second translation orientation for an already transcript-oriented cDNA. The earlier six-frame candidate-generation strategy therefore included reverse-complement candidates that should not be interpreted as SIMALR translation products without an independently supported antisense transcript.

The corrected transcript-sense scan identifies short candidate ORFs, as expected for a sequence of this length and composition. ORF presence is not evidence of translation. The subsequent comparison found no exact candidate matches in the published peptide strings inspected. This is a useful, reproducible sequence-level negative result, but its scope is limited by the source study's search database. It cannot exclude unsearched novel ORFs in raw spectra, and it cannot substitute for a custom-database spectral search with appropriate target-decoy control and validated peptide- and PSM-level false-discovery rates.

The evidence does not establish natural translation, HLA class II presentation, T-cell recognition, or a T1D-specific autoantigen role for SIMALR. Predicted HLA binding, if performed, would remain a computational prioritization step and would not bridge these gaps. The revised manuscript therefore does not retain the earlier claim that SIMALR encodes HLA class II-binding micropeptides as an established finding.

SIMALR's prior macrophage characterization remains relevant background. However, bulk-islet expression cannot identify the cell type producing a transcript. Cytokine responsiveness in an ex-vivo islet experiment, even if confirmed by a fully reproduced analysis, would not establish T1D specificity, macrophage origin, or causality at the TNFAIP3 risk locus. The association of the genomic region with autoimmunity does not by itself establish a regulatory mechanism involving SIMALR.

Several limitations remain. First, the expression reanalysis requires a fully checked sample sheet and rerun from public raw count inputs before its numerical estimates can be elevated to independently reproduced V2 results. Second, the peptide comparison is limited to published assigned sequences and is not a raw-spectrum search. Third, transcript annotations differ between RefSeq and GENCODE; the two references were analyzed separately rather than treated as interchangeable. Fourth, the candidate ORF definition excludes non-AUG initiation and does not address ribosome occupancy or translation efficiency. Fifth, the present evidence does not establish cell-of-origin, natural presentation, immunogenicity, or genetic causality.

The appropriate conclusion is therefore not that SIMALR cannot be translated or can never contribute to antigen presentation. It is that the proposed micropeptide-mediated antigen hypothesis is not supported by the evidence currently available and analyzed here. It remains an open, unsubstantiated hypothesis.

## Conclusion

Transcript-sense reconstruction of RefSeq NR_149097.1 and GENCODE v46 SIMALR models identifies candidate ORFs and peptide windows, but no corresponding sequences were found in the published human-islet peptide tables examined. Because those tables are constrained by their original search database, this negative comparison does not exclude unsearched SIMALR products in raw spectra. Current evidence does not establish natural translation, HLA presentation, T1D-specific immune recognition, or a causal SIMALR mechanism. The proposed micropeptide antigen hypothesis should therefore be regarded as unsubstantiated, not confirmed and not definitively disproven.

## Data and code availability

The analysis code and versioned project records are available at https://github.com/rucas97/T1D_DarkGenome/tree/simalr-revision-2027. Pinned transcript references, derived ORF tables, peptide-comparison summaries, and figure assets are organized in the repository. Public source datasets and supplementary materials are cited in the repository documentation. Large third-party raw files are not redistributed unless their terms permit; source URLs and checksums should be retained in the corresponding manifests. The exact GEO sample sheet and complete rerun of the expression model remain outstanding and are explicitly identified as such.

## Declarations

- **Author contributions:** [TO BE COMPLETED FROM VERSION 1 AUTHOR RECORD]
- **Funding:** [CONFIRM]
- **Competing interests:** [CONFIRM]
- **Ethics approval:** [STATE PUBLIC-DATA / SOURCE-STUDY ETHICS POSITION]
- **Consent to participate:** [CONFIRM SOURCE-STUDY TERMS]
- **Acknowledgements:** [CONFIRM]
- **Corresponding author:** [CONFIRM EMAIL AND AFFILIATION]

## References

1. Cynn E, Li DY, O'Reilly ME, et al. Human Macrophage Long Intergenic Noncoding RNA, SIMALR, Suppresses Inflammatory Macrophage Apoptosis via NTN1 (Netrin-1). *Arterioscler Thromb Vasc Biol.* 2023;43(2):286–299. doi:10.1161/ATVBAHA.122.318353.
2. Nanaware PP, et al. The antigen presentation landscape of cytokine-stressed human pancreatic islets. *Cell Reports.* 2025. doi:10.1016/j.celrep.2025.115927.
3. Sokolowski et al. [Full citation for the GSE251911 source study to be verified against GEO and publisher metadata before submission].
4. GENCODE v46. Human gene annotation and transcript reference. https://www.gencodegenes.org/human/release_46.html.
5. NCBI RefSeq. SIMALR transcript NR_149097.1. https://www.ncbi.nlm.nih.gov/nuccore/NR_149097.1.
