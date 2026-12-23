import unittest
from bibtex_dedupe import parse_entries, dedupe

BIB = """
@article{smith2020, title={Deep Nets}, doi={10.1000/xyz}, year={2020}}
@article{smith2020copy, title={Deep nets}, year={2020}}
@inproceedings{doe2021, title={Other Work}, doi={https://doi.org/10.1000/XYZ}}
@book{lee2019, title={A Book}, year={2019}}
@article{lee2019, title={Different}, year={2019}}
"""
class TestDedupe(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(len(parse_entries(BIB)), 5)
    def test_dedupe_by_title_doi_key(self):
        kept, removed = dedupe(parse_entries(BIB))
        self.assertEqual([k for _, k, _, _ in kept], ["smith2020", "lee2019"])
        self.assertEqual(len(removed), 3)
    def test_clean_file_keeps_all(self):
        kept, removed = dedupe(parse_entries("@misc{a, title={X}}\n@misc{b, title={Y}}"))
        self.assertEqual((len(kept), len(removed)), (2, 0))

if __name__ == "__main__":
    unittest.main()
