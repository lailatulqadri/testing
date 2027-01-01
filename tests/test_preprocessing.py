import pytest
from melur.preprocessing import clean


@pytest.mark.parametrize("mode,expected", [("Malay","the bagus"),("English","dan bagus"),
                                           ("Both","bagus"),("None","dan the bagus")])
def test_modes(mode, expected):
    assert clean("Dan THE bagus", mode=mode) == expected


def test_clean():
    assert clean(" Anak-anak!  DON'T 12 😊 demo@example.org https://example.org") == "anak-anak don't 12 😊"
    assert clean("A dan 42 😊 Wow!", lower=False, custom="dan", minimum=2,
                 numbers=True, emojis=True) == "Wow"
    assert clean("A  B!", lower=False, punctuation=False, spaces=False) == "A  B!"
