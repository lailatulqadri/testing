def as_csv(frame):
    return frame.to_csv(index=False).encode("utf-8-sig")
