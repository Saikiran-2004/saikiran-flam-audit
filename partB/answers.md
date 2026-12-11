# Part B — Capacity reconciliation

Reproduce all calculations: `python -m partB.capacity_analysis`.

## B1 — KV cache and capacity

From `model_spec.md`, FP16 uses 2 bytes/value. GQA stores 8 KV heads, not 24 query heads.

- KV bytes/token = 2 (K and V) × 28 layers × 8 KV heads × 128 head dimension × 2 bytes = **114,688 bytes (112 KiB)**.
- KV budget = 24 GB × 0.92 − (4.2 billion × 2 bytes) − 1.6 GB = **12.08 GB** (decimal GB throughout).
- Full-length sequence = 4096 × 114,688 = 469,762,048 bytes.
- Floor(12.08e9 / 469,762,048) = **25 sequences** (approximate; overhead and cache block allocation may differ).

The long sweep reaches 4096 tokens/request. At batch 24, peak KV utilization is 93% with no preempted sequences. At batches 32 and 48 it is 97%, with 7 and 23 distinct sequences preempted, consistent with pressure near the predicted limit. The low-batch utilization also matches the estimate: 24 × 469,762,048 / 12.08e9 ≈ 93.3%. The log does not directly test batches 25 or 26.

## B2 — Throughput anomaly

| Batch | Reported tok/s | Output tok/s | Peak KV utilization | Preempted sequences | Runtime (s) |
|---:|---:|---:|---:|---:|---:|
| 24 | 1607.4 | 200.92 | 93% | 0 | 61.16 |
| 32 | 1384.0 | 172.99 | 97% | 7 | 94.71 |
| 48 | 1298.5 | 162.31 | 97% | 23 | 151.41 |

Throughput drops 13.90% and 19.22% relative to batch 24. TTFT also increases from 500.5 to 955.4 ms between batches 24 and 48. The theoretical capacity and these observations support KV-cache pressure and scheduler preemption as the likely mechanism; recomputation or swapping may add work. The log alone cannot identify the recovery mode or prove causality.

**Proposed deployment change:** admit at most 24 active long-context requests; for 48 simultaneous arrivals, serve two groups of 24. Predicted runtime = 2 × 61.16 = 122.32 s instead of 151.41 s (19.21% reduction). Predicted output goodput = 48 × 512 / 122.32 = 200.92 tok/s instead of 162.31 tok/s (23.78% increase). This assumes each group behaves like the observed batch-24 run and no meaningful extra overhead. It is not a measured deployment gain. Rerun identical 48-request traffic with the admission limit and compare goodput and preemptions; the second group may wait longer.

## B3 — Reconcile the harness metric

Across all 13 rows, `reported_tok_s` matches `num_requests × (prompt_len + gen_len) / wall_clock_s` within rounding. It counts prompt tokens as well as generated output, not output alone.

Batch 24, prompt 3584, generation 512:

1. From elapsed time: 24 × 512 / 61.16 = **200.9156 generated tok/s**.
2. From the reported counter: 1607.4 × 512 / (3584 + 512) = **200.925 generated tok/s**.

At batch 16, reported throughput increases from 883.2 to 1311.4 tok/s (+48.48%), but output goodput decreases from 294.46 to 163.94 tok/s (−44.32%). The workloads have different output lengths too (256 vs 512), so this is not proof of a causal prompt-length effect. The report should distinguish total-token throughput from generated-token goodput, avoid recommending longer prompts on this evidence, and reject linear batch scaling: measured batch-48 output goodput is 162.31 tok/s, not 3200 tok/s.

## B4 — Single metric to confirm mechanism

I would instrument the total number of tokens recomputed because of scheduler preemption (the engine/counter name is unspecified). If each preempted sequence discards and recomputes its full prompt exactly once, I expect 0 at batch 24, 7 × 3584 = 25,088 at batch 32 and 23 × 3584 = 82,432 at batch 48. These are conditional predictions, not observed counts: `preempted_seqs` counts distinct sequences rather than events, and actual recomputation may include decoded tokens, be partial, repeat, or be replaced by cache swapping. A near-zero count at batch 48 would challenge the recomputation explanation, though not necessarily the KV-pressure explanation itself.
