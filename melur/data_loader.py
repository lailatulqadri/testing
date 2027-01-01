import csv
from io import StringIO

import pandas as pd

from .config import MAX_BYTES, MAX_ROWS


def load_csv(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Had fail ialah 10 MB.")
    try:
        rows = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        headers = next(rows, [])
        if not headers or not all(h.strip() for h in headers) or len(set(headers)) != len(headers):
            raise ValueError("Gunakan nama lajur unik yang tidak kosong.")
        records = []
        for row in rows:
            if len(row) != len(headers):
                raise ValueError("Bilangan medan CSV tidak seragam.")
            records.append(row)
            if len(records) > MAX_ROWS or len(records) * len(headers) > 500_000:
                raise ValueError("Had 50,000 baris atau 500,000 sel.")
    except (UnicodeError, csv.Error):
        raise ValueError("Semak format CSV UTF-8 dan panjang medan.") from None
    if not records:
        raise ValueError("Tiada rekod.")
    return pd.DataFrame(records, columns=headers)
