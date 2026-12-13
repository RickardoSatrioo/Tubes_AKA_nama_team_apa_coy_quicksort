import numpy as np
import plotly.graph_objects as go

LABELS = {"iterative": "Iteratif", "recursive": "Rekursif"}
COLORS = {"iterative": "#D70015", "recursive": "#86868B"}
THEORY_COLORS = {"n log n": "#AEAEB2", "n²": "#1D1D1F"}
FONT = "-apple-system, BlinkMacSystemFont, Inter, Segoe UI, sans-serif"
GRID = "#F2F2F7"


def _layout(fig, title, y_title, log_scale):
    fig.update_layout(
        title=title,
        xaxis_title="Ukuran input (n)",
        yaxis_title=y_title,
        template="plotly_white",
        hovermode="x unified",
        separators=",.",  # desimal koma, ribuan titik (format Indonesia)
        font=dict(family=FONT, size=13, color="#6E6E73"),
        title_font=dict(size=17, color="#1D1D1F"),
        title_x=0, title_pad=dict(l=4),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0,
                    font=dict(size=12)),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#E5E5EA",
                        font=dict(family=FONT, color="#1D1D1F")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=88, b=8),
        height=460,
    )
    fig.update_xaxes(gridcolor=GRID, linecolor="#E5E5EA", zeroline=False,
                     tickformat=",d", hoverformat=",d")
    fig.update_yaxes(gridcolor=GRID, linecolor="#E5E5EA", zeroline=False)
    if log_scale:
        fig.update_xaxes(type="log")
        fig.update_yaxes(type="log")
    return fig


def running_time_chart(res, log_scale=False, show_theory=False):
    """Grafik garis running time (ms) terhadap n untuk tiap algoritma."""
    fig = go.Figure()
    for algo, grp in res.groupby("algoritma"):
        grp = grp.dropna(subset=["waktu_ms"]).sort_values("n")
        fig.add_trace(go.Scatter(
            x=grp["n"], y=grp["waktu_ms"], mode="lines+markers",
            name=LABELS[algo], line=dict(color=COLORS[algo], width=2.5),
            hovertemplate="%{y:,.2f} ms",
            marker=dict(size=7, line=dict(color="#FFFFFF", width=1.5)),
        ))

    valid = res.dropna(subset=["waktu_ms"])
    if show_theory and not valid.empty:
        # skala kurva teoritis disamakan dengan titik n terbesar
        n_max = float(valid["n"].max())
        t_ref = valid.loc[valid["n"] == valid["n"].max(), "waktu_ms"].mean()
        ns = np.array(sorted(res["n"].unique()), dtype=float)
        curves = {
            "n log n": lambda x: x * np.log2(np.maximum(x, 2)),
            "n²": lambda x: x ** 2,
        }
        for name, f in curves.items():
            c = t_ref / f(n_max)
            fig.add_trace(go.Scatter(
                x=ns, y=c * f(ns), mode="lines", name=f"Teoritis {name}",
                line=dict(dash="dash", width=1.5, color=THEORY_COLORS[name]),
                hovertemplate="%{y:,.2f} ms",
            ))

    return _layout(fig, "Running time Quick Sort", "Running time (ms)",
                log_scale)


def comparisons_chart(res, log_scale=False):
    """Grafik batang jumlah perbandingan untuk tiap n."""
    fig = go.Figure()
    for algo, grp in res.groupby("algoritma"):
        grp = grp.dropna(subset=["perbandingan"]).sort_values("n")
        fig.add_trace(go.Bar(
            x=grp["n"].map(lambda v: f"{v:,}".replace(",", ".")),
            y=grp["perbandingan"], hovertemplate="%{y:,d}",
            name=LABELS[algo], marker_color=COLORS[algo],
        ))
    fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08)
    fig = _layout(fig, "Jumlah perbandingan", "Jumlah perbandingan", False)
    fig.update_xaxes(type="category", tickformat="", hoverformat="")
    fig.update_yaxes(tickformat=",d")
    if log_scale:
        fig.update_yaxes(type="log")
    return fig