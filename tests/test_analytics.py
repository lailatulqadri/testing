import pandas as pd
from melur.analytics import analyze


def test_counts():
    frame = pd.DataFrame({"text":["a b a b","c",""], "token_count":["a"]*3})
    original = frame.copy()
    result, stats, tables = analyze(frame, "text", {})
    pd.testing.assert_frame_equal(frame, original)
    assert result.iloc[:,-1].tolist() == [4,1,0]
    assert stats == dict(documents=3, empty=1, tokens=5, vocabulary=3, mean_tokens=2.5, lexical_diversity=.6)
    assert [dict(t.values) for t in tables] == [{"a":2,"b":2,"c":1},{"a b":2,"b a":1},{"a b a":1,"b a b":1}]


def test_empty():
    _, stats, tables = analyze(pd.DataFrame({"text":["dan","the"]}), "text", {"mode":"Both"})
    assert stats["tokens"] == 0 and all(t.empty for t in tables)
