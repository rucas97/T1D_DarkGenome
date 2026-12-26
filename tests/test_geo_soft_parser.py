"""Regression tests for the GEO SOFT metadata parser."""
import gzip
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "reconstruction" / "audit_geo_metadata.py"
SPEC = importlib.util.spec_from_file_location("audit_geo_metadata", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SoftParserTests(unittest.TestCase):
    def test_parses_geo_sample_record_prefix_and_repeated_characteristics(self):
        payload = (
            "^SERIES = GSE000001\n"
            "^SAMPLE = GSM0000001\n"
            "!Sample_title = Islet_75, untreated\n"
            "!Sample_characteristics_ch1 = donor: 75\n"
            "!Sample_characteristics_ch1 = treatment: untreated\n"
            "^SAMPLE = GSM0000002\n"
            "!Sample_title = Islet_75, cytokines\n"
            "!Sample_characteristics_ch1 = donor: 75\n"
            "!Sample_characteristics_ch1 = treatment: cytokines\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.soft.gz"
            with gzip.open(path, "wt", encoding="utf-8") as stream:
                stream.write(payload)
            records = MODULE.read_soft(path)

        self.assertEqual([r["geo_accession"] for r in records],
                         ["GSM0000001", "GSM0000002"])
        self.assertEqual(records[0]["title"], "Islet_75, untreated")
        self.assertEqual(records[0]["characteristics_ch1"], "donor: 75")
        self.assertEqual(records[0]["characteristics_ch1_2"], "treatment: untreated")
        self.assertEqual(records[1]["characteristics_ch1_2"], "treatment: cytokines")


if __name__ == "__main__":
    unittest.main()
