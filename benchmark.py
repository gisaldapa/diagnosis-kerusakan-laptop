"""
benchmark.py
Skrip pengujian CLI untuk:
1. Verifikasi otomatis fungsi heuristik h(n, G) (admissible & consistent 100%).
2. Benchmark performa algoritma BFS, UCS, A*, dan BC+A* pada skenario S1-S5
   menggunakan time.perf_counter() dengan rata-rata 3.000 eksekusi per skenario.
3. Uji unit mesin inferensi Backward Chaining pada kasus K1-K10 (Tabel 13).
4. Ekspor hasil lengkap ke `hasil_benchmark.json`.
5. Ekspor 2 grafik Matplotlib PNG:
   - `grafik_perbandingan_waktu.png` (biaya waktu pemeriksaan dalam menit)
   - `grafik_perbandingan_simpul.png` (jumlah simpul diekspansi)
"""

import json
import os
import time
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from data_model import (
    EDGES,
    FACTS,
    NODES,
    RULES,
    SCENARIOS,
    UNIT_TESTS,
    format_rupiah,
)
from reasoning import backward_chaining, prune_nodes
from searching import (
    astar,
    bc_astar,
    bfs,
    format_path_arrow,
    ucs,
    verify_heuristics,
)

DEFAULT_RUNS: int = 3000
OUTPUT_JSON: str = "hasil_benchmark.json"
CHART_TIME_PNG: str = "grafik_perbandingan_waktu.png"
CHART_NODES_PNG: str = "grafik_perbandingan_simpul.png"


def benchmark_single_algorithm(func, runs: int = DEFAULT_RUNS) -> Dict[str, Any]:
    """Menjalankan fungsi pencarian sebanyak `runs` kali dan mengukur rata-rata waktu (ms)."""
    # Warmup 1 kali agar cache/lookup stabil
    result = func()
    start_t = time.perf_counter()
    for _ in range(runs):
        result = func()
    elapsed_sec = time.perf_counter() - start_t
    avg_ms = (elapsed_sec / runs) * 1000.0
    result = dict(result)
    result["avg_time_ms"] = round(avg_ms, 4)
    result["runs"] = runs
    return result


def run_searching_benchmark(runs: int = DEFAULT_RUNS) -> Dict[str, Any]:
    """Menjalankan benchmark 4 algoritma pada seluruh skenario S1-S5 (Tabel 10 & 12)."""
    rows: List[Dict[str, Any]] = []
    all_match_report = True

    for sc in SCENARIOS:
        kode = sc["kode"]
        start = sc["awal"]
        goal = sc["tujuan"]
        fakta = sc["fakta"]

        pruning_info = prune_nodes(hypothesis=goal, facts=fakta)
        blocked_set = pruning_info["blocked_set"]
        blocked_match = blocked_set == sc["expected_blocked"]
        if not blocked_match:
            all_match_report = False

        algo_runners = [
            ("BFS", lambda s=start, g=goal: bfs(start=s, goal=g)),
            ("UCS", lambda s=start, g=goal: ucs(start=s, goal=g)),
            ("A*", lambda s=start, g=goal: astar(start=s, goal=g)),
            ("BC+A*", lambda s=start, g=goal, b=blocked_set: bc_astar(start=s, goal=g, blocked=b)),
        ]

        scenario_results: Dict[str, Any] = {}
        for algo_name, runner in algo_runners:
            res = benchmark_single_algorithm(runner, runs=runs)
            ref = sc["referensi"][algo_name]
            match_path = res["path"] == ref["path"]
            match_cost = res["cost_minutes"] == ref["cost"]
            match_expanded = res["expanded"] == ref["expanded"]
            match_all = match_path and match_cost and match_expanded
            if not match_all:
                all_match_report = False

            entry = {
                "skenario": kode,
                "tujuan": goal,
                "algoritma": algo_name,
                "jalur": res["path"],
                "jalur_str": format_path_arrow(res["path"]),
                "path_cost_menit": res["cost_minutes"],
                "path_cost_rupiah": res["cost_rupiah"],
                "path_cost_str": f"{res['cost_minutes']} mnt ({format_rupiah(res['cost_rupiah'])})",
                "simpul_diekspansi": res["expanded"],
                "waktu_ms": res["avg_time_ms"],
                "blocked": pruning_info["blocked"] if algo_name == "BC+A*" else [],
                "sesuai_tabel_12": match_all,
                "referensi_cost": ref["cost"],
                "referensi_simpul": ref["expanded"],
            }
            rows.append(entry)
            scenario_results[algo_name] = entry

        # Hitung persentase penghematan untuk ringkasan
        bfs_cost = scenario_results["BFS"]["path_cost_menit"]
        opt_cost = scenario_results["BC+A*"]["path_cost_menit"]
        ucs_exp = scenario_results["UCS"]["simpul_diekspansi"]
        bc_exp = scenario_results["BC+A*"]["simpul_diekspansi"]
        hemat_waktu_pct = round(((bfs_cost - opt_cost) / bfs_cost) * 100.0, 1) if bfs_cost else 0.0
        hemat_simpul_pct = round(((ucs_exp - bc_exp) / ucs_exp) * 100.0, 1) if ucs_exp else 0.0

        scenario_results["BC+A*"]["hemat_waktu_vs_bfs_pct"] = hemat_waktu_pct
        scenario_results["BC+A*"]["hemat_simpul_vs_ucs_pct"] = hemat_simpul_pct
        scenario_results["BC+A*"]["blocked_sesuai_tabel_10"] = blocked_match

    return {
        "runs_per_scenario": runs,
        "all_match_tabel_12": all_match_report,
        "results": rows,
    }


