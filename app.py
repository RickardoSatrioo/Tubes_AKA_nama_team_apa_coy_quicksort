import pandas as pd
import streamlit as st

from src.benchmark import run_benchmark
from src.charts import LABELS, comparisons_chart, running_time_chart
from src.dataset import SCENARIOS, load_transactions, make_dataset
from src.quicksort import quicksort_iterative

st.set_page_config(
    page_title="Quick Sort Benchmark",
    page_icon=":material/bar_chart:",
    layout="wide",
)

PIVOTS = {
    "last": "Elemen terakhir (naif)",
    "middle": "Elemen tengah",
    "random": "Acak",
}
PRESETS = {
    "Standar (1 - 10.000)": "1, 10, 50, 100, 500, 1000, 2000, 5000, 10000",
    "Cepat (1 - 1.000)": "1, 10, 50, 100, 250, 500, 1000",
    "Besar (1.000 - 50.000)": "1000, 5000, 10000, 20000, 50000",
}


def load_css(path="assets/style.css"):
    try:
        with open(path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


@st.cache_data(show_spinner="Memuat dataset...")
def get_data():
    return load_transactions()


def parse_sizes(text, max_n):
    """Mengubah teks '1, 10, 100' menjadi list angka yang valid."""
    sizes = set()
    for part in text.split(","):
        part = part.strip().replace(".", "")
        if part.isdigit() and 1 <= int(part) <= max_n:
            sizes.add(int(part))
    return sorted(sizes)


def fmt_int(x):
    return f"{x:,}".replace(",", ".")


def faster(row):
    it, rk = row.get("Iteratif"), row.get("Rekursif")
    if pd.isna(it) or pd.isna(rk):
        return "-"
    return "Iteratif" if it < rk else "Rekursif"


load_css()
df = get_data()
if "history" not in st.session_state:
    st.session_state.history = []

# ------------------------------------------------------------------ SIDEBAR
with st.sidebar:
    st.subheader("Pengaturan", icon=":material/tune:")
    algorithms = st.multiselect(
        "Algoritma", options=list(LABELS), default=list(LABELS),
        format_func=LABELS.get,
    )
    preset = st.selectbox("Preset ukuran input", list(PRESETS))
    sizes_text = st.text_input("Ukuran input (n), pisahkan dengan koma",
                               value=PRESETS[preset])
    scenario = st.selectbox("Skenario data", list(SCENARIOS),
                            format_func=SCENARIOS.get)
    pivot = st.selectbox("Strategi pivot", list(PIVOTS),
                         format_func=PIVOTS.get)
    repeat = st.slider("Pengulangan per ukuran (diambil median)", 1, 10, 3)
    raise_limit = st.toggle(
        "Naikkan batas rekursi Python",
        help="Default Python = 1000. Aktifkan agar rekursif tetap bisa "
             "berjalan di kasus terburuk (data terurut + pivot naif).",
    )
    st.space("small")
    run_clicked = st.button("Jalankan benchmark", type="primary",
                            icon=":material/play_arrow:", width="stretch",
                            key="run_btn")

# ------------------------------------------------------------------ HEADER
st.markdown(
    """
    <div class="hero">
      <span class="eyebrow">Tugas Besar AKA &middot; Topik 43</span>
      <h1>Quick Sort: iteratif vs rekursif</h1>
      <p>Analisis running time pengurutan nominal transaksi nasabah
      pada Credit Card Fraud Detection Dataset.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if run_clicked:
    sizes = parse_sizes(sizes_text, len(df))
    if not algorithms:
        st.error("Pilih minimal satu algoritma.")
    elif not sizes:
        st.error("Ukuran input tidak valid. Contoh: 10, 100, 1000")
    else:
        bar = st.progress(0.0, text="Menjalankan benchmark...")

        def update(done, total, label):
            bar.progress(done / total, text=f"{label} ({done}/{total})")

        result = run_benchmark(
            df, sizes, scenario, pivot, algorithms, repeat=repeat,
            recursion_limit=100_000 if raise_limit else None,
            progress=update,
        )
        bar.empty()
        st.session_state.history.insert(0, {
            "jam": pd.Timestamp.now().strftime("%H:%M:%S"),
            "scenario": scenario,
            "pivot": pivot,
            "repeat": repeat,
            "result": result,
        })
        st.toast("Benchmark selesai. Buka tab Hasil benchmark.",
                 icon=":material/check_circle:")

tab_home, tab_bench, tab_preview, tab_about = st.tabs(
    [":material/home: Beranda", ":material/timer: Hasil benchmark",
     ":material/swap_vert: Preview pengurutan",
     ":material/menu_book: Tentang algoritma"]
)

# ------------------------------------------------------------------ BERANDA
with tab_home:
    st.space("small")
    with st.container(key="kpis"):
        c1, c2, c3, c4 = st.columns(4, gap="medium")
        c1.metric("Total transaksi", fmt_int(len(df)), border=True)
        c2.metric("Transaksi fraud", fmt_int(int(df["Class"].sum())),
                  border=True)
        c3.metric("Nominal terkecil", f"€ {df['Amount'].min():,.2f}",
                  border=True)
        c4.metric("Nominal terbesar", f"€ {df['Amount'].max():,.2f}",
                  border=True)

    st.space("small")
    st.markdown("### Cara menggunakan")
    st.markdown(
        "1. Pilih **algoritma** (iteratif, rekursif, atau keduanya) di sidebar.\n"
        "2. Tentukan **ukuran input** (n) atau pilih preset.\n"
        "3. Pilih **skenario data** dan **strategi pivot**.\n"
        "4. Klik **Jalankan benchmark**, lalu lihat tabel & grafik di tab "
        "**Hasil benchmark**."
    )
    st.space("small")
    st.markdown("### Contoh data transaksi")
    st.dataframe(df.head(10), hide_index=True)

# ------------------------------------------------------------------ HASIL
with tab_bench:
    history = st.session_state.history
    if not history:
        st.info("Belum ada hasil. Atur parameter di sidebar lalu klik "
                "**Jalankan benchmark**.", icon=":material/info:")
    else:
        labels = [
            f"#{len(history) - i} | {h['jam']} | {SCENARIOS[h['scenario']]}"
            f" | pivot: {PIVOTS[h['pivot']]}"
            for i, h in enumerate(history)
        ]
        idx = st.selectbox("Riwayat benchmark", range(len(history)),
                           format_func=lambda i: labels[i])
        run = history[idx]
        res = run["result"]

        errors = res[res["error"].notna()]
        if not errors.empty:
            ns = ", ".join(fmt_int(n) for n in errors["n"])
            st.warning(f"Rekursif gagal pada n = {ns} karena kedalaman rekursi "
                       "melebihi batas Python. Aktifkan **Naikkan batas "
                       "rekursi** untuk mengukur waktunya.",
                       icon=":material/warning:")

        # --- tabel perbandingan running time (fitur wajib #4)
        st.space("small")
        st.markdown("### Tabel perbandingan running time (ms)")
        wide = (res.pivot(index="n", columns="algoritma", values="waktu_ms")
                .rename(columns=LABELS))
        if {"Iteratif", "Rekursif"} <= set(wide.columns):
            wide["Selisih (ms)"] = wide["Rekursif"] - wide["Iteratif"]
            wide["Rasio Rek/It"] = wide["Rekursif"] / wide["Iteratif"]
            wide["Lebih cepat"] = wide.apply(faster, axis=1)
        st.dataframe(wide.reset_index(), hide_index=True)

        if {"Iteratif", "Rekursif"} <= set(wide.columns):
            # n kecil (< 100) diabaikan: waktunya terlalu singkat sehingga
            # rasionya didominasi noise pengukuran
            ratio = wide.loc[wide.index >= 100, "Rasio Rek/It"].dropna()
            if not ratio.empty:
                st.info(f"Median rasio waktu rekursif/iteratif (n ≥ 100) = "
                        f"**{ratio.median():.2f}x** pada percobaan ini.",
                        icon=":material/insights:")

        # --- grafik running time (fitur wajib #5)
        st.space("medium")
        st.markdown("### Grafik running time")
        with st.container(horizontal=True, gap="large"):
            log_scale = st.toggle("Skala logaritmik")
            show_theory = st.toggle("Tampilkan kurva teoritis (n log n & n²)")
        with st.container(border=True, key="panel_time"):
            st.plotly_chart(running_time_chart(res, log_scale, show_theory))
        st.space("small")
        with st.container(border=True, key="panel_cmp"):
            st.plotly_chart(comparisons_chart(res, log_scale))
        st.space("small")

        with st.expander("Detail lengkap (perbandingan, swap, kedalaman)",
                         icon=":material/table_view:"):
            st.dataframe(res.replace({"algoritma": LABELS}), hide_index=True)

        file_name = f"hasil_{run['scenario']}_{run['pivot']}.csv"
        st.download_button("Unduh hasil (CSV)",
                           res.to_csv(index=False).encode("utf-8"),
                           file_name=file_name, mime="text/csv",
                           icon=":material/download:")
        st.caption("Tip: grafik bisa diunduh sebagai PNG lewat ikon kamera "
                   "di pojok kanan atas grafik.")

# ------------------------------------------------------------------ PREVIEW
with tab_preview:
    st.space("small")
    st.markdown("### Lihat data sebelum dan sesudah diurutkan")
    p1, p2 = st.columns(2, gap="large")
    n_prev = p1.slider("Jumlah transaksi", 5, 50, 15)
    sc_prev = p2.selectbox("Skenario", list(SCENARIOS),
                           format_func=SCENARIOS.get, key="prev_scenario")
    data = make_dataset(df, n_prev, sc_prev)
    cols = ["ID", "Amount (€)", "Fraud"]
    before = pd.DataFrame(data, columns=cols)
    sorted_data = list(data)
    stats = quicksort_iterative(sorted_data, pivot="middle")
    after = pd.DataFrame(sorted_data, columns=cols)
    for frame in (before, after):
        frame["Fraud"] = frame["Fraud"].map({1: "🚨 Ya", 0: "Tidak"})

    st.space("small")
    left, right = st.columns(2, gap="large")
    left.markdown("**Sebelum diurutkan**")
    left.dataframe(before, hide_index=True)
    right.markdown("**Sesudah diurutkan (berdasarkan Amount)**")
    right.dataframe(after, hide_index=True)
    st.caption(f"Perbandingan: {stats.comparisons} | Swap: {stats.swaps} | "
               f"Kedalaman stack maks: {stats.max_depth}")

# ------------------------------------------------------------------ TENTANG
with tab_about:
    st.space("small")
    st.markdown("### Quick Sort")
    st.markdown(
        "Quick Sort memilih sebuah **pivot**, lalu mempartisi data sehingga "
        "elemen ≤ pivot berada di kiri dan elemen > pivot di kanan. "
        "Proses diulang pada sub-array kiri dan kanan."
    )
    st.space("small")
    a1, a2 = st.columns(2, gap="large")
    a1.markdown("**Rekursif**")
    a1.code(
        "quickSort(A, low, high):\n"
        "  if low < high:\n"
        "    p = partition(A, low, high)\n"
        "    quickSort(A, low, p - 1)\n"
        "    quickSort(A, p + 1, high)",
        language="text",
    )
    a2.markdown("**Iteratif (stack eksplisit)**")
    a2.code(
        "stack.push((0, n - 1))\n"
        "while stack tidak kosong:\n"
        "  (low, high) = stack.pop()\n"
        "  if low < high:\n"
        "    p = partition(A, low, high)\n"
        "    stack.push((p + 1, high))\n"
        "    stack.push((low, p - 1))",
        language="text",
    )
    st.space("medium")
    st.markdown("### Kompleksitas")
    st.table(pd.DataFrame({
        "Kasus": ["Terbaik", "Rata-rata", "Terburuk"],
        "Waktu": ["O(n log n)", "O(n log n)", "O(n²)"],
        "Ruang (stack)": ["O(log n)", "O(log n)", "O(n)"],
        "Kapan terjadi": [
            "Pivot selalu membagi data menjadi dua bagian seimbang",
            "Data acak",
            "Data sudah/hampir terurut dengan pivot elemen terakhir",
        ],
    }))