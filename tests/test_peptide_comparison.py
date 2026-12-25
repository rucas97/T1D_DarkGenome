import unittest
from scripts.reconstruction.build_candidate_peptides import build_windows
from scripts.reconstruction.compare_peptide_lists import normalize_peptide, il_equivalent, hamming_one_or_less


class PeptideComparisonTests(unittest.TestCase):
    def test_windows_keep_orf_provenance(self):
        row = {"transcript_id":"TX1","gene":"SIMALR","start_nt":"1","end_nt_inclusive":"15","frame":"1","peptide_aa":"MABCDEFG"}
        windows = build_windows([row], 3, 4)
        self.assertEqual(windows[0]["peptide"], "MAB")
        self.assertEqual(windows[0]["transcript_id"], "TX1")

    def test_modification_annotation_normalization(self):
        self.assertEqual(normalize_peptide("ACDM[+15.99]EF"), "ACDMEF")

    def test_ile_leu_mass_spec_equivalence(self):
        self.assertEqual(il_equivalent("PEPTIDE"), il_equivalent("PEPTLDE"))

    def test_one_substitution_is_separate_from_exact(self):
        self.assertTrue(hamming_one_or_less("ACDEFGHIK", "ACDEYGHIK"))
        self.assertFalse(hamming_one_or_less("ACDEFGHIK", "ACDEYYHIK"))


if __name__ == "__main__":
    unittest.main()