def run_unit_tests() -> Dict[str, Any]:
    """Menjalankan 10 kasus uji unit Backward Chaining (K1-K10, Tabel 13)."""
    test_rows: List[Dict[str, Any]] = []
    passed = 0

    for tc in UNIT_TESTS:
        bc = backward_chaining(hypothesis=tc["hipotesis"], facts=tc["fakta"])
        ok_proved = bc["terbukti"] == tc["diharapkan_terbukti"]
        ok_rules = bc["aturan_terbukti"] == tc["diharapkan_aturan"]
        sesuai = ok_proved and ok_rules
        if sesuai:
            passed += 1

        fakta_str = ", ".join(f"{k}={v}" for k, v in tc["fakta"].items())
        test_rows.append({
            "kasus": tc["kasus"],
            "hipotesis": tc["hipotesis"],
            "fakta_masukan": fakta_str,
            "hasil_sistem": bc["hasil_label"],
            "diharapkan": tc["diharapkan_label"],
            "aturan_terbukti": bc["aturan_terbukti"],
            "diharapkan_aturan": tc["diharapkan_aturan"],
            "sesuai": sesuai,
        })

    return {
        "total": len(UNIT_TESTS),
        "passed": passed,
        "accuracy_pct": round((passed / len(UNIT_TESTS)) * 100.0, 1),
        "all_passed": passed == len(UNIT_TESTS),
        "results": test_rows,
    }


