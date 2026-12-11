# Lab notebook

Reconstructed in experiment order from the executed Colab cells and shared outputs; not a contemporaneous log. The commands below are consolidated equivalents for reproducing the work from the repository root.

| Step / hypothesis | Experiment and result | Revision |
|---|---|---|
| A1: parallel data holds meaning approximately constant | FLORES+ loading failed with `DatasetNotFoundError` (gated). Public FLORES-200 mirror: 1,012 rows × 4 languages; zero missing/empty entries or duplicate rows. | Retain aligned rows; strip outer whitespace and normalize NFC, preserve case/punctuation. |
| A2 baseline | Original GPT-2 script: English/Hindi fertility 1.27/7.45, tok/char 0.226/1.579, ratio 5.89x. First English and Hindi sample lines are not translations. | Reproduce before changing code; use parallel corpus for cost proxy. |
| A2.1: spaces overcount words | `split(" ")` → `split()` only. Example: 8 → 7 words. Fertility 1.27/7.45 → 1.28/7.60; tok/char unchanged. | Fix word counting; small downward bias (about 0.79%/2.01% increase after correction). |
| A2.2: case changes counts | Remove lowercasing only. Fertility 1.27/7.45 → 1.23/7.45; ratio 5.89x → 6.06x. | Preserve natural case; English fertility falls about 3.15%, Hindi unchanged. |
| A2.3: aggregation matters | Same preprocessing: macro vs micro English 1.2652 → 1.2532, Hindi 7.4485 → 7.4032. | Small differences; macro is valid for average sentence fertility, micro for corpus tokens/word. |
| A2.4: NFC may distort counts | Disable NFC only; all displayed results unchanged. Direct text check confirms 0/10 changed lines per sample language. | Harmless here; do not call it a bug. |
| A2.5: word denominator may mislead | Corrected GPT-2 on parallel English/Hindi: 27,044/200,688 tokens; fertility ratio 6.34x vs sentence ratio 7.42x. | Relative token budget differs by 17.1%; use parallel sentences for equivalent-information comparison. |
| A3: multilingual tokenizer reduces disparity | GPT-2 relative Hindi/Kannada/Telugu: 7.42/13.58/12.97x; XLM-R: 1.25/1.35/1.32x. English token count increases from 27,044 to 30,661. | Tokenizer matters; do not equate fewer tokens with proven serving cost or model quality. |
| A3 exploratory | Qwen3 also tested: Hindi/Kannada/Telugu relative 4.42/6.92/6.99x. | Excluded from main comparison at my preference to keep scope focused. |
| B1–B2: KV capacity limits throughput | 114,688 B/token; ~25 full sequences. Batch 24/32/48: preemptions 0/7/23, throughput 1607.4/1384.0/1298.5. | Predict two waves of 24 cut runtime 151.41 → 122.32 s (not measured). |
| B3: counter includes input | Reconciled all 13 rows. Batch-24 goodput 200.9156 vs 200.925 by two methods. Batch-16 short/long output goodput 294.46/163.94. | Distinguish combined throughput from output goodput. |
| B4: preemption may add recomputation | Conditional estimate 0/25,088/82,432 recomputed prompt tokens at batches 24/32/48. | Request engine metric; not an observed counter. |
| C: prompt-first under reviewer constraints | Proposed plan, not executed. 200 review pairs/week assuming 3 min/pair; initial six-language sweep estimate 0.67 GPU-hours, revised full plan 0.89. | Budget separate development and validation sets; day-7 kill criterion. |

## Consolidation check (after Part C)

AI checked the original sample text: 448 code points / 78 words (English, 5.74) versus 290 / 61 (Hindi, 4.75), using original case/NFC preprocessing but corrected whitespace counting. This contradicts the report’s proposed root cause on its own sample. The audit script includes this check. It was run during consolidation, not during the 
original Colab session.

## Final verification

Reran all analysis scripts in VS Code. The tokenizer counts, fertility ratios and audit results matched the original Colab experiments. XLM-R produced zero unknown tokens across all four languages. The additional sample-text checks also reproduced successfully.

## Reproduction commands

```bash
python -m partA.prepare_corpus
python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
python -m partA.audit_fertility
python -m partA.corrected_analysis
python -m partB.capacity_analysis
```

The audit script runs each isolated source edit with the same original arguments, and the corrected analysis reproduces the denominator comparison. See `partA/results/` for transcribed observed values, `partA/recommendation.md`, `partB/answers.md` and `partC/memo.md` for decisions. 
