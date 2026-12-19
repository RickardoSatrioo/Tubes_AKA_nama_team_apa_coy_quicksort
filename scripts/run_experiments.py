"""Menjalankan seluruh eksperimen E1-E7 untuk laporan.

Hasil disimpan di folder results/:
  - E*_*.csv   : tabel hasil tiap eksperimen
  - E*_*.png   : grafik running time (matplotlib, siap tempel di laporan)
  - ringkasan.csv : gabungan semua eksperimen

Jalankan dari folder proyek:  python scripts/run_experiments.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.benchmark import run_benchmark  # noqa: E402
from src.dataset import load_transactions  # noqa: E402

RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

STANDARD = [1, 10, 50, 100, 500, 1000, 2000, 5000, 10000]
WORST = [1, 10, 50, 100, 250, 500, 1000, 2000, 5000, 10000]

EXPERIMENTS = [
    # id, nama file, judul, skenario, pivot, ukuran, ulang, batas rekursi
    ("E1", "acak_last", "Data acak, pivot elemen terakhir",
     "random", "last", STANDARD, 5, None),
    ("E2", "terurut_last_limitoff", "Data terurut, pivot terakhir (batas rekursi default)",
     "sorted", "last", WORST[:-1], 1, None),
    ("E3", "terurut_last", "Data terurut, pivot elemen terakhir",
     "sorted", "last", WORST, 3, 100_000),
    ("E4", "hampir_last", "Data hampir terurut (95%), pivot elemen terakhir",
     "nearly_sorted", "last", WORST, 3, 100_000),
    ("E5", "terbalik_last", "Data terurut terbalik, pivot elemen terakhir",
     "reversed", "last", WORST, 3, 100_000),
    ("E6", "terurut_random", "Data terurut, pivot acak",
     "sorted", "random", STANDARD, 5, None),
    ("E7", "terurut_middle", "Data terurut, pivot elemen tengah",
     "sorted", "middle", STANDARD, 5, None),
]

COLORS = {"iterative": "#B91C1C", "recursive": "#44403C"}
LABELS = {"iterative": "Iteratif", "recursive": "Rekursif"}


def plot(res, title, path, theory):
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for algo, grp in res.groupby("algoritma"):
        grp = grp.dropna(subset=["waktu_ms"]).sort_values("n")
        ax.plot(grp["n"], grp["waktu_ms"], marker="o", linewidth=2.2,
                color=COLORS[algo], label=LABELS[algo])
    valid = res.dropna(subset=["waktu_ms"])
    if theory and not valid.empty:
        n_max = float(valid["n"].max())
        t_ref = valid.loc[valid["n"] == valid["n"].max(), "waktu_ms"].mean()
        ns = np.linspace(1, n_max, 200)
        f = (lambda x: x * np.log2(np.maximum(x, 2))) if theory == "nlogn" \
            else (lambda x: x ** 2)
        label = "Teoritis c·n log n" if theory == "nlogn" else "Teoritis c·n²"
        ax.plot(ns, t_ref / f(n_max) * f(ns), "--", color="#A8A29E",
                linewidth=1.3, label=label)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("Ukuran input (n)")
    ax.set_ylabel("Running time (ms)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    df = load_transactions()
    print(f"Dataset: {len(df):,} transaksi")
    summary = []
    for eid, fname, title, scenario, pivot, sizes, repeat, limit in EXPERIMENTS:
        print(f"\n[{eid}] {title}")

        def progress(done, total, label):
            print(f"  {label} ({done}/{total})", flush=True)

        res = run_benchmark(df, sizes, scenario, pivot,
                            ["iterative", "recursive"], repeat=repeat,
                            recursion_limit=limit, progress=progress)
        res.insert(0, "eksperimen", eid)
        res.to_csv(RESULTS / f"{eid}_{fname}.csv", index=False)
        theory = "n2" if (pivot == "last" and scenario != "random") else "nlogn"
        plot(res, f"{eid}: {title}", RESULTS / f"{eid}_{fname}.png", theory)
        summary.append(res)

    pd.concat(summary).to_csv(RESULTS / "ringkasan.csv", index=False)
    print(f"\nSelesai. Hasil tersimpan di {RESULTS}")


if __name__ == "__main__":
    main()