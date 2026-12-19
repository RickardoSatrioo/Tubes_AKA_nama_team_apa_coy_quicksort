# Quick Sort Iteratif dan Rekursif pada Transaksi Kartu Kredit

Tugas Besar Analisis Kompleksitas Algoritma, Topik 43.

Proyek ini membandingkan Quick Sort versi iteratif (dengan stack eksplisit) dan versi rekursif dalam mengurutkan transaksi kartu kredit berdasarkan nominal. Perbandingan dilakukan melalui perhitungan kompleksitas dan pengukuran running time, kemudian disajikan dalam aplikasi web.

## Anggota Kelompok

Kelompok: nama team apa coy

| Nama | NIM |
|---|---|
| Rickardo Satrio | 103012680033 |
| Adam Maulana Chaniago | 103012680006 |

## Fitur Aplikasi

1. Antarmuka utama berisi ringkasan dan contoh data transaksi.
2. Pilihan algoritma iteratif, rekursif, atau keduanya.
3. Ukuran input yang dapat ditentukan sendiri atau dipilih dari preset.
4. Tabel perbandingan running time.
5. Grafik running time dan jumlah perbandingan.

Aplikasi juga menyediakan pilihan kondisi data, pilihan pivot, tampilan data sebelum dan sesudah diurutkan, serta unduhan hasil dalam format CSV.

## Cara Menjalankan

Proyek ini dikembangkan dengan Python 3.13. Perintah berikut ditulis untuk PowerShell di Windows.

```powershell
git clone https://github.com/RickardoSatrioo/Tubes_AKA_nama_team_apa_coy_quicksort.git
cd Tubes_AKA_nama_team_apa_coy_quicksort
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi terbuka di browser pada alamat http://localhost:8501.


## Kesimpulan

1. Running time kedua versi setara dan tidak ada versi yang selalu lebih cepat.
2. Kondisi data dan pemilihan pivot lebih berpengaruh daripada pilihan antara iteratif dan rekursif.
3. Versi iteratif dengan pivot acak paling tepat untuk studi kasus ini karena tidak terhenti oleh batas rekursi dan tidak melambat pada data terurut.

## Struktur Proyek

```text
app.py                  Antarmuka aplikasi
src/quicksort.py        Quick Sort iteratif dan rekursif
src/dataset.py          Pembacaan data dan pembentukan kondisi uji
src/benchmark.py        Pengukuran running time
src/charts.py           Pembuatan grafik
scripts/                Skrip dataset, eksperimen, dan uji kontrol
tests/                  Pengujian otomatis
data/transactions.csv   Data transaksi
results/                Tabel dan grafik hasil eksperimen
```

## Dataset

[Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) dari Machine Learning Group, Université Libre de Bruxelles. Dataset memuat 284.807 transaksi pada September 2013. Berkas `data/transactions.csv` sudah tersedia sehingga aplikasi dapat langsung dijalankan.