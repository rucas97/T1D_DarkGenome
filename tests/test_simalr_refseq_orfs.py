import unittest
from pathlib import Path

from scripts.reconstruction.transcript_sense_orf_finder import enumerate_orfs, read_fasta


class RefSeqSimalrORFTests(unittest.TestCase):
    def test_pinned_refseq_transcript_has_expected_transcript_sense_orfs(self):
        fasta = Path(__file__).parents[1] / "data/reference/SIMALR_RefSeq_NR_149097.1.fa"
        records = list(read_fasta(fasta))
        self.assertEqual(len(records), 1)
        header, sequence = records[0]
        self.assertIn("NR_149097.1", header)
        self.assertEqual(len(sequence), 575)

        observed = list(enumerate_orfs(sequence, min_aa=8))
        self.assertEqual(len(observed), 5)
        self.assertEqual(
            [(x["start_nt"], x["end_nt_inclusive"], x["frame"], x["length_aa"], x["peptide_aa"])
             for x in observed],
            [
                (79, 126, 1, 15, "MQTHVKRNLEKQMPR"),
                (233, 388, 2, 51, "MKLPEYKSNCELQRVLENIMEEGIVYVNYRGLKRCRIGELKKPPLPVALRV"),
                (290, 388, 2, 32, "MEEGIVYVNYRGLKRCRIGELKKPPLPVALRV"),
                (123, 176, 3, 17, "MKRGFQTDSWLTFLSVV"),
                (447, 482, 3, 11, "MTGASLWSFIQ"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
