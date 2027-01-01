# Melur Text Analytics Lab v1.0

Aplikasi Streamlit untuk menganalisis teks Bahasa Melayu dan Inggeris pada CPU.
Repositori asal `testing` masih menyokong demo Matplotlib melalui `python -m streamlit run main.py`.

## Pemasangan

Gunakan Python 3.11 atau 3.12 (diuji dengan 3.12.14). Dari direktori projek, jalankan:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Pada Windows PowerShell, aktifkan persekitaran dengan `.venv\Scripts\Activate.ps1`.
Buka http://localhost:8501 pada komputer pelayan. Untuk iPad, gunakan alamat pelayan
Streamlit yang dipercayai dan boleh dicapai oleh iPad. Gunakan HTTPS dan kawalan
akses bagi data sulit. Aplikasi tidak menyediakan pengesahan pengguna.

## Penggunaan

1. Pilih contoh sintetik atau muat naik CSV UTF-8 (BOM diterima) dengan pemisah koma,
   nama lajur unik dan bilangan medan seragam. Gunakan tanda petik untuk teks yang mengandungi koma.
2. Pilih lajur teks, contohnya `review_text`. Buka panel sisi untuk memilih kata henti
   Malay, English, Both atau None (lalai). Tambah perkataan tersuai dengan koma atau ruang.
3. Secara lalai, aplikasi menukar huruf kepada huruf kecil, menyeragamkan ruang,
   membuang URL, e-mel dan tanda baca serta mengekalkan angka dan emoji.
   Panjang minimum ialah satu aksara. Simpan catatan tetapan untuk mengulang analisis.
4. Tekan **Jalankan analisis**. Pilih Ringkasan, Sebelum dan selepas, Perkataan,
   N-gram atau Eksport. Jalankan semula selepas mengubah tetapan pembersihan.
   Carta menunjukkan 5–50 entri teratas dan jadual kekerapan sehingga 1,000 entri.
5. Eksport CSV UTF-8 dengan BOM untuk data bersih, ringkasan, perkataan, bigram
   dan trigram. Eksport merangkumi semua entri. Data bersih mengekalkan nilai asal
   sebagai teks dan menambah cleaned_text serta token_count (akhiran _ jika nama bertindih).
   Import sebagai teks dalam aplikasi hamparan untuk mengelakkan tafsiran formula
   atau kehilangan sifar awal. Jangan kongsi eksport yang mengandungi maklumat sulit.

## Kaedah dan had

Setiap baris ialah satu dokumen. Token terdiri daripada huruf atau angka Unicode
dengan sempang atau apostrof dalaman. Emoji boleh kekal dalam teks tetapi tidak
dikira sebagai token. Kata henti dipadankan tanpa mengira huruf besar.
Senarai kata henti ringkas dan penapis emoji, URL serta e-mel berasaskan pola
tidak meliputi semua bentuk. Pembersihan bukan jaminan penyahkenalpastian.

CountVectorizer menghasilkan urutan 1–3 token selepas pembersihan dalam setiap
dokumen. Counter menjumlahkan kemunculan termasuk pertindihan. Purata hanya
mengambil kira dokumen bertoken. Kepelbagaian leksikal ialah bilangan token unik
dibahagi jumlah token, atau sifar jika tiada token.

Had setiap fail ialah 10,000,000 bait, 50,000 baris, 500,000 sel data dan 400,000 token.
Had medan CSV Python turut terpakai. Fail diproses dalam memori pelayan tanpa
API luar atau LLM. Hanya contoh sintetik menggunakan cache Streamlit bersama.
Hasil pengguna disimpan dalam sesi. Penggunaan memori meningkat mengikut
bilangan frasa unik, eksport dan sesi serentak.

## Pengesahan

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Ujian merangkumi Streamlit AppTest. Untuk semakan manual, muat naik
`data/sample_reviews.csv` v1.0 (500 ulasan sintetik, benih 42), pilih review_text
dan gunakan tetapan lalai. Jangkaan ialah 3,168 token, 69 token unik dan 5 dokumen
tanpa token. Semak carta, pratonton dan lima pilihan muat turun.

SHA-256 data v1.0: `2f3f8b0abee8268058f2c865efb86e89665e2545ffdbd85fac298e1bcea5ed6b`.

Ujian memori Linux menggunakan pandas.concat dengan 100 salinan contoh,
ignore_index=True dan analyze(frame, "review_text", {}). Puncak RSS proses
Python (resource.getrusage) ialah 165.3 MiB untuk 50,000 baris dan 316,800 token.
Ukuran ini tidak termasuk antara muka, eksport atau beban kosa kata tinggi.
