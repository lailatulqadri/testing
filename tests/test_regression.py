import json

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from melur.analytics import analyze
from melur.config import VERSION
from melur.data_loader import load_csv
from melur.export import as_csv, metadata
from melur.preprocessing import clean


@pytest.mark.parametrize("source, expected", [
    ("Hubungi:demo@example.org,terima kasih", "hubungi terima kasih"),
    ("baik,https://example.org,bagus", "baik bagus"),
    ("Email(user+tag@example.org);don't wait", "email don't wait"),
    ("See www.example.org/page?q=2;anak-anak", "see anak-anak"),
])
def test_boundaries(source, expected):
    assert clean(source) == expected


@pytest.mark.parametrize("delimiter", [",", ";", "|", "\t"])
def test_csv_options(delimiter):
    raw = f'\nid{delimiter}t\n\n1{delimiter}"a\n\nb"\n'.encode()
    frame = load_csv(raw, delimiter)
    assert frame.attrs["skipped_blank_lines"] == 2
    assert frame.iloc[0].tolist() == ["1", "a\n\nb"]
    with pytest.raises(ValueError):
        load_csv(raw, delimiter, False)


@pytest.mark.parametrize("raw", [b"t\nx\x00", b"a\x00\nx", b"a,b\n1,2,3"])
def test_reject_malformed(raw):
    with pytest.raises(ValueError):
        load_csv(raw)


def test_audit_and_duplicates():
    frame = pd.DataFrame({"id": list(range(8)),
                          "t": [" NA ", None, "", " ", "and", "baik", "baik", "Baik"]})
    original = frame.copy()
    result, stats, tables = analyze(frame, "t", {"mode": "English"},
                                    markers=["na"], deduplicate=True, audit=True)
    assert result.id.tolist() == [0, 1, 2, 3, 4, 5, 7]
    assert (stats["missing"], stats["blank"], stats["empty_after_cleaning"]) == (2, 2, 1)
    assert stats["records_before"] == 8 and stats["records_after"] == 7
    assert stats["duplicates"] == stats["removed"] == 1
    assert dict(tables[0].values) == {"baik": 2}
    assert tables[1].empty
    assert analyze(frame, "t", {})[1]["tokens"] == 5
    pd.testing.assert_frame_equal(frame, original)


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "\t", "\r", "\n", "  =", "\ufeff+", "＝"])
def test_spreadsheet_protection(prefix):
    frame = pd.DataFrame({"=name": [prefix+"1"], "'=name": ["ok"]})
    safe = load_csv(as_csv(frame))
    assert safe.columns.is_unique and safe.columns[0] == "'=name"
    assert safe.iloc[0, 0] == "'" + prefix+"1"
    assert load_csv(as_csv(frame, safe=False)).equals(frame)


def test_private_metadata():
    frame = pd.DataFrame({"private_label": ["private_body", "private_body"]})
    opts = dict(lower=True, spaces=True, urls=True, emails=True, punctuation=True,
                numbers=False, emojis=False, minimum=2, mode="Both", custom="privatewords")
    policy = dict(markers=("private_marker",), deduplicate=True, delimiter=",", skip_blank=True)
    _, stats, _ = analyze(frame, "private_label", opts, deduplicate=True, audit=True)
    data = metadata(opts, policy, stats, 15)
    assert b"private" not in data
    report = json.loads(data)
    assert report["records"]["records_before"] == 2
    assert report["records"]["records_after"] == 1
    assert report["preprocessing"]["custom_stopword_count"] == 1
    assert report["input"]["missing_marker_count"] == 1
    assert report["version"] == VERSION and report["libraries"]["streamlit"]
    assert report["analysis"]["ngrams"] == [1, 2, 3]


def test_session_and_export():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.button[0].click().run()
    app.selectbox[1].select("Eksport").run()
    assert app.checkbox[1].value and not app.checkbox[0].value
    app.checkbox[2].check().run()
    assert len(app.get("download_button")) == 6
    app.sidebar.checkbox[-1].check().run()
    assert not app.metric and not app.get("download_button")
    app.button[0].click().run()
    assert int(app.metric[0].value) < 500
    app.sidebar.button[0].click().run()
    assert "analysis" not in app.session_state and not app.exception


def test_embedded_carriage_return():
    frame = pd.DataFrame({"text": ["hai\r=2"]})
    assert load_csv(as_csv(frame)).equals(frame)
