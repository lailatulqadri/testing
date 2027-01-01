from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

from .config import MAX_TOKENS
from .preprocessing import WORD, clean


def frequencies(documents, n):
    analyzer = CountVectorizer(tokenizer=WORD.findall, token_pattern=None,
                               lowercase=False, ngram_range=(n, n)).build_analyzer()
    counts = Counter()
    for doc in documents:
        counts.update(analyzer(doc))
    return pd.DataFrame(counts.most_common(), columns=["term", "frequency"])


def analyze(frame, column, options, *, markers=(), deduplicate=False, audit=False):
    # Compare exact source text before normalization. Keep the first occurrence.
    repeated = frame[column].duplicated()
    result = frame.loc[~repeated].copy() if deduplicate else frame.copy()
    missing = {value.strip().casefold() for value in markers if value.strip()}
    marked = blank = filtered = 0
    documents, lengths = [], []
    total = 0
    for text in result[column]:
        value = "" if pd.isna(text) else str(text).strip()
        is_missing = pd.isna(text) or value.casefold() in missing
        is_blank = not value and not is_missing
        marked += int(is_missing)
        blank += int(is_blank)
        doc = "" if is_missing or is_blank else clean(str(text), **options)
        size = len(WORD.findall(doc))
        filtered += int(not size and not is_missing and not is_blank)
        total += size
        if total > MAX_TOKENS:
            raise ValueError("Had 400,000 token. Kecilkan dataset.")
        lengths.append(size)
        documents.append(doc)
    for name, values in [("cleaned_text", documents), ("token_count", lengths)]:
        while name in result:
            name += "_"
        result[name] = values
    tables = [frequencies(documents, n) for n in (1, 2, 3)]
    used = sum(x > 0 for x in lengths)
    vocab = len(tables[0])
    stats = dict(documents=len(result), empty=len(result)-used, tokens=total,
                 vocabulary=vocab, mean_tokens=total / max(used, 1),
                 lexical_diversity=vocab / max(total, 1))
    if audit:
        stats.update(records_before=len(frame), records_after=len(result),
                     duplicates=int(repeated.sum()), removed=len(frame)-len(result),
                     missing=marked, blank=blank, empty_after_cleaning=filtered,
                     with_tokens=used,
                     skipped_blank_lines=frame.attrs.get("skipped_blank_lines", 0))
    return result, stats, tables
