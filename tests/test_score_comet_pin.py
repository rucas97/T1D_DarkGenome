import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "reconstruction" / "score_comet_pin.py"
SPEC = importlib.util.spec_from_file_location("score_comet_pin", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ReadPinTests(unittest.TestCase):
    def test_reads_all_protein_ids_after_proteins_column(self):
        header = "SpecId\tLabel\tXcorr\tPeptide\tProteins\n"
        row = "sample_10_2_1\t1\t3.25\tK.PEPTIDE.R\tT0000001\tT0018881\n"
        with tempfile.TemporaryDirectory() as tmp:
            pin = Path(tmp) / "sample.pin"
            pin.write_text(header + row, encoding="utf-8")
            parsed = MODULE.read_pin(pin)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["proteins"], ["T0000001", "T0018881"])
        self.assertEqual(parsed[0]["peptide"], "PEPTIDE")
        self.assertEqual(parsed[0]["label"], 1)

    def test_handles_single_protein_and_decoy_labels(self):
        header = "SpecId\tLabel\tXcorr\tPeptide\tProteins\n"
        row = "sample_11_2_1\t-1\t1.75\tR.ABCDEFGH.K\tDECOY_T0000001\n"
        with tempfile.TemporaryDirectory() as tmp:
            pin = Path(tmp) / "sample.pin"
            pin.write_text(header + row, encoding="utf-8")
            parsed = MODULE.read_pin(pin)
        self.assertEqual(parsed[0]["proteins"], ["DECOY_T0000001"])
        self.assertEqual(parsed[0]["label"], -1)


if __name__ == "__main__":
    unittest.main()
