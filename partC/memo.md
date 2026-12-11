# Part C — Conversational style improvement

**Recommendation:** Start with prompt engineering. It is cheap, reversible and tests whether the existing model already has the capability. Synthetic SFT needs reliable style labels; an inference-time rewriter adds latency and can alter meaning. Neither solves the limited language-review coverage.

**Assumptions:** The existing model understands all six languages but needs style guidance; local model access is available. Human evaluation is reliable only for Hindi and Kannada. These are assumptions to test, not established results.

**Back-of-envelope arithmetic:** One A100 for 14 days = 336 GPU-hours maximum. At 3 minutes per response pair, 10 reviewer hours/week cover 200 pairs. Allocate up to 200 development pairs in week 1 (including the 60 day-1 pairs), then 200 fresh validation pairs in week 2 (100 per reviewed language). Add 100 automated-only pairs per unreviewed language: 800 pairs total, or 1,600 responses. At an assumed 200 generated tokens/response and 100 output tok/s, generation takes 320,000 / 100 = 3,200 s (0.89 GPU-hours, excluding overhead). Allow extra inference for revisions and measure actual throughput on day 1. An assumed 50-token style instruction adds 50 input tokens/request; measure the latency impact.

**Success metric:** On held-out prompts, at least 70% blinded preference for conversational naturalness and at least 95% acceptable meaning/factual correctness in each reviewed language; end-to-end p95 latency increase no more than 10% at matched load. Count ties as non-wins. Do not claim success for unreviewed languages.

**Kill criterion:** By day 7, abandon prompt-only work if either reviewed language misses the quality thresholds on a development evaluation after two prompt revisions; investigate targeted SFT with reviewer-approved examples. Recheck the final thresholds on the independent week-2 set before any launch recommendation.

**Day 1 experiment:** Generate baseline and style-guided replies to 30 Hindi and 30 Kannada prompts with the same model and decoding settings. Randomize response order, blind the reviewer, score naturalness and correctness, and record latency. Review 60 pairs × 3 minutes = 3 hours. The style instruction should preserve meaning, language, and factual content.

**Launch limitation:** Approve only languages that pass qualified evaluation; defer Tamil, Telugu, Bengali and Marathi unless qualified reviewers become available. Automated checks can catch some regressions but cannot establish conversational naturalness.
