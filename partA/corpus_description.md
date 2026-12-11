# A1 — Evaluation corpus

I used the public FLORES-200 mirror `yash9439/flores200` (devtest split), after encountering a gated access error on FLORES+. The four translation columns contain 1,012 parallel sentence groups (4,048 texts): English, Hindi, Kannada and Telugu. Kannada and Telugu are Dravidian languages. The corpus is mainly translated informational text originating from Wikipedia articles. I retained the source row alignment; 

| Language | Sentences | Whitespace words | Unicode code points | UTF-8 bytes |
|---|---:|---:|---:|---:|
| English | 1012 | 21901 | 131966 | 132096 |
| Hindi | 1012 | 25643 | 131180 | 337439 |
| Kannada | 1012 | 16100 | 138027 | 375341 |
| Telugu | 1012 | 16938 | 132465 | 353661 |

No missing values, empty sentences or duplicate rows were observed before preprocessing. I stripped surrounding whitespace and applied NFC normalization, preserving capitalization, punctuation and internal whitespace. `len(text)` counts Unicode code points, not grapheme clusters. Source: https://huggingface.co/datasets/yash9439/flores200.

**Limitations:** Although 1,012 parallel sentences per language are useful for comparison, they cannot capture every dialect or vocabulary variation. FLORES-200 mainly contains translated informational text, which differs from real chatbot conversations involving slang, code-mixing and spelling variations. Therefore, the results are specific to the selected corpus and tokenizers and cannot directly predict actual serving costs or latency.
