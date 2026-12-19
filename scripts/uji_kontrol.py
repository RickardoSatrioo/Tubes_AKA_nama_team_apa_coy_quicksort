"""Uji kontrol: jumlah perbandingan pada data unik vs data transaksi asli.

Hasil disimpan di results/uji_kontrol.csv. Yang dihitung hanya jumlah
operasi, bukan waktu, sehingga hasilnya selalu sama setiap dijalankan.

Jalankan dari folder proyek:  python scripts/uji_kontrol.py
"""
import random
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.dataset import load_transactions, make_dataset  # noqa: E402
from src.quicksort import quicksort_iterative  # noqa: E402


def perbandingan_terbaik(n):
    """C(n) = (n - 1) + C(kiri) + C(kanan) dengan pembagian seimbang."""
    if n <= 1:
        return 0
    kiri = (n - 1) // 2
    return n - 1 + perbandingan_terbaik(kiri) + perbandingan_terbaik(n - 1 - kiri)


def perbandingan_rata_rata(n):
    """Nilai harapan 2(n + 1)H(n) - 4n untuk elemen unik."""
    return 2 * (n + 1) * sum(1 / i for i in range(1, n + 1)) - 4 * n


def main():
    df = load_transactions()
    rows = []
    for n in (100, 500, 1000, 2000, 5000, 10000):
        acak = [(i, float(i), 0) for i in range(n)]
        random.Random(42).shuffle(acak)
        urut = [(i, float(i), 0) for i in range(n)]
        s_acak = quicksort_iterative(acak, pivot="last")
        s_urut = quicksort_iterative(urut, pivot="middle")
        s_asli = quicksort_iterative(make_dataset(df, n, "random"), pivot="last")
        jumlah = Counter(df["Amount"].head(n))
        rows.append({
            "n": n,
            "terbaik_teori": perbandingan_terbaik(n),
            "terbaik_unik": s_urut.comparisons,
            "rata2_teori": round(perbandingan_rata_rata(n)),
            "acak_unik": s_acak.comparisons,
            "biaya_duplikat": sum(k * (k - 1) // 2 for k in jumlah.values()),
            "acak_asli": s_asli.comparisons,
            "stack_unik": s_acak.max_depth,
            "stack_asli": s_asli.max_depth,
            "nilai_unik": len(jumlah),
            "frekuensi_maks": max(jumlah.values()),
        })
    hasil = pd.DataFrame(rows)
    hasil.to_csv(ROOT / "results" / "uji_kontrol.csv", index=False)
    print(hasil.to_string(index=False))


if __name__ == "__main__":
    main()
