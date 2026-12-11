"""Memuat dataset dan membentuk skenario data uji."""
import random
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "transactions.csv"

SCENARIOS = {
    "random": "Acak (rata-rata)",
    "sorted": "Sudah terurut naik",
    "nearly_sorted": "Hampir terurut (95%)",
    "reversed": "Terurut terbalik",
}


def load_transactions(path=DATA_PATH):
    """Membaca transactions.csv menjadi DataFrame."""
    return pd.read_csv(path)


def make_dataset(df, n, scenario="random", seed=42):
    """Mengambil n transaksi pertama lalu menyusunnya sesuai skenario.

    Mengembalikan list of tuple (id, amount, is_fraud).
    """
    n = max(1, min(n, len(df)))
    sub = df.head(n)
    data = list(zip(sub["id"].tolist(), sub["Amount"].tolist(),
                    sub["Class"].tolist()))
    rng = random.Random(seed)  # seed tetap agar hasil bisa direproduksi

    if scenario == "random":
        rng.shuffle(data)
    elif scenario == "sorted":
        data.sort(key=lambda t: t[1])
    elif scenario == "reversed":
        data.sort(key=lambda t: t[1], reverse=True)
    elif scenario == "nearly_sorted":
        data.sort(key=lambda t: t[1])
        for _ in range(max(1, n * 5 // 100)):  # tukar acak 5% pasangan
            i, j = rng.randrange(n), rng.randrange(n)
            data[i], data[j] = data[j], data[i]
    else:
        raise ValueError(f"Skenario tidak dikenal: {scenario}")
    return data