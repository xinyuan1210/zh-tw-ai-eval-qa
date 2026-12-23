import unittest
from src.zh_tw_checker import inspect_response


class TestZhTwChecker(unittest.TestCase):
    def test_clean_traditional_chinese_passes(self):
        res = inspect_response(
            "台股公開申購處理費 20 元，中籤郵寄工本費 50 元。",
            reference_text="處理費 20 元、郵資 50 元。",
        )
        self.assertTrue(res.passed)
        self.assertEqual(res.issue_count, 0)

    def test_detects_simplified_chars(self):
        res = inspect_response("这个软件非常实用。")
        self.assertFalse(res.passed)
        self.assertTrue(len(res.simplified_chars) > 0)

    def test_detects_mainland_terms(self):
        res = inspect_response("請重新登錄並清除緩存，影片才能正常播放。")
        terms = [t for t, _ in res.mainland_terms]
        self.assertIn("登錄", terms)
        self.assertIn("緩存", terms)

    def test_detects_halfwidth_punctuation(self):
        res = inspect_response("你好,歡迎使用本平台!")
        self.assertTrue(len(res.punctuation_issues) > 0)

    def test_detects_missing_reference_numbers(self):
        res = inspect_response(
            "ETF 證交稅率為 0.1%，比一般股票低。",
            reference_text="ETF 0.1%，股票 0.3%。",
        )
        self.assertIn("0.3%", res.number_mismatches)


if __name__ == "__main__":
    unittest.main()
