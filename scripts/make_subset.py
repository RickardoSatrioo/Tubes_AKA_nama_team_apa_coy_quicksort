"""Membuat data/transactions.csv (kolom id, Time, Amount, Class)"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "creditcard.csv"
DST = ROOT / "data" / "transactions.csv"

df = pd.read_csv(SRC, usecols=["Time", "Amount", "Class"])
df.insert(0, "id", range(1, len(df) + 1))
df.to_csv(DST, index=False)

print(f"Tersimpan: {DST}")
print(f"Jumlah baris : {len(df):,}")
print(f"Jumlah fraud : {int(df['Class'].sum()):,}")
print(f"Ukuran file  : {DST.stat().st_size / 1_000_000:.1f} MB")