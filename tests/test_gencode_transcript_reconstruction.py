import tempfile
import unittest
from pathlib import Path

from scripts.reconstruction.reconstruct_gencode_transcripts_from_gtf import (
    parse_gtf, reconstruct
)


class GencodeTranscriptReconstructionTests(unittest.TestCase):
    def test_minus_strand_exons_are_reverse_complemented_and_ordered(self):
        # Genomic region positions 1..12. Minus-strand transcript uses exon
        # 2 (positions 9..12) before exon 1 (positions 1..4).
        gtf_text = (
            'chr6\tHAVANA\texon\t1\t4\t.\t-\t.\tgene_id "ENSG00000226004.2"; '
            'transcript_id "ENST_TEST.1"; gene_name "SIMALR"; transcript_name "SIMALR-TEST";\n'
            'chr6\tHAVANA\texon\t9\t12\t.\t-\t.\tgene_id "ENSG00000226004.2"; '
            'transcript_id "ENST_TEST.1"; gene_name "SIMALR"; transcript_name "SIMALR-TEST";\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.gtf"
            path.write_text(gtf_text, encoding="utf-8")
            txs = parse_gtf(path, "ENSG00000226004")
        # Genomic exon1=AACG -> CGTT; exon2=TTGC -> GCAA.
        records = reconstruct(txs, "AACGCCCC TTGC".replace(" ", ""), 0)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][1], "GCAACGTT")


if __name__ == "__main__":
    unittest.main()
