# A4 — Recommendation memo

**Headline results.** On 1,012 parallel sentence groups, the corrected token counts are:

| Language | GPT-2 tokens/sentence | XLM-R tokens/sentence | GPT-2 relative to English | XLM-R relative to English |
|---|---:|---:|---:|---:|
| English | 26.72 | 30.30 | 1.00x | 1.00x |
| Hindi | 198.31 | 37.77 | 7.42x | 1.25x |
| Kannada | 363.01 | 40.97 | 13.58x | 1.35x |
| Telugu | 346.59 | 39.89 | 12.97x | 1.32x |

The original 5.89x fertility ratio is not a serving-cost estimate. On the same parallel corpus, corrected GPT-2 Hindi/English fertility is 6.34x, versus 7.42x for tokens per parallel sentence. The much smaller XLM-R ratios show the observed disparity depends on the tokenizer, not just the language.

**Recommendation.** Do not route all Indic traffic to a separate model or budget six times the cost solely from fertility. Use relative tokens per parallel sentence as an initial token-budget proxy because it approximately holds meaning constant. Benchmark a compatible multilingual generative model against the deployed model on matched requests, with quality and latency constraints, before deciding routing.

**Biggest caveat.** FLORES-200 is translated informational text, not representative chatbot traffic; XLM-R is an encoder, not a generative chatbot. Token counts alone do not measure GPU cost, quality or latency, and tokenizers are tied to their trained models.

**Production metric.** Monitor GPU-seconds per successfully completed request by language on comparable workloads (using consistent GPU-time attribution for batched requests). If observed cost ratios diverge materially from token-budget ratios, revise capacity and routing assumptions.
