from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/sample_reviews.csv"
STOPWORDS = {
    lang: frozenset((ROOT / f"resources/stopwords_{lang}.txt").read_text("utf8").split())
    for lang in ("ms", "en")
}
MODES = {"None": frozenset(), "Malay": STOPWORDS["ms"], "English": STOPWORDS["en"],
         "Both": STOPWORDS["ms"] | STOPWORDS["en"]}
MAX_BYTES = 10_000_000
MAX_ROWS = 50_000
MAX_TOKENS = 400_000
VERSION = "1.0.1-rc1"
