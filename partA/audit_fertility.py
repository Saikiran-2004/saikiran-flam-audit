from pathlib import Path
import subprocess
import sys
import tempfile
import unicodedata

from starter_kit.fertility import read_lines, load_tokenizer, analyze

original = Path("starter_kit/fertility.py")
source = original.read_text(encoding="utf-8")
args = [
    "--corpus", "eng=starter_kit/corpus_sample/eng_sample.txt",
    "--corpus", "hin=starter_kit/corpus_sample/hin_sample.txt",
    "--tokenizer", "gpt2",
]

print("Baseline", flush=True)
subprocess.run([sys.executable, str(original), *args], check=True)

line = "Please keep the books  in the cupboard."
print("Word-count example:", len(line.split(" ")), "->", len(line.split()), flush=True)

# Each experiment starts from the original source, not the preceding variant.
changes = {
    "exp1_split": ('words = line.split(" ")', 'words = line.split()'),
    "exp2_case": ("line = line.lower()", "line = line"),
    "exp4_nfc": ('line = unicodedata.normalize("NFC", line)', 'line = line'),
}
with tempfile.TemporaryDirectory() as folder:
    for name, (old, new) in changes.items():
        if name == "exp4_nfc":
            continue
        assert source.count(old) == 1
        script = Path(folder) / (name + ".py")
        script.write_text(source.replace(old, new), encoding="utf-8")
        print("\n" + name, flush=True)
        subprocess.run([sys.executable, str(script), *args], check=True)

    print("\nexp3_aggregation", flush=True)
    encode = load_tokenizer("gpt2")
    for lang in ["eng", "hin"]:
        lines = read_lines(f"starter_kit/corpus_sample/{lang}_sample.txt")
        macro, _ = analyze(lines, encode)
        tokens = sum(len(encode(line.lower())) for line in lines)
        words = sum(len(line.lower().split(" ")) for line in lines)
        print(f"{lang}: macro={macro:.4f}, micro={tokens/words:.4f}", flush=True)

    old, new = changes["exp4_nfc"]
    assert source.count(old) == 1
    script = Path(folder) / "exp4_nfc.py"
    script.write_text(source.replace(old, new), encoding="utf-8")
    print("\nexp4_nfc", flush=True)
    subprocess.run([sys.executable, str(script), *args], check=True)

for lang in ["eng", "hin"]:
    lines = Path(f"starter_kit/corpus_sample/{lang}_sample.txt").read_text(encoding="utf-8").splitlines()
    changed = sum(unicodedata.normalize("NFC", s.strip()) != s.strip() for s in lines)
    print(f"{lang}: NFC changes {changed}/{len(lines)} lines; first line: {lines[0]}")

# Check the report's proposed root cause using the original sample text.
for lang in ["eng", "hin"]:
    lines = [line.lower() for line in read_lines(f"starter_kit/corpus_sample/{lang}_sample.txt")]
    chars = sum(len(line) for line in lines)
    words = sum(len(line.split()) for line in lines)
    print(f"{lang}: {chars} code points / {words} words = {chars/words:.4f} code points/word")
