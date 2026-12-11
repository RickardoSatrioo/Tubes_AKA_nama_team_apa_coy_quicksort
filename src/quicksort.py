"""Quick Sort versi rekursif dan iteratif (stack eksplisit).

Setiap elemen data berbentuk tuple: (id_transaksi, amount, is_fraud).
Pengurutan dilakukan berdasarkan amount (indeks 1), secara in-place.
"""
import random
from dataclasses import dataclass

KEY = 1  # indeks kolom amount pada tuple


@dataclass
class SortStats:
    comparisons: int = 0  # jumlah perbandingan elemen dengan pivot
    swaps: int = 0        # jumlah pertukaran elemen
    max_depth: int = 0    # kedalaman rekursi / ukuran stack maksimum


def choose_pivot(low, high, strategy, rng):
    """Mengembalikan indeks pivot sesuai strategi."""
    if strategy == "middle":
        return (low + high) // 2
    if strategy == "random":
        return rng.randint(low, high)
    return high  # "last": elemen terakhir (pivot naif)


def partition(a, low, high, stats, strategy, rng):
    """Partisi Lomuto. Dipakai BERSAMA oleh versi rekursif & iteratif."""
    p = choose_pivot(low, high, strategy, rng)
    if p != high:
        a[p], a[high] = a[high], a[p]
        stats.swaps += 1

    pivot = a[high][KEY]
    i = low - 1
    for j in range(low, high):
        stats.comparisons += 1
        if a[j][KEY] <= pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
            stats.swaps += 1
    a[i + 1], a[high] = a[high], a[i + 1]
    stats.swaps += 1
    return i + 1


def quicksort_recursive(a, pivot="last", seed=42):
    """Quick Sort rekursif. Mengurutkan list a secara in-place."""
    stats = SortStats()
    rng = random.Random(seed)

    def _quicksort(low, high, depth):
        if low >= high:
            return
        if depth > stats.max_depth:
            stats.max_depth = depth
        p = partition(a, low, high, stats, pivot, rng)
        _quicksort(low, p - 1, depth + 1)   # sub-array kiri
        _quicksort(p + 1, high, depth + 1)  # sub-array kanan

    _quicksort(0, len(a) - 1, 1)
    return stats
def quicksort_iterative(a, pivot="last", seed=42):
    """Quick Sort iteratif memakai stack eksplisit (list Python)."""
    stats = SortStats()
    rng = random.Random(seed)
    stack = [(0, len(a) - 1)]  # stack berisi pasangan (low, high)

    while stack:
        if len(stack) > stats.max_depth:
            stats.max_depth = len(stack)
        low, high = stack.pop()
        if low >= high:
            continue
        p = partition(a, low, high, stats, pivot, rng)
        # kanan di-push dulu agar kiri diproses lebih dulu (sama seperti rekursif)
        stack.append((p + 1, high))
        stack.append((low, p - 1))
    return stats