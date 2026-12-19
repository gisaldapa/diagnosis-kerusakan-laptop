"""
app.py
Antarmuka web Streamlit untuk Project Akhir Mata Kuliah Kecerdasan Buatan:
"Optimasi Urutan Pemeriksaan dan Diagnosis Kerusakan Laptop Mati Total pada
Salman Komputer Menggunakan Metode Backward Chaining dan Algoritma A*"
Kelompok 4, Kelas A, S1 Teknik Informatika, Universitas Muhammadiyah Sukabumi.
"""

import json
import os
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from benchmark import (
    DEFAULT_RUNS,
    run_full_suite,
)
from data_model import (
    COST_PER_MINUTE,
    DEMO_PRESETS,
    EDGES,
    FACTS,
    GOAL_NODES,
    HEURISTICS,
    NODES,
    RULES,
    START_NODE,
    format_rupiah,
)
from reasoning import diagnose_and_prune
from searching import (
    format_path_arrow,
    format_sop_steps,
    run_all_algorithms,
)

# ==============================================================================
# Konfigurasi Halaman & Gaya CSS (Putih & Biru Solid — Bersih & Profesional)
# ==============================================================================
st.set_page_config(
    page_title="Salman Komputer — Diagnosis Laptop Mati Total (BC + A*)",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    /* Tipografi & warna dasar bersih */
    .stApp {
        background-color: #FFFFFF;
        color: #0F172A;
    }

    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }

    /* Header utama solid tanpa gradient text */
    .app-header {
        background-color: #1E3A8A;
        color: #FFFFFF;
        padding: 1.25rem 1.5rem;
        border-radius: 8px;
        margin-bottom: 1.25rem;
        border-left: 6px solid #3B82F6;
    }
    .app-header h1 {
        color: #FFFFFF !important;
        font-size: 1.45rem;
        font-weight: 700;
        margin: 0 0 0.3rem 0;
        line-height: 1.3;
    }
    .app-header p {
        color: #DBEAFE;
        font-size: 0.9rem;
        margin: 0;
    }

    /* Strip metrik ringkas (tanpa kartu kembar berulang) */
    .metric-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        background-color: #FFFFFF;
        margin-bottom: 1.15rem;
        overflow: hidden;
    }
    .metric-cell {
        padding: 0.9rem 1.1rem;
        border-right: 1px solid #E2E8F0;
    }
    .metric-cell:last-child {
        border-right: none;
    }
    .metric-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        margin-bottom: 0.25rem;
    }
    .metric-value {
        font-size: 1.4rem;
        font-weight: 700;
        color: #1E3A8A;
        line-height: 1.2;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 0.2rem;
    }

    /* Banner rekomendasi spesifik */
    .banner-proved {
        background-color: #EFF6FF;
        border: 1px solid #93C5FD;
        border-left: 5px solid #1D4ED8;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
    }
    .banner-g6-highlight {
        background-color: #DBEAFE;
        border: 1px solid #3B82F6;
        border-left: 5px solid #1E3A8A;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
    }
    .banner-unproved {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #64748B;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
    }
    .banner-title {
        font-weight: 700;
        font-size: 1rem;
        color: #0F172A;
        margin-bottom: 0.35rem;
    }
    .banner-body {
        font-size: 0.92rem;
        color: #1E293B;
        line-height: 1.5;
    }

    /* Chip simpul dipangkas */
    .pruned-box {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 0.8rem 1rem;
        margin-bottom: 1rem;
    }
    .node-chip {
        display: inline-block;
        background-color: #EFF6FF;
        color: #1E3A8A;
        border: 1px solid #BFDBFE;
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.82rem;
        font-weight: 600;
        margin: 0.15rem 0.25rem 0.15rem 0;
    }

    /* Badge status premis */
    .status-ok {
        color: #1E3A8A;
        font-weight: 700;
    }
    .status-fail {
        color: #B91C1C;
        font-weight: 700;
    }
    .status-pending {
        color: #64748B;
        font-weight: 600;
    }

    /* Penyesuaian tab Streamlit */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 2px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 0.55rem 1.1rem;
        font-weight: 600;
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        color: #1D4ED8 !important;
        border-bottom-color: #1D4ED8 !important;
    }

    @media (max-width: 900px) {
        .metric-strip {
            grid-template-columns: repeat(2, 1fr);
        }
        .metric-cell {
            border-bottom: 1px solid #E2E8F0;
        }
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

UNSET_VALUE = ""


# ==============================================================================
# Manajemen Session State untuk Preset Cepat & Input Fakta F1-F18
# ==============================================================================
def apply_preset_to_state(preset_name: str) -> None:
    """Menerapkan preset skenario demo ke session_state."""
    preset = DEMO_PRESETS[preset_name]
    st.session_state["selected_hypothesis"] = preset["hipotesis"]
    for f_code in FACTS:
        st.session_state[f"fact_{f_code}"] = preset["fakta"].get(f_code, UNSET_VALUE)
    st.session_state["active_preset"] = preset_name


def init_session_state() -> None:
    default_preset = "S4: Short Kapasitor B+ (< Rp20.000) [G6]"
    if "active_preset" not in st.session_state:
        apply_preset_to_state(default_preset)
    if "benchmark_report" not in st.session_state:
        st.session_state["benchmark_report"] = None


init_session_state()


def on_preset_change() -> None:
    chosen = st.session_state["preset_selector"]
    if chosen != "Input Manual":
        apply_preset_to_state(chosen)
    else:
        st.session_state["active_preset"] = "Input Manual"


def reset_all_facts() -> None:
    for f_code in FACTS:
        st.session_state[f"fact_{f_code}"] = UNSET_VALUE
    st.session_state["preset_selector"] = "Input Manual"
    st.session_state["active_preset"] = "Input Manual"


# ==============================================================================
# Helper Visualisasi Grafik Batang (Palet Putih & Biru Solid)
# ==============================================================================
def build_single_comparison_figure(search_results: Dict[str, Dict[str, Any]]):
    """Membuat 2 grafik batang berdampingan (Waktu Menit & Simpul Diekspansi)."""
    algos = ["BFS", "UCS", "A*", "BC+A*"]
    costs = [search_results[a]["cost_minutes"] or 0 for a in algos]
    expanded = [search_results[a]["expanded"] for a in algos]
    colors = ["#94A3B8", "#60A5FA", "#2563EB", "#1E3A8A"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.9), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")

    # Subplot 1: Biaya Waktu (Menit)
    ax1.set_facecolor("#FFFFFF")
    bars1 = ax1.bar(algos, costs, color=colors, width=0.56)
    ax1.set_title("Biaya Waktu Pemeriksaan (Menit)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.set_ylabel("Menit (Rp2.000/menit)", fontsize=9, color="#334155")
    ax1.set_ylim(0, max(costs + [10]) * 1.22)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, val in zip(bars1, costs):
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + max(costs + [10]) * 0.025,
            f"{val} mnt",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    # Subplot 2: Jumlah Simpul Diekspansi
    ax2.set_facecolor("#FFFFFF")
    bars2 = ax2.bar(algos, expanded, color=colors, width=0.56)
    ax2.set_title("Jumlah Simpul Diekspansi", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.set_ylabel("Jumlah Simpul (dari 24)", fontsize=9, color="#334155")
    ax2.set_ylim(0, max(expanded + [6]) * 1.25)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, val in zip(bars2, expanded):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + max(expanded + [6]) * 0.025,
            f"{val}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    fig.tight_layout(pad=1.8)
    return fig


def build_benchmark_figures(benchmark_rows: List[Dict[str, Any]]):
    """Membuat 2 grafik perbandingan lengkap S1-S5 untuk Tab Pengujian Otomatis."""
    scenarios_order = ["S1", "S2", "S3", "S4", "S5"]
    goal_map = {"S1": "G2", "S2": "G4", "S3": "G5", "S4": "G6", "S5": "G7"}
    x_labels = [f"{s}\n({goal_map[s]})" for s in scenarios_order]
    algos = ["BFS", "UCS", "A*", "BC+A*"]
    colors = {"BFS": "#94A3B8", "UCS": "#60A5FA", "A*": "#2563EB", "BC+A*": "#1E3A8A"}
    lookup = {(r["skenario"], r["algoritma"]): r for r in benchmark_rows}

    x = np.arange(len(scenarios_order))
    width = 0.19

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")

    for ax, metric_key, title, ylabel, ylim in [
        (ax1, "path_cost_menit", "Biaya Waktu Pemeriksaan S1–S5 (Menit)", "Menit", 88),
        (ax2, "simpul_diekspansi", "Jumlah Simpul Diekspansi S1–S5", "Simpul", 29),
    ]:
        ax.set_facecolor("#FFFFFF")
        for i, alg in enumerate(algos):
            vals = [lookup[(sc, alg)][metric_key] for sc in scenarios_order]
            bars = ax.bar(x + (i - 1.5) * width, vals, width, label=alg, color=colors[alg])
            for bar, val in zip(bars, vals):
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    val + ylim * 0.015,
                    f"{val}",
                    ha="center",
                    va="bottom",
                    fontsize=7.5,
                    fontweight="bold" if alg == "BC+A*" else "normal",
                    color="#0F172A",
                )
        ax.set_title(title, fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
        ax.set_ylabel(ylabel, fontsize=9, color="#334155")
        ax.set_xticks(x)
        ax.set_xticklabels(x_labels, fontsize=8.5, color="#0F172A")
        ax.set_ylim(0, ylim)
        ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", ncol=4, fontsize=8, loc="upper left")

    fig.tight_layout(pad=1.6)
    return fig


# ==============================================================================
# SIDEBAR KIRI: Mode Bahasa, Preset Cepat, Hipotesis Tujuan, dan Fakta F1-F18
# ==============================================================================
with st.sidebar:
    st.markdown("### Pengaturan Diagnosis")

    # 1. Toggle mode bahasa
    lang_mode = st.radio(
        "Mode Bahasa Antarmuka",
        options=["Teknisi Servis", "Pengguna Awam"],
        index=0,
        horizontal=True,
        help="Ubah istilah pertanyaan gejala dan rekomendasi perbaikan antara bahasa teknis servis dan bahasa non-teknis.",
    )
    is_awam = lang_mode == "Pengguna Awam"

    st.divider()

    # 2. Dropdown Preset Cepat
    preset_names = list(DEMO_PRESETS.keys())
    selected_preset = st.selectbox(
        "Preset Cepat Demo (S1–S5 & K10)",
        options=preset_names,
        index=preset_names.index(st.session_state["active_preset"])
        if st.session_state["active_preset"] in preset_names
        else 0,
        key="preset_selector",
        on_change=on_preset_change,
    )
    st.caption(DEMO_PRESETS[selected_preset]["deskripsi"])

    # 3. Pilihan Hipotesis Tujuan (G1-G7)
    def format_goal_option(code: str) -> str:
        node = NODES[code]
        label = node["nama_awam"] if is_awam else node["nama"]
        return f"{code} — {label}"

    selected_goal = st.selectbox(
        "Hipotesis Tujuan Diagnosis (G1–G7)",
        options=GOAL_NODES,
        key="selected_hypothesis",
        format_func=format_goal_option,
    )

    st.divider()

    # 4. Input Fakta Gejala & Hasil Pengukuran (F1-F18)
    col_lbl, col_rst = st.columns([2.2, 1])
    with col_lbl:
        st.markdown("#### Fakta Gejala (F1–F18)")
    with col_rst:
        st.button("Reset", on_click=reset_all_facts, width="stretch")

    fact_groups = [
        ("Tahap 1: Eksternal & Visual", ["F1", "F2", "F3", "F4", "F5", "F18", "F9"]),
        ("Tahap 2: Pemeriksaan Ringan", ["F6", "F7", "F8", "F10"]),
        ("Tahap 3: Mainboard & Power Rail", ["F11", "F12", "F13", "F14", "F15", "F16", "F17"]),
    ]

    user_facts: Dict[str, str] = {}
    for idx_grp, (grp_title, codes) in enumerate(fact_groups):
        # Buka otomatis grup yang memuat fakta aktif saat ini
        has_active = any(st.session_state.get(f"fact_{c}", UNSET_VALUE) != UNSET_VALUE for c in codes)
        with st.expander(grp_title, expanded=(idx_grp == 0 or has_active)):
            for code in codes:
                meta = FACTS[code]
                options = [UNSET_VALUE] + meta["nilai"]

                def fmt_fact_val(val: str, m=meta) -> str:
                    if val == UNSET_VALUE:
                        return "— Belum diisi —"
                    lbl_map = m["label_awam"] if is_awam else m["label_nilai"]
                    return f"{lbl_map.get(val, val)} ({val})" if not is_awam else lbl_map.get(val, val)

                prompt_text = f"{code}: {meta['deskripsi_awam'] if is_awam else meta['deskripsi']}"
                chosen_val = st.selectbox(
                    prompt_text,
                    options=options,
                    key=f"fact_{code}",
                    format_func=fmt_fact_val,
                )
                if chosen_val != UNSET_VALUE:
                    user_facts[code] = chosen_val


# ==============================================================================
# HEADER UTAMA
# ==============================================================================
st.markdown(
    """
    <div class="app-header">
        <h1>Sistem Optimasi Urutan Pemeriksaan & Diagnosis Laptop Mati Total</h1>
        <p>Salman Komputer Sukabumi &bull; Integrasi Backward Chaining &amp; Algoritma A* (24 Simpul, 51 Sisi, 18 Fakta, 18 Aturan) &bull; Kelompok 4 Kelas A — S1 Teknik Informatika UMMI</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Jalankan mesin inferensi & seluruh algoritma pencarian untuk input aktif
diag_bundle = diagnose_and_prune(hypothesis=selected_goal, facts=user_facts)
bc_res = diag_bundle["reasoning"]
prune_res = diag_bundle["pruning"]
search_res = run_all_algorithms(goal=selected_goal, blocked=prune_res["blocked_set"])

bfs_r = search_res["BFS"]
ucs_r = search_res["UCS"]
astar_r = search_res["A*"]
bc_astar_r = search_res["BC+A*"]

# ==============================================================================
# PANEL UTAMA: 3 TAB
# ==============================================================================
tab1, tab2, tab3 = st.tabs([
    "Diagnosis & Optimasi Urutan Cek",
    "Pengujian Otomatis (S1–S5 & K1–K10)",
    "Graf & Basis Pengetahuan",
])

# ------------------------------------------------------------------------------
# TAB 1: DIAGNOSIS & OPTIMASI URUTAN CEK
# ------------------------------------------------------------------------------
with tab1:
    # Hitung metrik utama
    opt_minutes = bc_astar_r["cost_minutes"] if bc_astar_r["found"] else 0
    opt_rupiah = format_rupiah(bc_astar_r["cost_rupiah"]) if bc_astar_r["found"] else "-"
    bfs_minutes = bfs_r["cost_minutes"] or 0
    saved_minutes = max(0, bfs_minutes - opt_minutes)
    saved_time_pct = (saved_minutes / bfs_minutes * 100.0) if bfs_minutes > 0 else 0.0

    ucs_exp = ucs_r["expanded"]
    bc_exp = bc_astar_r["expanded"]
    saved_nodes = max(0, ucs_exp - bc_exp)
    saved_nodes_pct = (saved_nodes / ucs_exp * 100.0) if ucs_exp > 0 else 0.0

    if bc_res["terbukti"]:
        status_text = f"Terbukti ({', '.join(bc_res['aturan_terbukti'])})"
        status_sub = f"Hipotesis {selected_goal} terverifikasi penuh"
    elif len(user_facts) == 0:
        status_text = "Belum Diisi"
        status_sub = "Isi fakta gejala di sidebar untuk verifikasi"
    else:
        status_text = "Tidak Terbukti"
        status_sub = f"Fakta belum membuktikan {selected_goal}"

    # Strip metrik ringkas (4 kolom dalam 1 panel bersih)
    st.markdown(
        f"""
        <div class="metric-strip">
            <div class="metric-cell">
                <div class="metric-label">Waktu Optimal (BC+A*)</div>
                <div class="metric-value">{opt_minutes} menit</div>
                <div class="metric-sub">Hemat {saved_minutes} mnt ({saved_time_pct:.1f}%) vs BFS</div>
            </div>
            <div class="metric-cell">
                <div class="metric-label">Estimasi Biaya Cek</div>
                <div class="metric-value">{opt_rupiah}</div>
                <div class="metric-sub">Tarif jasa Rp2.000 / menit</div>
            </div>
            <div class="metric-cell">
                <div class="metric-label">Simpul Diekspansi (BC+A*)</div>
                <div class="metric-value">{bc_exp} simpul</div>
                <div class="metric-sub">Turun {saved_nodes} simpul (-{saved_nodes_pct:.1f}%) vs UCS ({ucs_exp})</div>
            </div>
            <div class="metric-cell">
                <div class="metric-label">Status Backward Chaining</div>
                <div class="metric-value">{status_text}</div>
                <div class="metric-sub">{status_sub}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Banner Rekomendasi Perbaikan Spesifik
    goal_title = bc_res["nama_hipotesis_awam"] if is_awam else bc_res["nama_hipotesis"]
    recs = bc_res["rekomendasi_awam"] if is_awam else bc_res["rekomendasi_teknisi"]
    rec_html = "<br>".join(f"&bull; {r}" for r in recs)

    if selected_goal == "G6" and bc_res["terbukti"]:
        extra_g6 = (
            "<strong>Catatan Penghematan Biaya:</strong> Kasus short pada jalur daya B+ ini "
            "berasal dari <strong>komponen mikro (kapasitor keramik / MOSFET kecil seharga &lt; Rp20.000)</strong>. "
            "Mainboard <strong>TIDAK perlu diganti utuh</strong> sehingga pelanggan terhindar dari salah vonis penggantian mainboard."
        )
        st.markdown(
            f"""
            <div class="banner-g6-highlight">
                <div class="banner-title">Rekomendasi Perbaikan Terverifikasi — {selected_goal}: {goal_title}</div>
                <div class="banner-body">{rec_html}<br><br>{extra_g6}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif bc_res["terbukti"]:
        st.markdown(
            f"""
            <div class="banner-proved">
                <div class="banner-title">Rekomendasi Perbaikan Terverifikasi — {selected_goal}: {goal_title}</div>
                <div class="banner-body">{rec_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        g6_note = ""
        if selected_goal == "G6":
            g6_note = (
                "<br><br><strong>Informasi G6:</strong> Apabila hasil suntik tegangan mengonfirmasi short pada "
                "kapasitor/MOSFET kecil jalur B+, perbaikan cukup mengganti komponen mikro (&lt; Rp20.000) tanpa ganti mainboard."
            )
        alt_note = ""
        if bc_res["alternatif_terbukti"]:
            alt_items = ", ".join(
                f"{a['hipotesis']} ({a['nama']} — {', '.join(a['aturan'])})"
                for a in bc_res["alternatif_terbukti"]
            )
            alt_note = f"<br><br><strong>Hipotesis lain yang cocok dengan fakta saat ini:</strong> {alt_items}."
        st.markdown(
            f"""
            <div class="banner-unproved">
                <div class="banner-title">Hipotesis {selected_goal} ({goal_title}) — {status_text}</div>
                <div class="banner-body">{rec_html}{g6_note}{alt_note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Info Simpul yang Dipangkas (Pruning Backward Chaining)
    blocked_list = prune_res["blocked"]
    if blocked_list:
        chips_html = "".join(
            f'<span class="node-chip">{n}: {NODES[n]["nama_awam" if is_awam else "nama"]}</span>'
            for n in blocked_list
        )
        st.markdown(
            f"""
            <div class="pruned-box">
                <div style="font-weight:700; font-size:0.9rem; color:#1E3A8A; margin-bottom:0.35rem;">
                    Simpul Dipangkas oleh Backward Chaining ({len(blocked_list)} simpul diblokir pada BC+A*):
                </div>
                <div>{chips_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("Lihat alasan pemangkasan tiap simpul"):
            reason_rows = [
                {
                    "Simpul": n,
                    "Nama Tahap": NODES[n]["nama_awam" if is_awam else "nama"],
                    "Alasan Pemangkasan": prune_res["reasons"].get(n, "-"),
                }
                for n in blocked_list
            ]
            st.dataframe(pd.DataFrame(reason_rows), width="stretch", hide_index=True)
    else:
        st.info("Belum ada simpul yang dipangkas. Isi fakta gejala di sidebar untuk mengaktifkan pemangkasan cabang BC+A*.")

    # Tabel SOP Langkah Pemeriksaan Terurut (BC+A*)
    st.markdown("#### Urutan Pemeriksaan Optimal (SOP BC+A*)")
    if bc_astar_r["found"]:
        st.caption(
            f"Jalur optimal: **{format_path_arrow(bc_astar_r['path'])}** "
            f"({len(bc_astar_r['path']) - 1} langkah, total **{bc_astar_r['cost_minutes']} menit** / **{opt_rupiah}**)."
        )
        sop_rows = format_sop_steps(bc_astar_r["path"], mode=lang_mode)
        st.dataframe(pd.DataFrame(sop_rows), width="stretch", hide_index=True)
    else:
        st.error("Lintasan menuju hipotesis tujuan tidak ditemukan dengan kombinasi simpul terblokir saat ini.")

    # Jejak Pembuktian (Trace) Backward Chaining
    st.markdown("#### Jejak Pembuktian (Trace) Backward Chaining")
    st.caption(
        f"Mesin inferensi mengevaluasi {len(bc_res['trace'])} aturan kandidat yang menargetkan hipotesis **{selected_goal}**."
    )

    for r_trace in bc_res["trace"]:
        if r_trace["status"] == "terbukti":
            badge = "TERBUKTI"
        elif r_trace["status"] == "gugur":
            badge = "GUGUR"
        else:
            badge = "BELUM LENGKAP"

        exp_label = (
            f"{r_trace['kode']} → {r_trace['tujuan']} | Status: {badge} "
            f"({r_trace['cocok']}/{r_trace['total_premis']} premis cocok) — Sumber: {r_trace['sumber']}"
        )
        with st.expander(exp_label, expanded=(r_trace["status"] == "terbukti" or len(bc_res["trace"]) <= 3)):
            trace_df_rows = []
            for p in r_trace["premis_trace"]:
                st_label = {
                    "cocok": "Cocok",
                    "tidak_cocok": "Tidak Cocok",
                    "belum_diisi": "Belum Diisi",
                }[p["status"]]
                trace_df_rows.append({
                    "Kode Fakta": p["fakta"],
                    "Gejala / Pengukuran": p["deskripsi_awam"] if is_awam else p["deskripsi"],
                    "Nilai Diharapkan": p["nilai_diharapkan"],
                    "Nilai Masukan": p["nilai_aktual"],
                    "Status Premis": st_label,
                })
            st.dataframe(pd.DataFrame(trace_df_rows), width="stretch", hide_index=True)
            rec_rule = r_trace["rekomendasi_awam"] if is_awam else r_trace["rekomendasi"]
            st.markdown(f"**Kesimpulan aturan ({r_trace['kode']}):** {rec_rule}")

    # Tabel & Grafik Perbandingan BFS vs UCS vs A* vs BC+A*
    st.markdown("#### Perbandingan Algoritma Searching (BFS vs UCS vs A* vs BC+A*)")
    comp_rows = []
    for alg_name in ["BFS", "UCS", "A*", "BC+A*"]:
        r = search_res[alg_name]
        comp_rows.append({
            "Algoritma": alg_name,
            "Urutan Pemeriksaan (Jalur)": format_path_arrow(r["path"]),
            "Waktu (Menit)": r["cost_minutes"],
            "Estimasi Biaya": format_rupiah(r["cost_rupiah"]) if r["cost_rupiah"] is not None else "-",
            "Simpul Diekspansi": r["expanded"],
            "Status Jalur": "Optimal" if r["cost_minutes"] == opt_minutes else "Tidak Optimal (Shortcut Mahal)",
        })
    st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)

    fig_comp = build_single_comparison_figure(search_res)
    st.pyplot(fig_comp, width="stretch")
    plt.close(fig_comp)


# ------------------------------------------------------------------------------
# TAB 2: PENGUJIAN OTOMATIS (S1-S5 & K1-K10)
# ------------------------------------------------------------------------------
with tab2:
    st.markdown("#### Pengujian Otomatis Heuristik, Benchmark S1–S5, dan Uji Unit K1–K10")
    st.write(
        "Menjalankan verifikasi sifat *admissible* & *consistent* pada fungsi heuristik Tabel 7, "
        "benchmark performa 4 algoritma pada skenario S1–S5 (Tabel 12) memakai `time.perf_counter()`, "
        "serta 10 kasus uji unit Backward Chaining K1–K10 (Tabel 13)."
    )

    col_run1, col_run2, col_run3 = st.columns([1.4, 1.3, 1.8])
    with col_run1:
        runs_count = st.number_input(
            "Jumlah Eksekusi per Skenario",
            min_value=100,
            max_value=10000,
            value=DEFAULT_RUNS,
            step=500,
        )
    with col_run2:
        export_check = st.checkbox("Simpan JSON & 2 PNG ke folder proyek", value=True)
    with col_run3:
        st.markdown("<div style='height:1.65rem'></div>", unsafe_allow_html=True)
        run_btn = st.button("Jalankan Pengujian Otomatis Sekarang", type="primary", width="stretch")

    if run_btn:
        with st.spinner(f"Menjalankan verifikasi heuristik, benchmark {runs_count:,} run/skenario, dan uji unit K1–K10..."):
            st.session_state["benchmark_report"] = run_full_suite(
                runs=int(runs_count),
                export_files=export_check,
                output_dir=".",
            )

    report = st.session_state.get("benchmark_report")
    if report is None:
        st.info("Klik tombol **Jalankan Pengujian Otomatis Sekarang** untuk menjalankan pengujian 3.000 run dan melihat seluruh tabel verifikasi.")
    else:
        vh = report["verifikasi_heuristik"]
        sb = report["benchmark_searching"]
        ut = report["unit_test_reasoning"]

        # Ringkasan status pengujian
        st.markdown(
            f"""
            <div class="metric-strip">
                <div class="metric-cell">
                    <div class="metric-label">Heuristik Admissible</div>
                    <div class="metric-value">{'100% LULUS' if vh['admissible'] else 'GAGAL'}</div>
                    <div class="metric-sub">{vh['total_admissible_checks']} titik uji (24 simpul × 7 tujuan)</div>
                </div>
                <div class="metric-cell">
                    <div class="metric-label">Heuristik Consistent</div>
                    <div class="metric-value">{'100% LULUS' if vh['consistent'] else 'GAGAL'}</div>
                    <div class="metric-sub">{vh['total_consistent_checks']} uji sisi berarah relevan</div>
                </div>
                <div class="metric-cell">
                    <div class="metric-label">Kesesuaian Tabel 12</div>
                    <div class="metric-value">{'20/20 COCOK' if sb['all_match_tabel_12'] else 'CEK ULANG'}</div>
                    <div class="metric-sub">Rata-rata {sb['runs_per_scenario']:,} run/skenario</div>
                </div>
                <div class="metric-cell">
                    <div class="metric-label">Unit Test K1–K10</div>
                    <div class="metric-value">{ut['passed']}/{ut['total']} ({ut['accuracy_pct']:.0f}%)</div>
                    <div class="metric-sub">Termasuk K10 = Tidak terbukti</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 1. Verifikasi Heuristik h*(N0)
        st.markdown("##### 1. Verifikasi Heuristik h(N0, G) vs Biaya Optimal h*(N0, G) (Tabel 7)")
        h_rows = []
        for g_code, info in vh["h_star_summary"].items():
            h_rows.append({
                "Tujuan": f"{g_code} — {NODES[g_code]['nama']}",
                "h(N0, G) [Tabel 7]": info["h_N0"],
                "h*(N0, G) Terhitung": info["h_star_N0"],
                "h*(N0, G) Referensi": info["ref_h_star_N0"],
                "Admissible (h ≤ h*)": "Ya" if info["h_N0"] <= info["h_star_N0"] else "Tidak",
                "Cocok Referensi": "Ya" if info["match_ref"] else "Tidak",
            })
        st.dataframe(pd.DataFrame(h_rows), width="stretch", hide_index=True)

        # 2. Tabel Benchmark S1-S5 (Tabel 12)
        st.markdown("##### 2. Perbandingan Kinerja Algoritma Searching S1–S5 (Tabel 12)")
        sb_df = pd.DataFrame([
            {
                "Skenario": r["skenario"],
                "Tujuan": r["tujuan"],
                "Algoritma": r["algoritma"],
                "Urutan Pemeriksaan (Jalur)": r["jalur_str"],
                "Path Cost": r["path_cost_str"],
                "Simpul": r["simpul_diekspansi"],
                "Waktu (ms)": f"{r['waktu_ms']:.4f}",
                "Cocok Tabel 12": "Ya" if r["sesuai_tabel_12"] else "Tidak",
            }
            for r in sb["results"]
        ])
        st.dataframe(sb_df, width="stretch", hide_index=True)

        fig_bench = build_benchmark_figures(sb["results"])
        st.pyplot(fig_bench, width="stretch")
        plt.close(fig_bench)

        # 3. Tabel Uji Unit K1-K10 (Tabel 13)
        st.markdown("##### 3. Hasil Pengujian Reasoning Backward Chaining K1–K10 (Tabel 13)")
        ut_df = pd.DataFrame([
            {
                "Kasus": r["kasus"],
                "Hipotesis": r["hipotesis"],
                "Fakta Masukan": r["fakta_masukan"],
                "Hasil Sistem": r["hasil_sistem"],
                "Diharapkan": r["diharapkan"],
                "Sesuai": "Ya" if r["sesuai"] else "Tidak",
            }
            for r in ut["results"]
        ])
        st.dataframe(ut_df, width="stretch", hide_index=True)

        # Informasi file ekspor & tombol unduh JSON
        if report.get("exported_files"):
            exported_names = ", ".join(os.path.basename(p) for p in report["exported_files"].values())
            st.success(f"File luaran berhasil diekspor ke folder proyek: {exported_names}")

        st.download_button(
            label="Unduh hasil_benchmark.json",
            data=json.dumps(report, ensure_ascii=False, indent=2),
            file_name="hasil_benchmark.json",
            mime="application/json",
        )


# ------------------------------------------------------------------------------
# TAB 3: GRAF & BASIS PENGETAHUAN
# ------------------------------------------------------------------------------
with tab3:
    st.markdown("#### Representasi Graf Ruang Keadaan & Basis Pengetahuan")
    st.caption(
        f"Data identik dengan Laporan Project Akhir: **{len(NODES)} simpul** (Tabel 5), "
        f"**{len(EDGES)} sisi berarah berbobot** (Tabel 6), **matriks heuristik h(n, G)** (Tabel 7), "
        f"**{len(FACTS)} fakta** (Tabel 8), dan **{len(RULES)} aturan produksi** (Tabel 9)."
    )

    # 1. Tabel 24 Simpul (Tabel 5)
    st.markdown("##### 1. Daftar 24 Simpul Graf Ruang Keadaan (Tabel 5)")
    kelompok_opts = ["Semua"] + sorted({n["kelompok"] for n in NODES.values()})
    pilih_kel = st.selectbox("Filter Kelompok Simpul", options=kelompok_opts, key="filter_kelompok")
    nodes_rows = [
        {
            "Kode": n["kode"],
            "Nama Tahap / Status Pemeriksaan": n["nama_awam"] if is_awam else n["nama"],
            "Kelompok": n["kelompok"],
            "Level": n["level"],
        }
        for n in NODES.values()
        if pilih_kel == "Semua" or n["kelompok"] == pilih_kel
    ]
    st.dataframe(pd.DataFrame(nodes_rows), width="stretch", hide_index=True)

    # 2. Tabel 51 Sisi (Tabel 6)
    st.markdown("##### 2. Daftar 51 Sisi Berarah & Bobot Pemeriksaan (Tabel 6)")
    col_e1, col_e2 = st.columns([1.2, 2])
    with col_e1:
        filter_shortcut = st.checkbox("Tampilkan hanya sisi Shortcut mahal", value=False)
    with col_e2:
        filter_from = st.selectbox("Filter Simpul Asal", options=["Semua"] + list(NODES.keys()), key="filter_edge_from")

    edges_rows = []
    for e in EDGES:
        if filter_shortcut and "shortcut" not in e["tindakan"].lower():
            continue
        if filter_from != "Semua" and e["dari"] != filter_from:
            continue
        edges_rows.append({
            "No": e["no"],
            "Dari": e["dari"],
            "Ke": e["ke"],
            "Menit": e["menit"],
            "Ekuivalen": format_rupiah(e["menit"] * COST_PER_MINUTE),
            "Tindakan Pemeriksaan / Keterangan": e["tindakan_awam"] if is_awam else e["tindakan"],
        })
    st.dataframe(pd.DataFrame(edges_rows), width="stretch", hide_index=True)

    # 3. Tabel 18 Aturan Produksi (Tabel 9)
    st.markdown("##### 3. Basis Pengetahuan: 18 Aturan Produksi R1–R18 (Tabel 9)")
    filter_rule_goal = st.selectbox("Filter Hipotesis Tujuan Aturan", options=["Semua"] + GOAL_NODES, key="filter_rule_goal")
    rules_rows = []
    for r in RULES:
        if filter_rule_goal != "Semua" and r["tujuan"] != filter_rule_goal:
            continue
        premis_str = " DAN ".join(f"{k}={v}" for k, v in r["premis"].items())
        rules_rows.append({
            "Kode": r["kode"],
            "JIKA (Premis Fakta)": premis_str,
            "MAKA (Hipotesis)": r["tujuan"],
            "Rekomendasi Perbaikan": r["rekomendasi_awam"] if is_awam else r["rekomendasi"],
            "Sumber": r["sumber"],
        })
    st.dataframe(pd.DataFrame(rules_rows), width="stretch", hide_index=True)

    # 4. Expander opsional: Tabel 7 (Heuristik) & Tabel 8 (18 Fakta)
    with st.expander("Lihat Matriks Heuristik h(n, G) (Tabel 7) & Daftar 18 Fakta (Tabel 8)"):
        st.markdown("**Tabel 7 — Nilai Heuristik h(n, G) (menit):**")
        h_table = []
        for n_code in [f"N{i}" for i in range(17)]:
            row = {"Simpul": n_code}
            for g_code in GOAL_NODES:
                row[g_code] = HEURISTICS[n_code][g_code]
            h_table.append(row)
        st.dataframe(pd.DataFrame(h_table), width="stretch", hide_index=True)

        st.markdown("**Tabel 8 — Daftar 18 Fakta Gejala & Hasil Pengukuran (F1–F18):**")
        f_table = [
            {
                "Kode": f["kode"],
                "Deskripsi Fakta": f["deskripsi_awam"] if is_awam else f["deskripsi"],
                "Nilai yang Mungkin": " / ".join(f["nilai"]),
                "Kategori": f["kategori"],
            }
            for f in FACTS.values()
        ]
        st.dataframe(pd.DataFrame(f_table), width="stretch", hide_index=True)
