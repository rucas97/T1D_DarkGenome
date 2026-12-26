# Transcript-sense ORF reconstruction design

**Branch:** `simalr-revision-2027`  
**Implementation:** `scripts/reconstruction/transcript_sense_orf_finder.py`  
**Tests:** `tests/test_transcript_sense_orf_finder.py`  
**Execution status:** committed but not executed against project data in this environment.

## Why this correction is required

The legacy `scripts/17_micropeptide_orf_finder.R` scans each FASTA transcript and its reverse complement, then searches three frames in each orientation. An Ensembl/GENCODE cDNA FASTA is already provided in transcript orientation. A gene's negative genomic strand is already reflected in the cDNA sequence; reverse-complementing that cDNA does not create another transcript product. Reverse-complement ORFs must therefore be excluded from SIMALR-derived peptide claims unless an independent antisense transcript is annotated and its sequence is separately supplied.

The legacy helper `%||%` is defined after its first use in the loop, so a clean-session run may fail unless that symbol happened to exist in the interactive R session. The legacy ORF scanner also retains only the first methionine before a stop in each translated frame, omitting nested downstream start codons.

## New implementation

The Python reconstruction script:
- reads multi-record FASTA using only the Python standard library;
- assumes the input sequences are already transcript-oriented;
- scans the three forward reading frames only;
- enumerates every ATG start before the next in-frame stop, retaining nested starts as distinct candidates;
- translates complete ATG-to-stop ORFs and excludes the stop from the peptide sequence;
- reports 1-based inclusive nucleotide coordinates, frame, peptide, and length;
- does not invent reverse-complement ORFs.

Default minimum length is eight amino acids to mirror the legacy threshold. Incomplete/no-stop ORFs are deliberately not included in this first strict catalogue; they should be a separately labelled sensitivity analysis, not silently mixed with complete ORFs. Alternative start codons should also be a separately prespecified sensitivity analysis.

## Unit-test coverage authored

The tests cover a simple complete ORF and coordinates, nested start enumeration, the absence of reverse-complement scanning, and ambiguous-codon handling. They are committed but have not been run. The script must not be treated as validated until tests pass in a clean Python environment and a reference FASTA is verified.

## Remaining prerequisites

1. Obtain the exact original FASTA and its provenance (annotation release, transcript IDs, genome build, source URL, SHA-256).
2. Verify that the record identified as SIMALR is the correct transcript and compare it with current authoritative transcript annotations.
3. Run the script in a clean environment and archive command, Python version, input hash, output hash, and test log.
4. Compare transcript-sense candidates against the legacy ORF catalogue and classify every removed, added, or altered candidate.
5. Only then regenerate peptide windows and HLA predictions.

No corrected ORF count or peptide-binding result is claimed in this document.
