# Provenance discrepancy: manuscript immunopeptidomics claim vs repository record

**Date reviewed:** 2026-12-26  
**Repository:** `rucas97/T1D_DarkGenome`  
**Branches inspected:** `master`, `simalr-revision-2027`

## Executive finding

The Research Square manuscript states that four MSV000093843 identification files were downloaded, 7,507 unique peptide sequences extracted, and compared with 4,474 SIMALR ORF-derived 8–15-mers, yielding no matches.

However, the repository's own tracked artifacts do not currently substantiate that analysis:
- `scripts/42_immunopeptidomics_crosscheck.R` on `master` is explicitly a placeholder. It only prints an instruction to download IEDB ligand data and says the immunopeptidomics cross-check is not yet executed.
- `results/tables/FINDINGS_LOG.md` lists the immunopeptidomics cross-check under “Next Steps” and states “HLA-II binding is computational prediction, not immunopeptidomics.”
- No immunopeptidomics input files, extracted 7,507-sequence table, 4,474-candidate table, match report, command log, checksums, or matching script were found in the repository tree reviewed for this audit.
- The prior conversation record on 2026-12-25 also stated that no MassIVE peptide files had yet been downloaded or matched in that work session.

These facts do not prove the manuscript's sequence comparison was never performed. It may have been run manually, in another local directory, in another environment, or after the repository snapshot represented by the tracked placeholder. But at present it is **not traceable or reproducible from the repository and available project artifacts**.

## Required reconciliation

Do not silently rewrite the manuscript as if the reported analysis never happened. Preserve the manuscript-reported result and label its provenance as unresolved until one of the following is obtained:
1. the four identification files and their exact source URLs/filenames;
2. the extracted 7,507-sequence file;
3. the 4,474-candidate sequence file or the original ORF/peptide-generation output;
4. the matching code or notebook, including fuzzy-match implementation;
5. any shell/R/Python logs, timestamps, checksums, and environment details.

If these artifacts cannot be recovered, the manuscript statement must be downgraded to an unverified reported analysis or removed from the reproducible Results section. A new analysis can then be run from accessible source files, if available.

## Scientific issues that remain even if the original search is recovered

1. The manuscript's ORF method explicitly scans three forward and three reverse frames. Reverse-complement ORFs of a transcript-oriented FASTA are not SIMALR translation products unless a separate antisense transcript is independently supported. The 4,474 candidate set must be stratified by orientation.
2. The manuscript's fuzzy matching is insufficiently specified. One-mismatch matching on a 9-aa core can generate chance matches; its exact implementation, mismatch positions, and null/background rate must be reported. Exact sequence matching and fuzzy matching must be separate outputs.
3. The sequence search is against already identified peptides, not a custom re-search of raw spectra. If the original MS search database lacked SIMALR ORFs, novel SIMALR sequences absent from the search database could not have been assigned as SIMALR products.
4. The manuscript says the MassIVE 48-hour IFN-γ + IL-1β + TNF-α condition was the same cocktail as its RNA-seq analysis. GSE251911 metadata describes a 24-hour IL-1β + IFN-γ treatment without TNF-α. These conditions must be described separately.
5. The current MassIVE record is labelled Partial Public and its browser-facing file page does not expose a usable file inventory. The historical availability and origin of the four files need verification.

## Current audit classification

| Item | Classification |
|---|---|
| Manuscript statement of 7,507 identified sequences | Reported, not independently verified |
| Four identification files | Reported, files not recovered |
| 4,474 SIMALR 8–15-mer candidate set | Reported, source file not recovered |
| Exact matching implementation | Not available |
| One-mismatch fuzzy matching implementation | Not available |
| Negative result | Manuscript-reported, not reproducible from current artifacts |
| Corrected transcript-sense candidate search | Not run |
| Raw-spectrum custom database search | Access feasibility unresolved |

## Decision

The next action is provenance recovery, not another speculative interpretation. If the user has a local copy of any of the four MassIVE exports or the 7,507-sequence list, those artifacts should be imported with checksums. If not, we should attempt to recover the source from MassIVE/ProteomeXchange and contact the data submitter for missing files. Until then, use the wording “the preprint reports no sequence matches” rather than “we independently confirmed no SIMALR peptides.”
