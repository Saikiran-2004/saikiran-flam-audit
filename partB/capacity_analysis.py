import pandas as pd

# B1: decimal GB, FP16 weights and KV cache.
kv_per_token = 2 * 28 * 8 * 128 * 2
kv_memory = 24e9 * 0.92 - 4.2e9 * 2 - 1.6e9
sequence_memory = kv_per_token * 4096
print("B1: KV bytes/token:", kv_per_token)
print("Available KV memory (GB):", kv_memory / 1e9)
print("Bytes per sequence:", sequence_memory)
print("Full-length sequence capacity:", int(kv_memory // sequence_memory))

bench = pd.read_csv("starter_kit/bench/bench_log.csv")
bench["calculated_tok_s"] = bench["num_requests"] * (bench["prompt_len"] + bench["gen_len"]) / bench["wall_clock_s"]
bench["goodput"] = bench["num_requests"] * bench["gen_len"] / bench["wall_clock_s"]
long = bench[bench["prompt_len"] == 3584].set_index("batch_size").copy()
print("\nB2: long-context sweep")
print(long[["reported_tok_s", "goodput", "kv_cache_util", "preempted_seqs", "wall_clock_s"]].round(2).to_string())
peak = long.loc[24, "reported_tok_s"]
for batch in [32, 48]:
    print(f"Batch {batch}: {(1-long.loc[batch, 'reported_tok_s']/peak)*100:.2f}% throughput drop")
t24, t48 = long.loc[24, "wall_clock_s"], long.loc[48, "wall_clock_s"]
predicted = 2 * t24
print("Observed runtime:", t48, "Predicted runtime:", predicted)
print("Predicted runtime reduction (%):", (1 - predicted / t48) * 100)
print("Predicted throughput improvement (%):", (t48 / predicted - 1) * 100)

print("\nB3: harness counter reconciliation")
print(bench[["batch_size", "prompt_len", "reported_tok_s", "calculated_tok_s"]].round(2).to_string(index=False))
row = long.loc[24]
print("Method 1:", row["goodput"])
print("Method 2:", row["reported_tok_s"] * row["gen_len"] / (row["prompt_len"] + row["gen_len"]))
print(bench[bench["batch_size"] == 16][["prompt_len", "gen_len", "reported_tok_s", "goodput"]].round(2))

# B4: conditional estimate, not measured; assumes one full-prompt recomputation per preempted sequence.
long["estimated_recomputed_tokens"] = long["preempted_seqs"] * long["prompt_len"]
print("\nB4: conditional prediction")
print(long[["preempted_seqs", "estimated_recomputed_tokens"]])
bench.to_csv("partB/reproduced.csv", index=False)
