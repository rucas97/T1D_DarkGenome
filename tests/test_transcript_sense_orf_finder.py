import unittest

from scripts.reconstruction.transcript_sense_orf_finder import enumerate_orfs


class TranscriptSenseOrfTests(unittest.TestCase):
    def test_simple_complete_orf(self):
        # ATG AAA CCC TAA -> MKP
        rows = list(enumerate_orfs("ATGAAACCCTAA", min_aa=3))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["peptide_aa"], "MKP")
        self.assertEqual(rows[0]["start_nt"], 1)
        self.assertEqual(rows[0]["end_nt_inclusive"], 12)

    def test_nested_starts_are_all_reported(self):
        # Both ATGs terminate at the same in-frame stop.
        rows = list(enumerate_orfs("ATGAAAATGCCCTAA", min_aa=1))
        peptides = {row["peptide_aa"] for row in rows}
        self.assertIn("MKM P".replace(" ", ""), peptides)
        self.assertIn("MP", peptides)

    def test_no_reverse_complement_orfs_are_invented(self):
        # This sequence has no forward ATG-started complete ORF.
        self.assertEqual(list(enumerate_orfs("TTATTTCAT", min_aa=1)), [])

    def test_ambiguous_codon_resets_candidate(self):
        rows = list(enumerate_orfs("ATGAAANNNCCCTAA", min_aa=1))
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
