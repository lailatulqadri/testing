import csv
from io import StringIO

import pandas as pd

from .config import MAX_BYTES, MAX_ROWS


def load_csv(raw, delimiter=",", skip_blank=True):
    if delimiter not in (",", ";", "\t", "|"):
        raise ValueError("Pemisah tidak disokong.")
    if len(raw) > MAX_BYTES:
        raise ValueError("Had fail ialah 10 MB.")
    try:
        rows = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=delimiter, strict=True)
        skipped = 0
        headers = next(rows, None)
        while skip_blank and headers == []:
            skipped += 1
            headers = next(rows, None)
        if headers and any("\x00" in h for h in headers):
            raise ValueError("Aksara NUL tidak dibenarkan.")
        if not headers or not all(h.strip() for h in headers) or len(set(headers)) != len(headers):
            raise ValueError("Gunakan nama lajur unik yang tidak kosong.")
        records = []
        for row in rows:
            if skip_blank and not row:
                skipped += 1
                continue
            if any("\x00" in value for value in row):
                raise ValueError("Aksara NUL tidak dibenarkan.")
            if len(row) != len(headers):
                raise ValueError("Bilangan medan CSV tidak seragam.")
            records.append(row)
            if len(records) > MAX_ROWS or len(records) * len(headers) > 500_000:
                raise ValueError("Had 50,000 baris atau 500,000 sel.")
    except (UnicodeError, csv.Error):
        raise ValueError("Semak format CSV UTF-8 dan panjang medan.") from None
    if not records:
        raise ValueError("Tiada rekod.")
    frame = pd.DataFrame(records, columns=headers)
    frame.attrs["skipped_blank_lines"] = skipped
    return frame
