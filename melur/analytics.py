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


def analyze(frame, column, options):
    result = frame.copy()
    documents, lengths = [], []
    total = 0
    for text in frame[column]:
        doc = clean(text, **options)
        size = len(WORD.findall(doc))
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
    stats = dict(documents=len(frame), empty=len(frame)-used, tokens=total,
                 vocabulary=vocab, mean_tokens=total / max(used, 1),
                 lexical_diversity=vocab / max(total, 1))
    return result, stats, tables
