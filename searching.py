"""
searching.py
Implementasi algoritma pencarian ruang keadaan untuk optimasi urutan
pemeriksaan laptop mati total:
- BFS (Breadth-First Search) menggunakan collections.deque()
- UCS (Uniform Cost Search) menggunakan heapq (h(n) = 0)
- A* (A-Star Search) menggunakan heapq dengan f(n) = g(n) + h(n) dan tie-breaker h(n)
- BC+A* (Backward Chaining + A*) menggunakan fungsi A* dengan parameter blocked
- Verifikasi otomatis sifat admissible dan consistent pada fungsi heuristik h(n, G)
- Helper pemformatan SOP langkah pemeriksaan terurut
"""

from collections import deque
import heapq
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from data_model import (
    COST_PER_MINUTE,
    EDGE_LOOKUP,
    EDGES,
    GOAL_NODES,
    GRAPH,
    H_STAR_N0_REFERENCE,
    HEURISTICS,
    NODES,
    START_NODE,
    format_rupiah,
    minutes_to_rupiah,
)


def bfs(
    start: str = START_NODE,
    goal: str = "G6",
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    blocked: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """
    Breadth-First Search (BFS) menggunakan antrean FIFO collections.deque().
    Mengabaikan bobot sisi sehingga mencari jumlah langkah (hop) tersedikit.
    """
    blocked_set: Set[str] = set(blocked) if blocked else set()
    blocked_set.discard(start)
    blocked_set.discard(goal)

    queue: deque = deque([(start, [start], 0)])
    visited: Set[str] = {start}
    expanded: int = 0

    while queue:
        node, path, cost = queue.popleft()
        expanded += 1

        if node == goal:
            return {
                "algorithm": "BFS",
                "found": True,
                "path": path,
                "cost_minutes": cost,
                "cost_rupiah": minutes_to_rupiah(cost),
                "expanded": expanded,
                "blocked": sorted(blocked_set),
            }

        for neighbor, weight, _ in graph.get(node, []):
            if neighbor in blocked_set:
                continue
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor], cost + weight))

    return {
        "algorithm": "BFS",
        "found": False,
        "path": [],
        "cost_minutes": None,
        "cost_rupiah": None,
        "expanded": expanded,
        "blocked": sorted(blocked_set),
    }


def astar(
    start: str = START_NODE,
    goal: str = "G6",
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    heuristics: Optional[Dict[str, Dict[str, int]]] = HEURISTICS,
    blocked: Optional[Iterable[str]] = None,
    algorithm_name: str = "A*",
) -> Dict[str, Any]:
    """
    Algoritma A* menggunakan antrean prioritas heapq dengan evaluasi
    f(n) = g(n) + h(n) dan tie-breaker nilai heuristik h(n) terkecil.
    - Jika heuristics=None, berfungsi identik sebagai UCS (h(n) = 0).
    - Parameter blocked memangkas simpul hasil inferensi Backward Chaining (BC+A*).
    """
    blocked_set: Set[str] = set(blocked) if blocked else set()
    blocked_set.discard(start)
    blocked_set.discard(goal)

    def get_h(n: str) -> int:
        if heuristics is None:
            return 0
        return heuristics.get(n, {}).get(goal, 0)

    h0 = get_h(start)
    # Kunci prioritas: (f(n), h(n), node, g(n), path)
    pq: List[Tuple[int, int, str, int, List[str]]] = [(h0, h0, start, 0, [start])]
    best_g: Dict[str, int] = {start: 0}
    expanded: int = 0

    while pq:
        f_val, h_val, node, g_val, path = heapq.heappop(pq)

        if g_val > best_g.get(node, float("inf")):
            continue
        expanded += 1

        if node == goal:
            return {
                "algorithm": algorithm_name,
                "found": True,
                "path": path,
                "cost_minutes": g_val,
                "cost_rupiah": minutes_to_rupiah(g_val),
                "expanded": expanded,
                "blocked": sorted(blocked_set),
            }

        for neighbor, weight, _ in graph.get(node, []):
            if neighbor in blocked_set:
                continue
            new_g = g_val + weight
            if new_g < best_g.get(neighbor, float("inf")):
                best_g[neighbor] = new_g
                h_n = get_h(neighbor)
                f_n = new_g + h_n
                heapq.heappush(pq, (f_n, h_n, neighbor, new_g, path + [neighbor]))

    return {
        "algorithm": algorithm_name,
        "found": False,
        "path": [],
        "cost_minutes": None,
        "cost_rupiah": None,
        "expanded": expanded,
        "blocked": sorted(blocked_set),
    }


