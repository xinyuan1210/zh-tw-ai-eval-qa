# zh-tw-ai-eval-qa

A practical **Traditional Chinese (zh-TW) AI response evaluation & QA toolkit** — combining a 50-item annotated evaluation dataset, a 4-dimension scoring rubric, and a zero-dependency Python automated checker.

Built to demonstrate real **Language QA / AI Evaluation / Prompt QA** workflows for Traditional Chinese products.

---

## 1. What It Is

Evaluating Traditional Chinese LLM outputs requires more than grammar checks: subtle Mainland Chinese phrasing, stray Simplified Chinese characters, half-width punctuation, and dropped numbers break product quality and trust. This repo packages:

- **`data/eval_dataset_50.jsonl` & `.csv`:** 50 curated zh-TW evaluation items across FinTech, tech support, product copy, data analysis, Excel, and localization
- **`docs/rubric.md`:** 4-dimension rubric (`Accuracy`, `Fluency`, `Taiwan Localization`, `Formatting & Consistency`) on a 1–5 scale with pass thresholds and error taxonomy
- **`src/zh_tw_checker.py`:** Automated checker for Simplified Chinese characters, Mainland→Taiwan vocabulary, punctuation consistency, and reference-number consistency
- **`scripts/run_eval.py`:** Batch runner that generates a Markdown QA summary report (`reports/sample_qa_report.md`)

## 2. What I Built

- Designed the 4-dimension Traditional Chinese evaluation rubric and error taxonomy.
- Authored all 50 evaluation examples (clean passes, localization slips, Simplified Chinese leaks, punctuation mixes, and numeric accuracy errors).
- Built the pure-Python automated QA checker and unit test suite.
- Generated the sample QA summary report comparing rule-based flags against human scores.

## 3. Tech Stack

- **Python 3.10+** (standard library only — zero external dependencies)
- **JSONL / CSV** (dataset formats)
- **unittest** (automated verification)

## 4. How to Run

### Run the automated QA batch report

```bash
python scripts/run_eval.py
```

### Run unit tests

```bash
python -m unittest discover -s tests -v
```

### Use in Python

```python
from src.zh_tw_checker import inspect_response

result = inspect_response(
    response_text="請重新登錄您的帳號,檢查網絡。",
    reference_text="請重新登入並確認網路連線。",
)
print(result.to_dict())
```

### Limitations

This checker uses curated rule dictionaries and regex checks for fast, deterministic first-pass QA. It complements — rather than replaces — human judgment for nuanced factual verification, tone, and context-dependent wording.
