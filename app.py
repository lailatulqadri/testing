import pandas as pd
import streamlit as st

from melur.analytics import analyze
from melur.config import MODES, SAMPLE, VERSION
from melur.data_loader import load_csv
from melur.export import as_csv, metadata, spreadsheet_frame
from melur.visualisations import distribution, ranking

st.set_page_config(page_title="Melur · Analisis teks", layout="wide")
st.html("""<style>
.block-container {max-width:1150px;padding-top:4rem}
.stButton button,.stDownloadButton button,[role=tab] {min-height:44px}
@media(max-width:900px){.block-container {padding-inline:1rem}}
</style>""")


@st.cache_data(max_entries=1)
def sample():
    return load_csv(SAMPLE.read_bytes())


st.title("Melur Text Analytics Lab")
st.caption(f"v{VERSION}  ·  Bahasa Melayu & English")
def reset_session():
    epoch = st.session_state.get("epoch", 0) + 1
    st.session_state.clear()
    st.session_state.epoch = epoch


epoch = st.session_state.get("epoch", 0)
source = st.radio("Sumber data", ["Contoh sintetik", "Muat naik CSV"],
                  horizontal=True, key=f"source_{epoch}")
upload = None
delimiter, skip_blank = ",", True
if source == "Muat naik CSV":
    st.warning("Fail diproses dalam memori pelayan. Jangan muat naik data sulit atau "
               "pengenalan diri. Pembersihan tidak menjamin kerahsiaan.")
    st.button("Kosongkan sesi dan fail", on_click=reset_session)
    upload = st.file_uploader("CSV UTF-8 · sehingga 10 MB", type="csv", key=f"file_{epoch}")
    delimiters = {"Koma": ",", "Koma bertitik": ";", "Tab": "\t", "Paip": "|"}
    delimiter = delimiters[st.radio("Pemisah", list(delimiters), horizontal=True)]
    skip_blank = st.checkbox("Langkau baris kosong sepenuhnya", True)
identity = (source, upload.file_id if upload else None, delimiter, skip_blank)
if identity != st.session_state.get("identity"):
    st.session_state.pop("analysis", None)
    st.session_state.pop("include_original", None)
    st.session_state.pop("safe_csv", None)
    st.session_state.identity = identity
if source == "Muat naik CSV" and not upload:
    st.stop()
try:
    frame = load_csv(upload.getvalue(), delimiter, skip_blank) if upload else sample()
except ValueError as error:
    st.error(str(error))
    st.stop()
if upload and len(frame.columns) == 1:
    st.info("Hanya satu lajur ditemui. Semak pemisah jika fail mempunyai beberapa lajur.")
if frame.attrs["skipped_blank_lines"]:
    st.caption(f"Baris kosong dilangkau: {frame.attrs['skipped_blank_lines']}")

column = st.selectbox("Lajur teks", frame.columns,
                      index=list(frame).index("review_text") if "review_text" in frame else 0)
with st.sidebar:
    st.header("Prapemprosesan")
    mode = st.selectbox("Kata henti", list(MODES))
    custom = st.text_input("Kata henti tambahan", placeholder="saya, the")
    minimum = st.slider("Panjang minimum token", 1, 15)
    options = dict(mode=mode, custom=custom, minimum=minimum)
    for key, label in [("lower","Huruf kecil"), ("spaces","Seragamkan ruang"),
                       ("urls","Buang URL"), ("emails","Buang e-mel"),
                       ("punctuation","Buang tanda baca"), ("numbers","Buang angka"),
                       ("emojis","Buang emoji")]:
        options[key] = st.checkbox(label, key not in ("numbers","emojis"))
    limit = st.slider("Bilangan teratas", 5, 50, 15, 5)
    st.subheader("Kualiti data")
    raw_markers = st.text_input("Penanda nilai hilang (pilihan)", placeholder="NA, NULL")
    markers = tuple(sorted({m.strip().casefold() for m in raw_markers.split(",") if m.strip()}))
    deduplicate = st.checkbox("Buang teks berulang", help="Kekalkan baris pertama bagi teks asal yang sama tepat.")
    policy = dict(markers=markers, deduplicate=deduplicate, delimiter=delimiter, skip_blank=skip_blank)
    st.button("Tetapkan semula", on_click=reset_session)

st.caption(f"{len(frame):,} dokumen · Kata henti: {mode} · Buka panel sisi untuk tetapan")
with st.expander("Pratonton data asal"):
    st.dataframe(spreadsheet_frame(frame.head(50)), hide_index=True)