def ucs(
    start: str = START_NODE,
    goal: str = "G6",
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    blocked: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """
    Uniform Cost Search (UCS) menggunakan heapq dengan h(n) = 0 tanpa pemangkasan
    heuristik.
    """
    return astar(
        start=start,
        goal=goal,
        graph=graph,
        heuristics=None,
        blocked=blocked,
        algorithm_name="UCS",
    )


def bc_astar(
    start: str = START_NODE,
    goal: str = "G6",
    blocked: Optional[Iterable[str]] = None,
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    heuristics: Dict[str, Dict[str, int]] = HEURISTICS,
) -> Dict[str, Any]:
    """
    Integrasi Backward Chaining + A* (BC+A*) menggunakan fungsi astar() yang sama
    dengan parameter blocked berisi simpul yang dipangkas oleh mesin inferensi BC.
    """
    return astar(
        start=start,
        goal=goal,
        graph=graph,
        heuristics=heuristics,
        blocked=blocked,
        algorithm_name="BC+A*",
    )


def run_all_algorithms(
    goal: str,
    blocked: Optional[Iterable[str]] = None,
    start: str = START_NODE,
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    heuristics: Dict[str, Dict[str, int]] = HEURISTICS,
) -> Dict[str, Dict[str, Any]]:
    """Menjalankan keempat algoritma (BFS, UCS, A*, BC+A*) untuk satu tujuan."""
    return {
        "BFS": bfs(start=start, goal=goal, graph=graph),
        "UCS": ucs(start=start, goal=goal, graph=graph),
        "A*": astar(start=start, goal=goal, graph=graph, heuristics=heuristics),
        "BC+A*": bc_astar(
            start=start,
            goal=goal,
            blocked=blocked,
            graph=graph,
            heuristics=heuristics,
        ),
    }


def compute_true_distances(
    goal: str,
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
) -> Dict[str, float]:
    """
    Menghitung biaya optimal sebenarnya h*(n, goal) untuk setiap simpul n
    menggunakan reverse Dijkstra dari simpul tujuan.
    """
    rev_graph: Dict[str, List[Tuple[str, int]]] = {n: [] for n in graph}
    for u, neighbors in graph.items():
        for v, w, _ in neighbors:
            rev_graph.setdefault(v, []).append((u, w))

    dist: Dict[str, float] = {n: float("inf") for n in graph}
    dist[goal] = 0
    pq: List[Tuple[float, str]] = [(0, goal)]

    while pq:
        d, node = heapq.heappop(pq)
        if d > dist[node]:
            continue
        for prev_node, w in rev_graph.get(node, []):
            nd = d + w
            if nd < dist[prev_node]:
                dist[prev_node] = nd
                heapq.heappush(pq, (nd, prev_node))

    return dist


def verify_heuristics(
    graph: Dict[str, List[Tuple[str, int, str]]] = GRAPH,
    heuristics: Dict[str, Dict[str, int]] = HEURISTICS,
    goals: List[str] = GOAL_NODES,
) -> Dict[str, Any]:
    """
    Verifikasi otomatis fungsi heuristik h(n, G) untuk seluruh 24 simpul dan
    7 tujuan G1-G7:
    1. Admissible: 0 <= h(n, G) <= h*(n, G) untuk seluruh simpul n dan h(G, G) = 0.
    2. Consistent: h(u, G) <= c(u, v) + h(v, G) untuk setiap sisi berarah (u, v)
       pada lintasan yang dapat mencapai tujuan G (v dapat menjangkau G).
    3. Kesesuaian h*(N0, G) terhadap referensi Tabel 7.
    """
    admissible_violations: List[Dict[str, Any]] = []
    consistent_violations: List[Dict[str, Any]] = []
    h_star_summary: Dict[str, Dict[str, Any]] = {}
    total_admissible_checks = 0
    total_consistent_checks = 0

    for goal in goals:
        true_dist = compute_true_distances(goal, graph)

        # Cek h*(N0, goal) vs referensi Tabel 7
        actual_n0 = int(true_dist[START_NODE]) if true_dist[START_NODE] != float("inf") else None
        ref_n0 = H_STAR_N0_REFERENCE.get(goal)
        h_star_summary[goal] = {
            "h_N0": heuristics[START_NODE][goal],
            "h_star_N0": actual_n0,
            "ref_h_star_N0": ref_n0,
            "match_ref": actual_n0 == ref_n0,
        }

        # 1. Uji Admissibility untuk seluruh simpul
        for node in graph:
            h_val = heuristics.get(node, {}).get(goal, 0)
            h_star = true_dist[node]
            total_admissible_checks += 1
            if h_val < 0 or h_val > h_star:
                admissible_violations.append({
                    "goal": goal,
                    "node": node,
                    "h": h_val,
                    "h_star": h_star,
                })
            if node == goal and h_val != 0:
                admissible_violations.append({
                    "goal": goal,
                    "node": node,
                    "h": h_val,
                    "h_star": 0,
                    "reason": "h(G, G) harus 0",
                })

        # 2. Uji Consistency untuk sisi berarah (u, v) yang relevan menuju goal
        # Catatan: pada Tabel 7, simpul buntu yang tidak bisa mencapai goal diberi h=0
        # (bermakna tidak terdefinisi / h*=inf); evaluasi ketidaksamaan segitiga
        # dilakukan pada sisi (u, v) dengan v yang dapat menjangkau goal (h*(v) < inf).
        for edge in EDGES:
            u = edge["dari"]
            v = edge["ke"]
            c = edge["menit"]
            if true_dist[v] == float("inf"):
                continue
            h_u = heuristics.get(u, {}).get(goal, 0)
            h_v = heuristics.get(v, {}).get(goal, 0)
            total_consistent_checks += 1
            if h_u > c + h_v:
                consistent_violations.append({
                    "goal": goal,
                    "u": u,
                    "v": v,
                    "c": c,
                    "h_u": h_u,
                    "h_v": h_v,
                })

    all_h_star_match = all(item["match_ref"] for item in h_star_summary.values())

    return {
        "admissible": len(admissible_violations) == 0,
        "consistent": len(consistent_violations) == 0,
        "all_h_star_match": all_h_star_match,
        "passed": (
            len(admissible_violations) == 0
            and len(consistent_violations) == 0
            and all_h_star_match
        ),
        "total_admissible_checks": total_admissible_checks,
        "total_consistent_checks": total_consistent_checks,
        "admissible_violations": admissible_violations,
        "consistent_violations": consistent_violations,
        "h_star_summary": h_star_summary,
    }


def format_path_arrow(path: List[str]) -> str:
    """Memformat daftar simpul menjadi string berpanah (contoh: N0→N3→N4→G2)."""
    return "→".join(path) if path else "-"


def format_sop_steps(
    path: List[str],
    mode: str = "teknisi",
) -> List[Dict[str, Any]]:
    """
    Mengubah lintasan simpul hasil pencarian menjadi daftar langkah SOP pemeriksaan
    terurut lengkap dengan durasi per langkah, akumulasi waktu, dan estimasi biaya.
    """
    if not path or len(path) < 2:
        return []

    steps: List[Dict[str, Any]] = []
    cumulative_minutes = 0
    is_awam = mode.lower().startswith("awam") or mode.lower() == "pengguna awam"

    for idx in range(len(path) - 1):
        u = path[idx]
        v = path[idx + 1]
        edge = EDGE_LOOKUP.get((u, v), {})
        menit = int(edge.get("menit", 0))
        cumulative_minutes += menit

        node_to = NODES.get(v, {})
        tahap = node_to.get("nama_awam" if is_awam else "nama", v)
        tindakan = edge.get("tindakan_awam" if is_awam else "tindakan", "-")

        steps.append({
            "Langkah": idx + 1,
            "Transisi": f"{u} → {v}",
            "Tahap Pemeriksaan": tahap,
            "Tindakan": tindakan,
            "Kelompok": node_to.get("kelompok", "-"),
            "Durasi (mnt)": menit,
            "Kumulatif (mnt)": cumulative_minutes,
            "Biaya Langkah": format_rupiah(menit * COST_PER_MINUTE),
            "Biaya Kumulatif": format_rupiah(cumulative_minutes * COST_PER_MINUTE),
        })

    return steps
