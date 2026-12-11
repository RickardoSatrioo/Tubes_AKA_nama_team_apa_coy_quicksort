"""Mengukur running time Quick Sort iteratif vs rekursif."""
import gc
import statistics
import sys
import time

import pandas as pd

from .dataset import make_dataset
from .quicksort import quicksort_iterative, quicksort_recursive

ALGORITHMS = {
    "iterative": quicksort_iterative,
    "recursive": quicksort_recursive,
}


def is_sorted(data):
    return all(data[i - 1][1] <= data[i][1] for i in range(1, len(data)))


def run_benchmark(df, sizes, scenario, pivot, algorithms, repeat=3,
                  recursion_limit=None, progress=None):
    """Menjalankan benchmark untuk setiap n x algoritma.

    Mengembalikan DataFrame (format panjang): satu baris per (n, algoritma).
    """
    rows = []
    total = len(sizes) * len(algorithms)
    done = 0
    old_limit = sys.getrecursionlimit()
    if recursion_limit:
        sys.setrecursionlimit(recursion_limit)

    try:
        for n in sizes:
            base = make_dataset(df, n, scenario)  # di luar pengukuran waktu
            for algo in algorithms:
                sort_fn = ALGORITHMS[algo]
                row = {"n": n, "algoritma": algo, "waktu_ms": None,
                       "perbandingan": None, "swap": None,
                       "kedalaman_maks": None, "valid": None, "error": None}
                times = []
                try:
                    for _ in range(repeat):
                        data = base.copy()  # salinan baru tiap percobaan
                        gc.disable()        # cegah garbage collector mengganggu
                        start = time.perf_counter()
                        stats = sort_fn(data, pivot=pivot)
                        elapsed = time.perf_counter() - start
                        gc.enable()
                        times.append(elapsed * 1000)  # detik -> milidetik
                    row.update(
                        waktu_ms=round(statistics.median(times), 4),
                        perbandingan=stats.comparisons,
                        swap=stats.swaps,
                        kedalaman_maks=stats.max_depth,
                        valid=is_sorted(data),
                    )
                except RecursionError:
                    row["error"] = "RecursionError: batas rekursi terlampaui"
                finally:
                    gc.enable()
                rows.append(row)
                done += 1
                if progress:
                    progress(done, total, f"n = {n:,} | {algo}")
    finally:
        sys.setrecursionlimit(old_limit)

    return pd.DataFrame(rows)