import json
import platform
import re
from importlib.metadata import version

from .config import VERSION
from .preprocessing import WORD


def protect(value):
    if isinstance(value, str) and re.match(r"^[\s\ufeff\x00-\x1f]*[=+\-@＝＋－＠]|^[\t\r\n]", value):
        return "'" + value
    return value


def spreadsheet_frame(frame):
    safe = frame.map(protect)
    names = []
    seen = set()
    for name in frame.columns:
        label = protect(name)
        while label in seen:
            label += "_"
        seen.add(label)
        names.append(label)
    safe.columns = names
    return safe


def as_csv(frame, safe=True):
    output = spreadsheet_frame(frame) if safe else frame
    return output.to_csv(index=False, lineterminator="\r\n").encode("utf-8-sig")


def metadata(options, policy, stats, limit):
    # Explicit allowlist. Never serialize user-provided text or session state.
    settings = {key: options[key] for key in (
        "mode", "minimum", "lower", "spaces", "urls", "emails",
        "punctuation", "numbers", "emojis")}
    settings["custom_stopword_count"] = len(set(WORD.findall(options["custom"].casefold())))
    report = {
        "application": "Melur Text Analytics Lab", "version": VERSION,
        "python": platform.python_version(),
        "libraries": {name: version(name) for name in
                      ("streamlit", "pandas", "scikit-learn", "plotly", "matplotlib", "numpy")},
        "preprocessing": settings,
        "input": {"encoding": "UTF-8", "delimiter": policy["delimiter"],
                  "skip_blank": policy["skip_blank"],
                  "missing_marker_count": len(policy["markers"]),
                  "missing_match": "trim + casefold",
                  "duplicates": "keep-first-exact-text" if policy["deduplicate"] else "keep-all"},
        "records": {key: stats[key] for key in (
            "records_before", "records_after", "duplicates", "removed", "missing",
            "blank", "empty_after_cleaning", "with_tokens", "skipped_blank_lines")},
        "analysis": {"ngrams": [1, 2, 3], "boundary": "record", "overlap": True,
                     "token_pattern": WORD.pattern, "normalization": "NFC",
                     "chart_top_n": limit, "export_top_n": None,
                     "mean_denominator": "with_tokens"},
    }
    return json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8")
