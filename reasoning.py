"""
reasoning.py
Mesin inferensi Backward Chaining (goal-driven) untuk verifikasi hipotesis
kerusakan laptop mati total (G1-G7) berbasis 18 fakta (F1-F18) dan 18 aturan
produksi (R1-R18), lengkap dengan jejak pembuktian (trace) per premis serta
fungsi pemangkasan simpul (pruning) untuk integrasi BC+A*.
"""

from typing import Any, Dict, List, Set

from data_model import (
    FACTS,
    GOAL_NODES,
    GOAL_RECOMMENDATIONS,
    NODES,
    RULES,
    START_NODE,
)


def backward_chaining(
    hypothesis: str,
    facts: Dict[str, str],
    rules: List[Dict[str, Any]] = RULES,
) -> Dict[str, Any]:
    """
    Mesin inferensi Backward Chaining (goal-driven):
    1. Menyeleksi seluruh aturan produksi dengan target kesimpulan == hypothesis.
    2. Memverifikasi setiap premis fakta pada aturan tersebut terhadap fakta masukan.
    3. Mencatat jejak pembuktian (trace) per premis dengan status:
       - "cocok"       : fakta diisi dan nilainya sesuai premis aturan
       - "tidak_cocok" : fakta diisi tetapi nilainya bertentangan dengan premis
       - "belum_diisi" : fakta belum diberikan oleh pengguna/teknisi
    4. Hipotesis dinyatakan TERBUKTI apabila minimal satu aturan memiliki seluruh
       premis berstatus "cocok".
    """
    clean_facts: Dict[str, str] = {
        k: v for k, v in facts.items() if v is not None and str(v).strip() != ""
    }

    candidate_rules = [r for r in rules if r["tujuan"] == hypothesis]
    proved_rules: List[Dict[str, Any]] = []
    rule_traces: List[Dict[str, Any]] = []

    for rule in candidate_rules:
        premise_traces: List[Dict[str, Any]] = []
        matched_count = 0
        mismatch_count = 0
        missing_count = 0

        for fact_code, expected_val in rule["premis"].items():
            actual_val = clean_facts.get(fact_code)
            fact_meta = FACTS.get(fact_code, {})

            if actual_val is None:
                status = "belum_diisi"
                missing_count += 1
            elif actual_val == expected_val:
                status = "cocok"
                matched_count += 1
            else:
                status = "tidak_cocok"
                mismatch_count += 1

            premise_traces.append({
                "fakta": fact_code,
                "deskripsi": fact_meta.get("deskripsi", fact_code),
                "deskripsi_awam": fact_meta.get("deskripsi_awam", fact_code),
                "nilai_diharapkan": expected_val,
                "nilai_aktual": actual_val if actual_val is not None else "-",
                "status": status,
            })

        total_premises = len(rule["premis"])
        rule_proved = matched_count == total_premises and total_premises > 0

        if rule_proved:
            rule_status = "terbukti"
            proved_rules.append(rule)
        elif mismatch_count > 0:
            rule_status = "gugur"
        else:
            rule_status = "belum_lengkap"

        rule_traces.append({
            "kode": rule["kode"],
            "tujuan": rule["tujuan"],
            "status": rule_status,
            "terbukti": rule_proved,
            "cocok": matched_count,
            "tidak_cocok": mismatch_count,
            "belum_diisi": missing_count,
            "total_premis": total_premises,
            "rekomendasi": rule["rekomendasi"],
            "rekomendasi_awam": rule.get("rekomendasi_awam", rule["rekomendasi"]),
            "sumber": rule["sumber"],
            "premis_trace": premise_traces,
        })

    is_proved = len(proved_rules) > 0
    matched_rule_codes = [r["kode"] for r in proved_rules]

    # Tentukan fakta yang masih perlu diisi untuk aturan kandidat yang belum gugur
    needed_facts: List[str] = []
    for trace in rule_traces:
        if trace["status"] == "belum_lengkap":
            for p in trace["premis_trace"]:
                if p["status"] == "belum_diisi" and p["fakta"] not in needed_facts:
                    needed_facts.append(p["fakta"])

    # Susun rekomendasi utama
    if is_proved:
        primary_rule = proved_rules[0]
        rekomendasi_teknisi = [r["rekomendasi"] for r in proved_rules]
        rekomendasi_awam = [
            r.get("rekomendasi_awam", r["rekomendasi"]) for r in proved_rules
        ]
        summary_label = f"{hypothesis} ({', '.join(matched_rule_codes)})"
    else:
        fallback = GOAL_RECOMMENDATIONS.get(hypothesis, {})
        rekomendasi_teknisi = [fallback.get("teknisi", "Lanjutkan pemeriksaan sesuai SOP optimal.")]
        rekomendasi_awam = [fallback.get("awam", "Lanjutkan pemeriksaan dasar atau konsultasikan ke teknisi.")]
        summary_label = "Tidak terbukti"

    # Cek apakah ada hipotesis lain yang sebenarnya terbukti oleh fakta yang sama
    alternative_goals: List[Dict[str, Any]] = []
    if not is_proved and clean_facts:
        for other_goal in GOAL_NODES:
            if other_goal == hypothesis:
                continue
            other_matched = []
            for r in rules:
                if r["tujuan"] != other_goal:
                    continue
                if all(clean_facts.get(fc) == ev for fc, ev in r["premis"].items()):
                    other_matched.append(r["kode"])
            if other_matched:
                alternative_goals.append({
                    "hipotesis": other_goal,
                    "nama": NODES[other_goal]["nama"],
                    "aturan": other_matched,
                })

    return {
        "hipotesis": hypothesis,
        "nama_hipotesis": NODES.get(hypothesis, {}).get("nama", hypothesis),
        "nama_hipotesis_awam": NODES.get(hypothesis, {}).get("nama_awam", hypothesis),
        "terbukti": is_proved,
        "hasil_label": summary_label,
        "aturan_terbukti": matched_rule_codes,
        "rekomendasi_teknisi": rekomendasi_teknisi,
        "rekomendasi_awam": rekomendasi_awam,
        "fakta_dibutuhkan": needed_facts,
        "alternatif_terbukti": alternative_goals,
        "trace": rule_traces,
    }


