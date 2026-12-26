# SIMALR GENCODE v46 transcript-sense ORF screen

## Scope and provenance

This report records a transcript-sense ORF screen performed on the GENCODE v46 SIMALR transcript FASTA recovered by the public-source workflow. The recovered FASTA contains two transcript records for ENSG00000226004:

| Transcript | GENCODE transcript name | Length |
|---|---|---:|
| ENST00000417932.1 | SIMALR-201 | 573 nt |
| ENST00000689325.1 | SIMALR-202 | 359 nt |

The source FASTA was downloaded from the GENCODE v46 EBI FTP endpoint and passed full gzip-stream validation. Its SHA-256 is recorded in the workflow artifact manifest. The GTF download failed in this run; transcript sequences were recovered directly from the official GENCODE transcript FASTA, not reconstructed from genomic sequence.

## ORF definition

The screen used the repository's transcript-sense ORF finder:
- supplied cDNA is already transcript-oriented; no reverse complement was generated;
- three forward reading frames were scanned;
- candidate ORFs start at ATG and terminate at the first in-frame TAA, TAG, or TGA;
- minimum peptide length was 8 aa;
- nested ATG starts were retained as separate candidate ORFs;
- terminal stop codons are included in nucleotide end coordinates but excluded from peptide sequences.

These are sequence-derived ORF candidates, not evidence of translation.

## Results

Nine complete candidate ORFs of at least 8 aa were identified:

| Transcript | Frame | Coordinates (1-based, inclusive; stop included) | Length | Candidate peptide |
|---|---:|---:|---:|---|
| ENST00000417932.1 | 1 | 235–390 | 51 aa | MKLPEYKSNCELQRVLENIMEEGIVYVNYRGLKRCRIGELKKPPLPVALRV |
| ENST00000417932.1 | 1 | 292–390 | 32 aa | MEEGIVYVNYRGLKRCRIGELKKPPLPVALRV |
| ENST00000417932.1 | 2 | 125–178 | 17 aa | MKRGFQTDSWLTFLSVV |
| ENST00000417932.1 | 2 | 449–484 | 11 aa | MTGASLWSFIQ |
| ENST00000417932.1 | 3 | 81–128 | 15 aa | MQTHVKRNLEKQMPR |
| ENST00000689325.1 | 1 | 67–192 | 41 aa | MTSTLLASCWGYTPTYRETSKQRHQHRNLRRDNQISICKPM |
| ENST00000689325.1 | 2 | 221–277 | 18 aa | MKRAGGATAWKDSMCFSG |
| ENST00000689325.1 | 3 | 42–164 | 40 aa | MASTLAPPDDLHIAGFLLGIHTYLPRDLQTETSTQKPPQR |
| ENST00000689325.1 | 3 | 177–224 | 15 aa | MQTHVKRNLEKQMPR |

The 51-aa and 32-aa ORFs in SIMALR-201 are nested candidates sharing the same in-frame stop. They should not be treated as independent translation products without supporting evidence.

## Peptide-window enumeration

All overlapping 8–15-aa windows were generated from the nine candidate ORFs:
- 1,170 total window rows (repeated sequences retained with transcript/ORF provenance);
- 962 unique peptide sequences across both GENCODE transcripts;
- SIMALR-201: 594 window rows and 422 unique sequences;
- SIMALR-202: 576 window rows and 576 unique sequences.

## Independent RefSeq sensitivity comparison

The separately pinned RefSeq NR_149097.1 transcript (575 nt) yielded five transcript-sense candidate ORFs and 594 overlapping 8–15-aa window rows, representing 422 unique peptide sequences.

All five RefSeq candidate ORF peptide sequences were also found among the five SIMALR-201 GENCODE v46 candidate ORFs. The 422 unique RefSeq-derived peptide windows were all represented in the GENCODE v46 candidate set. The additional SIMALR-202 transcript model contributed 540 further unique 8–15-aa sequences beyond the combined RefSeq/SIMALR-201 set.

This is an annotation/transcript-model sensitivity result. It does not establish that any candidate ORF is translated, processed, naturally presented by HLA, or recognized by T cells.

## Interpretation and limitations

1. The ORF screen is deterministic sequence analysis, not ribosome profiling, proteomics, or translation validation.
2. Short ORFs occur by chance in long non-coding transcripts; candidate enumeration alone does not demonstrate coding potential.
3. The transcript models are annotation-specific. The GENCODE v46 transcript FASTA should be retained as the primary reference for reproducing this screen; RefSeq NR_149097.1 is an independent sensitivity reference.
4. HLA-binding prediction should be performed only after the transcript/ORF candidate set is frozen and should include allele-specific thresholds, background controls, and explicit distinction between predicted binding and natural antigen presentation.
5. Any manuscript claim that SIMALR encodes micropeptides must remain provisional until independent translation and/or peptide-presentation evidence is obtained.

## Reproducibility

The public-source workflow artifact for run 51857582438 contains:
- the recovered GENCODE v46 transcript FASTA;
- the RefSeq NR_149097.1 FASTA;
- the recovery manifest with URLs, SHA-256 values, and download validation status;
- the RefSeq transcript-sense ORF table and RefSeq peptide-window table.

The revision workflow has been updated to enumerate GENCODE ORFs directly from `SIMALR_GENCODE_v46.fa` when that official FASTA is recovered. The earlier GTF/UCSC reconstruction step is no longer required for this direct-FASTA route.
