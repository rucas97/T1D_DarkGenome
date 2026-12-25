# RefSeq transcript-sense ORF screen: SIMALR NR_149097.1

## Reference and provenance

The RefSeq record identifies SIMALR (LINC02528; NCBI Gene 105378020; HGNC:53554) as a validated non-coding RNA. UCSC's hg38 RefSeq Curated track reports transcript NR_149097.1 as 575 nt, aligned 100% to chr6:137943075-137945800 on the minus strand. The transcript FASTA was retrieved from the UCSC RefSeq mRNA Sequence page:

https://genome.ucsc.edu/cgi-bin/hgc?c=chr6&db=hg38&g=ncbiRefSeqSequence&i=NR_149097.1

The sequence is stored in `data/reference/SIMALR_RefSeq_NR_149097.1.fa`. Because this is a transcript sequence, it is already oriented 5' to 3' in transcript direction. The genomic minus-strand annotation is not a reason to reverse-complement this FASTA.

## Screen definition

The sequence was scanned in all three reading frames of the supplied transcript orientation. Candidate ORFs were required to:
- begin with ATG;
- terminate at the first in-frame stop codon;
- encode at least 8 amino acids;
- contain no ambiguous codons.

Nested ATG starts are retained as separate candidate ORFs. Stop codons are excluded from the translated peptide and included in the reported nucleotide end coordinate. Coordinates are 1-based inclusive on the transcript.

## Result

Five complete transcript-sense ORFs of at least 8 aa were identified:

| Start | End (incl. stop) | Frame | Length | Peptide |
|---:|---:|---:|---:|---|
| 79 | 126 | 1 | 15 aa | MQTHVKRNLEKQMPR |
| 233 | 388 | 2 | 51 aa | MKLPEYKSNCELQRVLENIMEEGIVYVNYRGLKRCRIGELKKPPLPVALRV |
| 290 | 388 | 2 | 32 aa | MEEGIVYVNYRGLKRCRIGELKKPPLPVALRV |
| 123 | 176 | 3 | 17 aa | MKRGFQTDSWLTFLSVV |
| 447 | 482 | 3 | 11 aa | MTGASLWSFIQ |

The two frame-2 candidates overlap; the 32-aa sequence is nested within the 51-aa ORF. They should not be interpreted as independent translation products without additional evidence.

Enumerating all overlapping peptide windows of lengths 8 through 15 aa from these five ORFs yields 594 rows before sequence deduplication. This is a combinatorial candidate count, not 594 unique peptides and not evidence of translation, processing, HLA binding, or natural presentation.

## Interpretation limits

- This is an independent RefSeq sensitivity screen, not a reconstruction of the original GENCODE v46 ORF set.
- The original manuscript's GENCODE v46 transcript set and exact isoform identifiers remain to be recovered.
- This screen only enumerates complete ATG-to-stop ORFs. It does not assess non-AUG initiation, incomplete ORFs, ribosome occupancy, proteomic evidence, or evolutionary conservation.
- The ORF screen does not establish that SIMALR is protein-coding. Nucleotide composition alone can generate short ORFs by chance.
- HLA-II binding prediction and immunopeptidomic matching remain separate downstream analyses.

## Reproduction

```bash
python scripts/reconstruction/transcript_sense_orf_finder.py \
  --fasta data/reference/SIMALR_RefSeq_NR_149097.1.fa \
  --output results/orfs/SIMALR_RefSeq_NR_149097.1_transcript_sense.tsv \
  --min-aa 8

python scripts/reconstruction/build_candidate_peptides.py \
  --orfs results/orfs/SIMALR_RefSeq_NR_149097.1_transcript_sense.tsv \
  --output results/immunopeptidomics/SIMALR_RefSeq_NR_149097.1_8_15mers.tsv \
  --min-length 8 --max-length 15
```

The public-source workflow run 51856917322 failed before downloading inputs because the GitHub Actions runner received a connection-refused error from the external host. This is an infrastructure/network failure, not a biological negative result. The small RefSeq sequence above was independently recovered through UCSC and screened separately; GENCODE v46 recovery remains pending.


## Reference validation and automated regression

The sequence in the checked-in FASTA was compared against the nucleotide sequence printed in the NCBI GenBank record's ORIGIN section. NCBI identifies NR_149097.1 as a validated 575-nt lncRNA and documents its two exons and supporting transcript/intron evidence (NCBI record: https://www.ncbi.nlm.nih.gov/nuccore/NR_149097.1). UCSC independently reports a 575-nt, 100%-identity alignment to the minus strand at chr6:137943075-137945800 (https://genome.ucsc.edu/cgi-bin/hgc?c=chr6&db=hg38&g=ncbiRefSeqCurated&i=NR_149097.1).

A regression test now checks the reference length and the exact five ORF sequences, frames, and coordinates. GitHub Actions run 51857018923 completed successfully:
https://github.com/rucas97/T1D_DarkGenome/actions/runs/51857018923

The test demonstrates software reproducibility for this pinned input. It does not demonstrate translation or peptide presentation.
