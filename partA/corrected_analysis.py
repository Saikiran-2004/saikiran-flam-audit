from pathlib import Path

import pandas as pd
from transformers import AutoTokenizer
from starter_kit.fertility import load_tokenizer

corpus = pd.read_csv("partA/data/parallel_corpus.csv", keep_default_na=False)
encode = load_tokenizer("gpt2")
xlmr = AutoTokenizer.from_pretrained("FacebookAI/xlm-roberta-base")
tokenizers = {
    "GPT-2": encode,
    "XLM-R": lambda text: xlmr.encode(text, add_special_tokens=False),
}

results = []
for name, tokenize in tokenizers.items():
    for lang in corpus.columns:
        texts = corpus[lang]
        ids = [tokenize(text) for text in texts]
        tokens = sum(len(seq) for seq in ids)
        if name == "XLM-R":
            unknown = sum(seq.count(xlmr.unk_token_id) for seq in ids)
            print(f"XLM-R {lang}: unknown tokens {unknown}/{tokens}")
        words = sum(len(text.split()) for text in texts)
        results.append({
            "Tokenizer": name,
            "Language": lang,
            "Total tokens": tokens,
            "Tokens/word": tokens / words,
            "Tokens/sentence": tokens / len(texts),
        })

comparison = pd.DataFrame(results)
print(comparison.round(4).to_string(index=False))
summary = comparison.pivot(index="Language", columns="Tokenizer", values="Total tokens")
relative = summary / summary.loc["English"]
print("\nRelative tokens per parallel sentence:")
print(relative.round(4).to_string())
print("\nGPT-2 Hindi/English fertility ratio:",
      comparison.loc[1, "Tokens/word"] / comparison.loc[0, "Tokens/word"])
print("GPT-2 Hindi/English parallel-sentence ratio:", relative.loc["Hindi", "GPT-2"])

out = Path("partA/results/reproduced")
out.mkdir(parents=True, exist_ok=True)
comparison.to_csv(out / "tokenizer_comparison.csv", index=False)
relative.to_csv(out / "relative_token_consumption.csv")
