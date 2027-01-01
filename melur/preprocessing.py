import re
import unicodedata

from .config import MODES

WORD = re.compile(r"[^\W_]+(?:[-’'][^\W_]+)*")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")


def clean(text, *, mode="None", custom="", minimum=1, lower=True, spaces=True,
          urls=True, emails=True, punctuation=True, numbers=False, emojis=False):
    text = unicodedata.normalize("NFC", text)
    if lower:
        text = text.lower()
    if urls:
        text = re.sub(r"(?i)\b(?:https?://|www\.)[^\s,;<>\"()\[\]，；]+", " ", text)
    if emails:
        text = re.sub(r"(?<![\w.%+-])[\w.%+-]+@[\w-]+(?:\.[\w-]+)+", " ", text)
    if numbers:
        text = re.sub(r"\d+", " ", text)
    if emojis:
        text = EMOJI.sub(" ", text)
    if punctuation:
        text = re.sub(r"(?<!\w)[’'-]|[’'-](?!\w)|[^\w\s’'\-\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]|_", " ", text)
    blocked = MODES[mode].union(WORD.findall(custom.casefold()))

    def retain(match):
        word = match.group()
        return word if len(word) >= minimum and word.casefold() not in blocked else ""

    text = WORD.sub(retain, text)
    return " ".join(text.split()) if spaces else text