def prune_nodes(
    hypothesis: str,
    facts: Dict[str, str],
) -> Dict[str, Any]:
    """
    Menghasilkan himpunan simpul yang dipangkas (blocked) berdasarkan hasil
    penalaran Backward Chaining terhadap fakta masukan dan hipotesis target.

    Kesesuaian dengan Tabel 10 (Skenario S1-S5):
    - S1 (G2, F2=normal_19v)                      -> blocked = {N1, N5, N6}
    - S2 (G4, F2=normal_19v, F3=normal)           -> blocked = {N1, N2, N5, N9}
    - S3 (G5, F11=hilang_drop)                    -> blocked = {N1, N2, N5, N6, N8, N13, N16}
    - S4 (G6, F12=short_mendekati_0)              -> blocked = {N1, N2, N5, N6, N8, N13, N14, N16}
    - S5 (G7, F14=hilang_drop)                    -> blocked = {N1, N2, N5, N6, N8, N14}
    """
    clean_facts: Dict[str, str] = {
        k: v for k, v in facts.items() if v is not None and str(v).strip() != ""
    }
    blocked: Set[str] = set()
    reasons: Dict[str, str] = {}

    def block(node: str, reason: str) -> None:
        if node in (START_NODE, hypothesis):
            return
        if node not in blocked:
            blocked.add(node)
            reasons[node] = reason

    # 1. Pemangkasan berbasis fakta eksternal yang sudah terverifikasi normal
    if clean_facts.get("F2") == "normal_19v":
        block("N1", "F2=normal_19v: output adaptor 19V sudah normal, cek adaptor dilewati.")

    if clean_facts.get("F3") == "normal":
        block("N2", "F3=normal: kondisi fisik port DC-In normal, cek port DC-In dilewati.")

    if clean_facts.get("F6") == "normal":
        block("N6", "F6=normal: baterai CMOS/RTC normal, tahap cek CMOS dilewati.")

    if clean_facts.get("F10") == "tidak" and clean_facts.get("F5") == "tetap_mati":
        block("N5", "F5=tetap_mati & F10=tidak: tombol power/trigger tidak bermasalah.")

    # 2. Pemangkasan terarah berdasarkan hipotesis tujuan (domain knowledge Backward Chaining)
    if hypothesis == "G1":
        # Fokus adaptor: cabang tombol power, CMOS, periferal, dan mainboard tidak relevan
        for n in ["N2", "N3", "N4", "N5", "N6", "N7", "N8", "N9", "N10"]:
            block(n, "Hipotesis G1 (Adaptor): pemeriksaan difokuskan pada jalur charger.")

    elif hypothesis == "G2":
        # S1: Port DC-In / Baterai — cabang tombol power (N5) & CMOS (N6) tidak relevan
        block("N5", "Hipotesis G2 (Port DC-In/Baterai): cabang tombol power tidak relevan.")
        block("N6", "Hipotesis G2 (Port DC-In/Baterai): cabang CMOS/BIOS tidak relevan.")

    elif hypothesis == "G3":
        # Tombol Power / Fleksibel — cabang CMOS (N6), periferal (N8), baterai internal (N9)
        block("N6", "Hipotesis G3 (Tombol Power): cabang CMOS/BIOS tidak relevan.")
        block("N8", "Hipotesis G3 (Tombol Power): cabang uji minimal periferal tidak relevan.")
        block("N9", "Hipotesis G3 (Tombol Power): cabang baterai internal tidak relevan.")

    elif hypothesis == "G4":
        # S2: RAM / Periferal / BIOS — cabang tombol power (N5) & baterai internal (N9) tidak relevan
        block("N5", "Hipotesis G4 (RAM/Periferal/BIOS): cabang tombol power tidak relevan.")
        block("N9", "Hipotesis G4 (RAM/Periferal/BIOS): cabang baterai internal tidak relevan.")

    elif hypothesis == "G5":
        # S3: IC Charging / MOSFET Input
        if clean_facts.get("F11") == "hilang_drop" or clean_facts.get("F13") == "hilang_drop" or clean_facts.get("F15") == "area_charging":
            for n in ["N1", "N2", "N5", "N6", "N8"]:
                block(n, "Fakta rail daya (F11/F13/F15): gangguan berada di level mainboard, cabang eksternal/ringan dipangkas.")
            block("N13", "Hipotesis G5 (IC Charging): rail ALW 3,3V/5V berada di hilir B+, dipangkas.")
            block("N16", "Hipotesis G5 (IC Charging): tahap chip BIOS/EC belum relevan, dipangkas.")

    elif hypothesis == "G6":
        # S4: Short Kapasitor / MOSFET Jalur B+
        if clean_facts.get("F12") == "short_mendekati_0" or clean_facts.get("F15") == "kapasitor_mosfet_b+":
            for n in ["N1", "N2", "N5", "N6", "N8"]:
                block(n, "F12=short_mendekati_0: short jalur B+ terdeteksi, cabang eksternal/ringan dipangkas.")
            block("N13", "Hipotesis G6 (Short B+): pengukuran rail ALW 3,3V/5V dipangkas sebelum isolasi short.")
            block("N14", "Hipotesis G6 (Short B+): pengukuran pin IC charging dipangkas untuk fokus suntik tegangan.")
            block("N16", "Hipotesis G6 (Short B+): tahap chip BIOS/EC dipangkas.")

    elif hypothesis == "G7":
        # S5: IC Step-Down 3,3V/5V atau EC
        if clean_facts.get("F14") == "hilang_drop" or clean_facts.get("F17") == "gagal":
            for n in ["N1", "N2", "N5", "N6", "N8"]:
                block(n, "F14=hilang_drop: gangguan rail ALW/EC terdeteksi, cabang eksternal/ringan dipangkas.")
            block("N14", "Hipotesis G7 (Step-Down/EC): cabang pin IC charging dipangkas.")

    # Lindungi simpul awal dan tujuan dari pemangkasan
    blocked.discard(START_NODE)
    blocked.discard(hypothesis)

    # Urutkan secara natural (N1, N2, ..., N16)
    def sort_key(code: str):
        prefix = code[0]
        num = int(code[1:]) if code[1:].isdigit() else 999
        return (prefix, num)

    ordered_blocked = sorted(blocked, key=sort_key)

    return {
        "blocked": ordered_blocked,
        "blocked_set": blocked,
        "count": len(ordered_blocked),
        "reasons": {k: reasons[k] for k in ordered_blocked if k in reasons},
    }


def diagnose_and_prune(
    hypothesis: str,
    facts: Dict[str, str],
) -> Dict[str, Any]:
    """Menjalankan Backward Chaining sekaligus pemangkasan simpul dalam satu panggilan."""
    bc_result = backward_chaining(hypothesis=hypothesis, facts=facts)
    pruning_result = prune_nodes(hypothesis=hypothesis, facts=facts)
    return {
        "reasoning": bc_result,
        "pruning": pruning_result,
    }
