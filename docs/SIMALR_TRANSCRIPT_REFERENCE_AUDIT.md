# SIMALR transcript identity and reference-sequence audit

**Gene:** SIMALR / LINC02528  
**HGNC:** HGNC:53554  
**Ensembl gene:** ENSG00000226004  
**NCBI Gene:** 105378020  
**Status:** authoritative gene identity confirmed; transcript-isoform reconciliation pending.

## 1. Authoritative current RefSeq record

NCBI Gene identifies SIMALR as a validated non-coding RNA gene on the minus strand of chromosome 6, cytoband 6q23.3, with a current GRCh38.p14 location of chr6:137,943,075–137,945,800 and a curated RefSeq RNA accession **NR_149097.1**. The NCBI record lists two exons for this RefSeq annotation.

Sources:
- NCBI Gene: https://www.ncbi.nlm.nih.gov/gene/105378020
- NCBI Nucleotide: https://www.ncbi.nlm.nih.gov/nuccore/NR_149097.1
- UCSC RefSeq annotation: https://genome.ucsc.edu/cgi-bin/hgc?c=chr6&db=hg38&g=ncbiRefSeqCurated&i=NR_149097.1

The RefSeq sequence is 575 nt and is already transcript-oriented. Because it maps to the minus strand, its sequence is the reverse-complement of the corresponding genomic plus-strand interval. Do not reverse-complement this cDNA again when searching for SIMALR ORFs.

## 2. Coordinate discrepancy requiring resolution

The preprint reports SIMALR coordinates chr6:137,943,079–137,957,657 (hg38), a span of approximately 14.6 kb. The current NCBI RefSeq gene annotation reports chr6:137,943,075–137,945,800, a span of 2.7 kb.

This difference likely reflects different annotation/transcript-set boundaries, but it must not be assumed. The preprint explicitly cites GENCODE v46, while the current RefSeq record is a separately maintained annotation. The GENCODE v46 transcript IDs and exon structures used to build `dark_genome_54_transcripts.fa` must be recovered.

A current third-party atlas lists multiple Ensembl transcript IDs for SIMALR, including ENST00000417932 and newer identifiers, but this is only a lead for transcript discovery, not the authoritative historical GENCODE v46 manifest.

## 3. Required sequence provenance

For every SIMALR sequence used in ORF prediction, record:
- annotation source and release (specifically GENCODE v46 for exact manuscript reproduction);
- Ensembl gene ID and transcript ID with version;
- chromosome, start, end, and strand;
- exon coordinates and spliced cDNA length;
- sequence checksum;
- whether the sequence is a full-length transcript, partial transcript, or representative isoform;
- whether the transcript was present in the original 54-transcript FASTA.

The current RefSeq NR_149097.1 should be included as an independent reference sequence, not silently substituted for the historical GENCODE v46 sequence.

## 4. Consequences for the ORF audit

The old manuscript and ORF script refer to all ORFs across three forward and three reverse frames, but the exact transcript FASTA and transcript-ID selection rule are not yet recovered. Therefore:
1. Reproduce the historical GENCODE v46 transcript FASTA first.
2. Identify which SIMALR transcript record(s) were actually scanned.
3. Run the corrected transcript-sense ORF finder separately for each verified transcript isoform.
4. Include NR_149097.1 as an independent RefSeq sensitivity reference.
5. Compare ORF sequences and peptide windows across isoforms; report isoform-specific candidates and do not collapse them without provenance.

No corrected ORF count or peptide-binding result is claimed.