def generate_benchmark_charts(
    benchmark_results: List[Dict[str, Any]],
    output_dir: str = ".",
) -> Dict[str, str]:
    """
    Menghasilkan 2 grafik batang Matplotlib PNG berkualitas tinggi dengan palet
    putih dan biru solid:
    1. Perbandingan biaya waktu pemeriksaan (menit) BFS vs UCS vs A* vs BC+A*.
    2. Perbandingan jumlah simpul diekspansi BFS vs UCS vs A* vs BC+A*.
    """
    scenarios_order = [sc["kode"] for sc in SCENARIOS]
    scenario_labels = [f"{sc['kode']}\n({sc['tujuan']})" for sc in SCENARIOS]
    algos = ["BFS", "UCS", "A*", "BC+A*"]

    # Palet biru solid & netral bersih (tanpa warna neon/berlebihan)
    colors = {
        "BFS": "#94A3B8",    # Slate abu-abu (baseline tidak optimal)
        "UCS": "#60A5FA",    # Biru terang solid
        "A*": "#2563EB",     # Biru primer solid
        "BC+A*": "#1E3A8A",  # Biru navy solid (metode usulan)
    }

    lookup = {(r["skenario"], r["algoritma"]): r for r in benchmark_results}
    x = np.arange(len(scenarios_order))
    width = 0.19

    # ------------------------------------------------------------------
    # Grafik 1: Perbandingan Biaya Waktu Pemeriksaan (Menit)
    # ------------------------------------------------------------------
    fig1, ax1 = plt.subplots(figsize=(10, 5.4), dpi=180)
    fig1.patch.set_facecolor("#FFFFFF")
    ax1.set_facecolor("#FFFFFF")

    for i, alg in enumerate(algos):
        vals = [lookup[(sc, alg)]["path_cost_menit"] for sc in scenarios_order]
        offset = (i - 1.5) * width
        bars = ax1.bar(x + offset, vals, width, label=alg, color=colors[alg], edgecolor="#FFFFFF", linewidth=0.6)
        for bar, val in zip(bars, vals):
            ax1.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() + 1.1,
                f"{val}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold" if alg == "BC+A*" else "normal",
                color="#0F172A",
            )

    ax1.set_title(
        "Perbandingan Biaya Waktu Pemeriksaan (Menit): BFS vs UCS vs A* vs BC+A*",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        pad=14,
    )
    ax1.set_ylabel("Waktu Pemeriksaan (Menit) — Rp2.000/menit", fontsize=10, color="#334155")
    ax1.set_xlabel("Skenario Pengujian (Hipotesis Tujuan)", fontsize=10, color="#334155")
    ax1.set_xticks(x)
    ax1.set_xticklabels(scenario_labels, fontsize=9.5, color="#0F172A")
    ax1.set_ylim(0, 88)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color("#CBD5E1")
    ax1.spines["bottom"].set_color("#CBD5E1")
    ax1.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", loc="upper left", ncol=4)
    fig1.tight_layout()

    time_path = os.path.join(output_dir, CHART_TIME_PNG)
    fig1.savefig(time_path, dpi=180, facecolor="#FFFFFF")
    plt.close(fig1)

    # ------------------------------------------------------------------
    # Grafik 2: Perbandingan Jumlah Simpul Diekspansi
    # ------------------------------------------------------------------
    fig2, ax2 = plt.subplots(figsize=(10, 5.4), dpi=180)
    fig2.patch.set_facecolor("#FFFFFF")
    ax2.set_facecolor("#FFFFFF")

    for i, alg in enumerate(algos):
        vals = [lookup[(sc, alg)]["simpul_diekspansi"] for sc in scenarios_order]
        offset = (i - 1.5) * width
        bars = ax2.bar(x + offset, vals, width, label=alg, color=colors[alg], edgecolor="#FFFFFF", linewidth=0.6)
        for bar, val in zip(bars, vals):
            ax2.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() + 0.4,
                f"{val}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold" if alg == "BC+A*" else "normal",
                color="#0F172A",
            )

    ax2.set_title(
        "Perbandingan Jumlah Simpul Diekspansi: BFS vs UCS vs A* vs BC+A*",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        pad=14,
    )
    ax2.set_ylabel("Jumlah Simpul Diekspansi (dari 24 Simpul)", fontsize=10, color="#334155")
    ax2.set_xlabel("Skenario Pengujian (Hipotesis Tujuan)", fontsize=10, color="#334155")
    ax2.set_xticks(x)
    ax2.set_xticklabels(scenario_labels, fontsize=9.5, color="#0F172A")
    ax2.set_ylim(0, 29)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("#CBD5E1")
    ax2.spines["bottom"].set_color("#CBD5E1")
    ax2.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", loc="upper left", ncol=4)
    fig2.tight_layout()

    nodes_path = os.path.join(output_dir, CHART_NODES_PNG)
    fig2.savefig(nodes_path, dpi=180, facecolor="#FFFFFF")
    plt.close(fig2)

    return {
        "chart_time_png": time_path,
        "chart_nodes_png": nodes_path,
    }


def run_full_suite(
    runs: int = DEFAULT_RUNS,
    export_files: bool = True,
    output_dir: str = ".",
) -> Dict[str, Any]:
    """Menjalankan seluruh rangkaian pengujian (heuristik, S1-S5, K1-K10) dan ekspor."""
    heuristic_report = verify_heuristics()
    search_report = run_searching_benchmark(runs=runs)
    unit_report = run_unit_tests()

    payload = {
        "metadata": {
            "judul": "Optimasi Urutan Pemeriksaan dan Diagnosis Kerusakan Laptop Mati Total pada Salman Komputer Menggunakan Metode Backward Chaining dan Algoritma A*",
            "kelompok": "Kelompok 4, Kelas A, S1 Teknik Informatika UMMI",
            "jumlah_simpul": len(NODES),
            "jumlah_sisi": len(EDGES),
            "jumlah_fakta": len(FACTS),
            "jumlah_aturan": len(RULES),
            "runs_per_scenario": runs,
        },
        "verifikasi_heuristik": heuristic_report,
        "benchmark_searching": search_report,
        "unit_test_reasoning": unit_report,
    }

    exported: Dict[str, str] = {}
    if export_files:
        json_path = os.path.join(output_dir, OUTPUT_JSON)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        charts = generate_benchmark_charts(search_report["results"], output_dir=output_dir)
        exported = {"json": json_path, **charts}

    payload["exported_files"] = exported
    return payload


