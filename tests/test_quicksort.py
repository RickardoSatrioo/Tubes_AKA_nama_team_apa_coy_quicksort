import random

import pytest

from src.quicksort import quicksort_iterative, quicksort_recursive

rng = random.Random(0)
CASES = {
    "kosong": [],
    "satu_elemen": [5.0],
    "dua_elemen": [2.0, 1.0],
    "semua_sama": [3.0] * 50,
    "terurut": [float(x) for x in range(200)],
    "terbalik": [float(x) for x in range(200, 0, -1)],
    "acak": [round(rng.uniform(0, 2000), 2) for _ in range(1000)],
    "banyak_duplikat": [float(rng.choice([1, 9.99, 15, 99])) for _ in range(300)],
}


def to_records(amounts):
    return [(i, amount, 0) for i, amount in enumerate(amounts)]


@pytest.mark.parametrize("sort_fn", [quicksort_iterative, quicksort_recursive])
@pytest.mark.parametrize("pivot", ["last", "middle", "random"])
@pytest.mark.parametrize("case", list(CASES))
def test_hasil_terurut(sort_fn, pivot, case):
    data = to_records(CASES[case])
    expected = sorted(r[1] for r in data)
    sort_fn(data, pivot=pivot)
    assert [r[1] for r in data] == expected


@pytest.mark.parametrize("pivot", ["last", "middle", "random"])
def test_jumlah_operasi_sama(pivot):
    """Iteratif & rekursif harus melakukan operasi yang identik."""
    a = to_records(CASES["acak"])
    b = list(a)
    s_iter = quicksort_iterative(a, pivot=pivot)
    s_rec = quicksort_recursive(b, pivot=pivot)
    assert s_iter.comparisons == s_rec.comparisons
    assert s_iter.swaps == s_rec.swaps


def test_kasus_terburuk_n_kuadrat():
    """Data terurut + pivot terakhir => perbandingan = n(n-1)/2."""
    n = 300
    data = to_records([float(x) for x in range(n)])
    stats = quicksort_iterative(data, pivot="last")
    assert stats.comparisons == n * (n - 1) // 2