if st.button("Jalankan analisis", type="primary", width="stretch"):
    try:
        with st.spinner("Menganalisis teks…"):
            output = analyze(frame, column, options, markers=markers,
                             deduplicate=deduplicate, audit=True)
            st.session_state.analysis = (column, options, policy, output)
    except ValueError as error:
        st.error(str(error))
        st.stop()
saved = st.session_state.get("analysis")
if not saved or saved[:3] != (column, options, policy):
    st.info("Jalankan analisis untuk melihat hasil tetapan semasa.")
    st.stop()

result, stats, tables = saved[3]
for pair in [[("Dokumen","documents"), ("Token","tokens")],
             [("Kosa kata","vocabulary"), ("Purata token","mean_tokens")]]:
    for slot, (label, key) in zip(st.columns(2), pair):
        slot.metric(label, f"{stats[key]:,.2f}" if key=="mean_tokens" else f"{stats[key]:,}", border=True)

view = st.selectbox("Paparan", ["Ringkasan", "Sebelum dan selepas", "Perkataan", "N-gram", "Eksport"])
if view == "Ringkasan":
    st.write(f"Rekod: {stats['records_before']} → {stats['records_after']} · "
             f"Teks berulang: {stats['duplicates']} · Dibuang: {stats['removed']}")
    st.caption(f"Nilai hilang: {stats['missing']} · Teks kosong: {stats['blank']} · "
               f"Tanpa token selepas pembersihan: {stats['empty_after_cleaning']}")
    st.write(f"Dokumen tanpa token: {stats['empty']} · Kepelbagaian leksikal: {stats['lexical_diversity']:.2%}")
    st.subheader("Panjang dokumen")
    st.plotly_chart(distribution(result.iloc[:, -1], "Token setiap dokumen"))
    if stats["tokens"]:
        st.subheader("Taburan kekerapan kosa kata")
        st.plotly_chart(distribution(tables[0].frequency, "Kekerapan perkataan"))
elif view == "Sebelum dan selepas":
    preview = result[[column, *result.columns[-2:]]]
    st.dataframe(spreadsheet_frame(preview.head(100)), hide_index=True)
    row = st.number_input("Nombor baris", 1, len(result))
    for label, value in zip(["Sebelum", "Selepas"], preview.iloc[row-1]):
        st.caption(label)
        st.text(value)
elif view in ("Perkataan", "N-gram"):
    index = 0 if view == "Perkataan" else st.radio("Jenis frasa", [1, 2],
            format_func=lambda i: ["Bigram", "Trigram"][i-1], horizontal=True)
    table = tables[index]
    if table.empty:
        st.info("Tiada padanan untuk tetapan ini.")
    else:
        st.plotly_chart(ranking(table, limit))
        st.dataframe(table.head(1000), hide_index=True)
        st.caption("Sehingga 1,000 entri dipaparkan. Eksport merangkumi semua entri.")
else:
    st.caption("CSV UTF-8 · Semak kandungan sebelum berkongsi. Teks bersih boleh mengandungi data peribadi.")
    original = st.checkbox("Sertakan semua lajur asal bagi rekod yang dikekalkan", key="include_original")
    if original:
        st.warning("Eksport ini turut mengandungi data asal yang belum dibersihkan.")
    safe = st.checkbox("Lindungi CSV untuk Excel", True, key="safe_csv")
    if not safe:
        st.warning("CSV mentah mungkin mengandungi formula. Import sebagai teks sahaja.")
    else:
        st.caption("Apostrof ditambah pada sel dan tajuk berisiko. Nilai asal dalam aplikasi kekal.")
    data_out = result if original else result.iloc[:, -2:].set_axis(["cleaned_text", "token_count"], axis=1)
    for name, data in zip(["cleaned_data", "summary_statistics", "word_frequency",
                           "bigram_frequency", "trigram_frequency"],
                          [data_out, pd.DataFrame([stats]), *tables]):
        st.download_button(f"Muat turun {name}.csv", as_csv(data, safe), f"{name}.csv",
                           "text/csv", on_click="ignore", width="stretch")
    if st.checkbox("Sediakan metadata analisis (JSON)"):
        st.caption("Nama fail, lajur dan nilai tersuai dikecualikan. Simpan tetapan tersuai secara berasingan.")
        st.download_button("Muat turun metadata", metadata(options, policy, stats, limit),
                           "metadata.json", "application/json", on_click="ignore", width="stretch")
