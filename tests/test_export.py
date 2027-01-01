from melur.data_loader import load_csv
from melur.export import as_csv


def test_roundtrip():
    frame = load_csv('text\n"hai, dunia 😊"'.encode())
    raw = as_csv(frame)
    assert raw.startswith(b"\xef\xbb\xbf")
    assert frame.equals(load_csv(raw))
