import tempfile
import unittest
from pathlib import Path

from scripts.reconstruction.recover_simalr_references import (
    extract_gene_fasta,
    extract_gene_gtf,
    fasta_records,
)


class ReferenceRecoveryTests(unittest.TestCase):
    def test_extracts_only_matching_gene_fasta_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.fa"
            target = Path(tmp) / "out.fa"
            source.write_text(">ENST1 gene:ENSG00000226004\nATGAAA\n>ENST2 gene:ENSG00000000001\nTTTCCC\n")
            found = extract_gene_fasta(source, target, "ENSG00000226004")
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0]["length_nt"], 6)
            self.assertEqual(len(list(fasta_records(target))), 1)

    def test_extracts_gene_gtf_features(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.gtf.gz"
            import gzip
            with gzip.open(source, "wt") as out:
                out.write('chr6\tHAVANA\texon\t1\t6\t.\t-\t.\tgene_id "ENSG00000226004.1"; transcript_id "ENST1.1";\n')
                out.write('chr6\tHAVANA\texon\t9\t12\t.\t-\t.\tgene_id "ENSG00000000001.1"; transcript_id "ENST2.1";\n')
            target = Path(tmp) / "out.gtf"
            self.assertEqual(extract_gene_gtf(source, target, "ENSG00000226004"), 1)
            self.assertIn("ENST1.1", target.read_text())


if __name__ == "__main__":
    unittest.main()
