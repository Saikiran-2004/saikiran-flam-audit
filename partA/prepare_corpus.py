from pathlib import Path
import unicodedata

import pandas as pd
from datasets import load_dataset

languages = {
    "English": "eng_Latn",
    "Hindi": "hin_Deva",
    "Kannada": "kan_Knda",
    "Telugu": "tel_Telu",
}

df = load_dataset("yash9439/flores200", split="devtest").to_pandas()
corpus = df[list(languages.values())].copy()
corpus.columns = list(languages.keys())

print("Shape:", corpus.shape)
print("Missing values:\n", corpus.isnull().sum())
print("Duplicate rows:", corpus.duplicated().sum())
empty = corpus.apply(lambda col: col.str.strip().eq("").sum())
print("Empty sentences:\n", empty)
assert corpus.shape == (1012, 4)
assert not corpus.isnull().any().any()
assert not empty.any()

for lang in corpus.columns:
    corpus[lang] = corpus[lang].apply(
        lambda text: unicodedata.normalize("NFC", text.strip())
    )

stats = []
for lang in corpus.columns:
    stats.append({
        "Language": lang,
        "Sentences": len(corpus[lang]),
        "Words": corpus[lang].apply(lambda x: len(x.split())).sum(),
        "Characters": corpus[lang].str.len().sum(),
        "UTF8_Bytes": corpus[lang].apply(lambda x: len(x.encode("utf-8"))).sum(),
    })

stats = pd.DataFrame(stats)
print(stats.to_string(index=False))
Path("partA/data").mkdir(parents=True, exist_ok=True)
Path("partA/results/reproduced").mkdir(parents=True, exist_ok=True)
corpus.to_csv("partA/data/parallel_corpus.csv", index=False)
stats.to_csv("partA/results/reproduced/corpus_statistics.csv", index=False)