def print_cli_report(report: Dict[str, Any]) -> None:
    """Mencetak laporan ringkas hasil pengujian CLI ke terminal."""
    meta = report["metadata"]
    vh = report["verifikasi_heuristik"]
    sb = report["benchmark_searching"]
    ut = report["unit_test_reasoning"]

    print("=" * 84)
    print("PENGUJIAN SISTEM DIAGNOSIS LAPTOP MATI TOTAL — SALMAN KOMPUTER (BC + A*)")
    print("=" * 84)
    print(
        f"Model Data : {meta['jumlah_simpul']} simpul | {meta['jumlah_sisi']} sisi | "
        f"{meta['jumlah_fakta']} fakta | {meta['jumlah_aturan']} aturan"
    )
    print(f"Benchmark  : rata-rata {meta['runs_per_scenario']:,} eksekusi per skenario (time.perf_counter)")
    print("-" * 84)

    # 1. Verifikasi Heuristik
    print("\n[1] VERIFIKASI FUNGSI HEURISTIK h(n, G) — TABEL 7")
    print(f"  - Admissible ({vh['total_admissible_checks']} uji) : {'LULUS (100%)' if vh['admissible'] else 'GAGAL'}")
    print(f"  - Consistent ({vh['total_consistent_checks']} uji) : {'LULUS (100%)' if vh['consistent'] else 'GAGAL'}")
    print(f"  - Kesesuaian h*(N0, G)    : {'COCOK (7/7)' if vh['all_h_star_match'] else 'TIDAK COCOK'}")
    h_line = "  - h*(N0) : " + ", ".join(
        f"{g}={v['h_star_N0']}" for g, v in vh["h_star_summary"].items()
    )
    print(h_line)

    # 2. Benchmark Searching (Tabel 12)
    print("\n[2] PERBANDINGAN KINERJA ALGORITMA SEARCHING (S1–S5) — TABEL 12")
    header = f"  {'Sken':<5} {'Algo':<6} {'Jalur Pemeriksaan':<36} {'Biaya':<18} {'Simpul':>6} {'Waktu(ms)':>10} {'Cocok':>6}"
    print(header)
    print("  " + "-" * 91)
    for r in sb["results"]:
        ok_str = "YA" if r["sesuai_tabel_12"] else "TIDAK"
        print(
            f"  {r['skenario']:<5} {r['algoritma']:<6} {r['jalur_str']:<36} "
            f"{r['path_cost_str']:<18} {r['simpul_diekspansi']:>6} {r['waktu_ms']:>10.4f} {ok_str:>6}"
        )
    print(f"  Status Kesesuaian Tabel 12 : {'100% COCOK (20/20)' if sb['all_match_tabel_12'] else 'ADA PERBEDAAN'}")

    # 3. Unit Test Reasoning (Tabel 13)
    print("\n[3] UJI UNIT BACKWARD CHAINING (K1–K10) — TABEL 13")
    u_header = f"  {'Kasus':<6} {'Hip.':<5} {'Hasil Sistem':<16} {'Diharapkan':<16} {'Sesuai':>6}"
    print(u_header)
    print("  " + "-" * 55)
    for row in ut["results"]:
        print(
            f"  {row['kasus']:<6} {row['hipotesis']:<5} {row['hasil_sistem']:<16} "
            f"{row['diharapkan']:<16} {'Ya' if row['sesuai'] else 'Tidak':>6}"
        )
    print(f"  Akurasi Unit Test K1–K10   : {ut['passed']}/{ut['total']} ({ut['accuracy_pct']}%)")

    # 4. File Ekspor
    if report.get("exported_files"):
        print("\n[4] FILE LUARAN YANG DIHASILKAN")
        for label, fpath in report["exported_files"].items():
            print(f"  - {label:<16}: {os.path.abspath(fpath)}")

    print("=" * 84)


def main() -> None:
    report = run_full_suite(runs=DEFAULT_RUNS, export_files=True, output_dir=".")
    print_cli_report(report)

    # Pastikan exit code non-zero jika ada kegagalan verifikasi
    if not (
        report["verifikasi_heuristik"]["passed"]
        and report["benchmark_searching"]["all_match_tabel_12"]
        and report["unit_test_reasoning"]["all_passed"]
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
