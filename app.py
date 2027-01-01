import pandas as pd
import streamlit as st

from melur.analytics import analyze
from melur.config import MODES, SAMPLE
from melur.data_loader import load_csv
from melur.export import as_csv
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
st.caption("v1.0  ·  Bahasa Melayu & English")
source = st.radio("Sumber data", ["Contoh sintetik", "Muat naik CSV"], horizontal=True)
upload = st.file_uploader("CSV UTF-8 · sehingga 10 MB", type="csv") if source == "Muat naik CSV" else None
identity = (source, upload.file_id if upload else None)
if identity != st.session_state.get("identity"):
    st.session_state.pop("analysis", None)
    st.session_state.identity = identity
if source == "Muat naik CSV" and not upload:
    st.stop()
try:
    frame = load_csv(upload.getvalue()) if upload else sample()
except ValueError as error:
    st.error(str(error))
    st.stop()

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
    st.button("Tetapkan semula", on_click=st.session_state.clear)

st.caption(f"{len(frame):,} dokumen · Kata henti: {mode} · Buka panel sisi untuk tetapan")
with st.expander("Pratonton data asal"):
    st.dataframe(frame.head(50), hide_index=True)
if st.button("Jalankan analisis", type="primary", width="stretch"):
    try:
        with st.spinner("Menganalisis teks…"):
            st.session_state.analysis = (column, options, analyze(frame, column, options))
    except ValueError as error:
        st.error(str(error))
        st.stop()
saved = st.session_state.get("analysis")
if not saved or saved[:2] != (column, options):
    st.info("Jalankan analisis untuk melihat hasil tetapan semasa.")
    st.stop()

result, stats, tables = saved[2]
for pair in [[("Dokumen","documents"), ("Token","tokens")],
             [("Kosa kata","vocabulary"), ("Purata token","mean_tokens")]]:
    for slot, (label, key) in zip(st.columns(2), pair):
        slot.metric(label, f"{stats[key]:,.2f}" if key=="mean_tokens" else f"{stats[key]:,}", border=True)

view = st.selectbox("Paparan", ["Ringkasan", "Sebelum dan selepas", "Perkataan", "N-gram", "Eksport"])
if view == "Ringkasan":
    st.write(f"Dokumen tanpa token: {stats['empty']} · Kepelbagaian leksikal: {stats['lexical_diversity']:.2%}")
    st.subheader("Panjang dokumen")
    st.plotly_chart(distribution(result.iloc[:, -1], "Token setiap dokumen"))
    if stats["tokens"]:
        st.subheader("Taburan kekerapan kosa kata")
        st.plotly_chart(distribution(tables[0].frequency, "Kekerapan perkataan"))
elif view == "Sebelum dan selepas":
    preview = result[[column, *result.columns[-2:]]]
    st.dataframe(preview.head(100), hide_index=True)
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
    st.caption("CSV UTF-8 · Fail data bersih turut mengandungi data asal.")
    for name, data in zip(["cleaned_data","summary_statistics","word_frequency","bigram_frequency","trigram_frequency"],
                          [result, pd.DataFrame([stats]), *tables]):
        st.download_button(f"Muat turun {name}.csv", as_csv(data), f"{name}.csv",
                           "text/csv", width="stretch")
