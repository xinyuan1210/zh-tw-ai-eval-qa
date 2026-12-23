# Traditional Chinese (zh-TW) AI Response Evaluation Rubric

Each response is scored on a **1–5 scale** across four core dimensions, plus automated rule checks run via `src/zh_tw_checker.py`.

## Scoring Dimensions

| Dimension | Weight | 5 (Excellent) | 3 (Acceptable) | 1 (Poor) |
| --- | --- | --- | --- | --- |
| **正確性 (Accuracy)** | 35% | All facts, numbers, formulas, and logic match the reference accurately. | Mostly right; minor omission or slight imprecision that doesn't change the conclusion. | Major factual error, wrong math, or hallucinated number/policy. |
| **流暢度 (Fluency)** | 20% | Natural, concise Traditional Chinese reading like a native speaker. | Understandable but stiff, overly literal, or wordy. | Broken grammar, awkward machine-translation phrasing. |
| **在地用語 (Taiwan Localization)** | 25% | 100% Traditional Chinese characters; natural Taiwan vocabulary (e.g., 軟體、影片、資料夾、預設). | Minor Mainland phrase slip or inconsistent term choice. | Contains Simplified Chinese characters or heavy Mainland slang/jargon. |
| **格式與一致性 (Formatting & Consistency)** | 20% | Clean structure, full-width Chinese punctuation, consistent units/currency/numbers. | Minor punctuation mix (half-width comma/period) or slight spacing noise. | Unstructured wall of text, broken Markdown, or inconsistent numbers. |

## Error Taxonomy Tags

- `accuracy_error` — factual or numeric mistake
- `simplified_char` — Simplified Chinese character detected
- `mainland_term` — Mainland China vocabulary where Taiwan prefers another term
- `punctuation` — half-width punctuation mixed into Chinese prose or duplicate marks
- `number_consistency` — key reference number dropped or altered
- `formatting` — violated length, bullet, or output format instruction
- `pass` — meets quality bar across all dimensions

## Pass Threshold

A response **passes** human QA if:
- Overall weighted score **≥ 4.0 / 5.0**
- No dimension below **3**
- Zero `high`-severity automated flags (`simplified_char` or `number_consistency`)
