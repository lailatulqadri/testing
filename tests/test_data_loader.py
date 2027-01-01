import pytest
from melur.data_loader import load_csv


@pytest.mark.parametrize("raw", [b"", b"a\n", b"a,a\nx,y", b"a,b\nx", b"a\n\xff", b'a\n"x'])
def test_invalid(raw):
    with pytest.raises(ValueError):
        load_csv(raw)


def test_utf8():
    assert load_csv('id,text\n001,"café, baik 😊"'.encode("utf-8-sig")).iloc[0].tolist() == ["001", "café, baik 😊"]
