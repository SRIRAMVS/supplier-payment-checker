import json
import unittest
from pathlib import Path
from unittest.mock import patch
from checker import Review, model_check, parse, read_page, page_count

SAMPLES = Path(__file__).resolve().parents[1] / "samples"
TEXT = """Trade payables ageing
Amounts in lakhs
Outstanding for 31 Mar 2024 31 Mar 2025
Less than 1 year 10.00 20.00
1 to 2 years 0.94 15.05
2 to 3 years 0.30 1.20
More than 3 years 0.10 0.25
Total 11.34 36.50"""


class TestScans(unittest.TestCase):
    def scan(self, name):
        data = (SAMPLES/(name+".pdf")).read_bytes()
        self.assertEqual(page_count(data), 1)
        return parse(read_page(data, 1)[1])

    def test_real_ocr(self):
        a,b = self.scan("supplier-dues")
        self.assertEqual((a.older,b.older), (134000,1650000))

    def test_swapped_columns(self):
        a,b = self.scan("reversed-crores")
        self.assertEqual((a.date,a.older), ("2024-03-31",13400000))
        self.assertEqual((b.date,b.older), ("2025-03-31",165000000))

    def test_missing_unit(self):
        with self.assertRaisesRegex(Review,"units"):
            self.scan("missing-unit")

    def test_missing_dates(self):
        with self.assertRaisesRegex(Review,"dates"):
            self.scan("missing-heading")

    def test_wrong_total(self):
        with self.assertRaisesRegex(Review,"printed total"):
            self.scan("incorrect-total")


class TestRules(unittest.TestCase):
    def test_more_units(self):
        for unit, expected in [("thousands",16500), ("rupees",16.5)]:
            self.assertEqual(parse(TEXT.replace("lakhs",unit))[1].older,expected)

    def test_ambiguous_inputs(self):
        for bad in [TEXT+"\nTotal 11.34 36.50", TEXT+"\nAmounts in crores",
                    TEXT.replace("0.94","?"), TEXT.replace("2025","2024"),
                    TEXT.replace("Trade payables","Receivables")]:
            with self.assertRaises(Review):
                parse(bad)

    def test_bad_file(self):
        with self.assertRaises(Review):
            page_count(b"hello")

    @patch.dict("os.environ",LLM_API_KEY="dummy")
    @patch("checker.requests.post")
    def test_model_agreement_and_disagreement(self, post):
        answer = {"unit":"lakhs","periods":{
            "2024-03-31":["10","0.94","0.30","0.10","11.34"],
            "2025-03-31":["20","15.05","1.2","0.25","36.50"]}}
        def reply():
            return {"choices":[{"message":{"content":json.dumps(answer)}}]}
        post.return_value.json.side_effect = reply
        model_check(TEXT,parse(TEXT))
        self.assertEqual(post.call_args.kwargs["json"]["messages"][1]["content"],TEXT)
        answer["periods"]["2025-03-31"][1]="1505"
        with self.assertRaisesRegex(Review,"differs"):
            model_check(TEXT,parse(TEXT))
        answer.clear()
        with self.assertRaises(Review):
            model_check(TEXT,parse(TEXT))


if __name__ == "__main__":
    unittest.main()
