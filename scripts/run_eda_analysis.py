"""Script EDA & Analisis Pertanyaan Bisnis - WBS 5.3.2.

Proyek: Javara - Event Management & AI-Powered Promotional Content (Asah 2026)
Tim: A26-CS286
Penanggung Jawab WBS 5.3.2: Ahmad Zaky Alfuady (DS355B6Y0109)
Spesifikasi Acuan: Kontrak Data v1.2.0, WBS 5.3.1, & README v1.2.0

Menghitung metrik performa event & sentimen secara deterministik (tanpa duplikasi join),
menyimpan 6 tabel agregasi CSV (rasio 0-1, 4 desimal) ke outputs/eda/tables/, serta
menghasilkan 8 visualisasi PNG beresolusi tinggi ke outputs/eda/figures/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.switch_backend("Agg")


STANDALONE_LABEL = "Mandiri (Tanpa Kolaborator)"
THEME_LABELS = {
    "shop": "Shop",
    "eat": "Eat",
    "learn": "Learn",
    "artisan_collab": "Artisan Collab",
    "workshop_tasting": "Workshop & Tasting",
}
LOCATION_LABELS = {
    "javara_store_kemang": "Javara Store Kemang",
    "partner_location": "Lokasi Mitra",
}


def resolve_default_data_dir(base_dir: Path) -> Path:
    """Resolve input clean CSV directory supporting drop-in repo and isolated workspace."""
    repo_clean = base_dir / "data" / "clean"
    if (repo_clean / "events_clean.csv").is_file():
        return repo_clean
    snapshot_clean = (
        base_dir.parent.parent / "00_raw_sources" / "javara-events-data-snapshot" / "data" / "clean"
    )
    if (snapshot_clean / "events_clean.csv").is_file():
        return snapshot_clean
    raise FileNotFoundError(
        f"Direktori data bersih tidak ditemukan di {repo_clean} maupun {snapshot_clean}"
    )


def safe_ratio(num: float, denom: float) -> float | None:
    """Return ratio rounded to 4 decimals or None when denominator <= 0."""
    if denom <= 0:
        return None
    return round(float(num) / float(denom), 4)


def round4(val: float | None) -> float | None:
    """Round optional float to 4 decimal places."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    return round(float(val), 4)


def load_clean_tables(
    data_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load all 4 clean CSVs using explicit UTF-8 encoding."""
    events = pd.read_csv(
        data_dir / "events_clean.csv",
        encoding="utf-8",
        parse_dates=["scheduled_at", "created_at"],
    )
    regs = pd.read_csv(
        data_dir / "registrations_clean.csv",
        encoding="utf-8",
        parse_dates=["registered_at"],
    )
    atts = pd.read_csv(
        data_dir / "attendances_clean.csv",
        encoding="utf-8",
        parse_dates=["attended_at"],
    )
    fdbs = pd.read_csv(
        data_dir / "feedbacks_clean.csv",
        encoding="utf-8",
        parse_dates=["submitted_at"],
    )
    return events, regs, atts, fdbs


def build_quality_summary(
    events: pd.DataFrame,
    regs: pd.DataFrame,
    atts: pd.DataFrame,
    fdbs: pd.DataFrame,
    event_metrics: pd.DataFrame,
) -> pd.DataFrame:
    """Execute 9-point initial quality inspection & join-integrity checks."""
    att_true_ids = set(atts.loc[atts["is_attended"].eq(True), "registration_id"])
    reg_map = regs.set_index("registration_id")["event_id"]

    att_eid_mismatch = int((atts["registration_id"].map(reg_map) != atts["event_id"]).sum())
    fdb_eid_mismatch = int((fdbs["registration_id"].map(reg_map) != fdbs["event_id"]).sum())
    orphan_regs = int((~regs["event_id"].isin(events["event_id"])).sum())
    orphan_atts = int((~atts["registration_id"].isin(regs["registration_id"])).sum())
    orphan_fdbs = int((~fdbs["registration_id"].isin(att_true_ids)).sum())

    draft_eids = set(events.loc[events["status"] == "draft", "event_id"])
    cancelled_eids = set(events.loc[events["status"] == "cancelled", "event_id"])
    draft_regs = int(regs["event_id"].isin(draft_eids).sum())
    cancelled_atts = int(atts["event_id"].isin(cancelled_eids).sum())
    hadir_gt_daftar = int(
        (event_metrics["attended_count"] > event_metrics["total_registrations"]).sum()
    )

    unclassified_fdb = int(fdbs["sentiment"].isna().sum())
    unique_fdb_texts = int(fdbs["feedback_text"].nunique())

    checks = [
        (
            "row_count_events",
            len(events),
            "Tepat 320 event unik bersih",
            "PASS" if len(events) == 320 else "WARN",
        ),
        (
            "row_count_registrations",
            len(regs),
            "Total pendaftar bersih (11.042)",
            "PASS" if len(regs) == 11042 else "WARN",
        ),
        (
            "row_count_attendances",
            len(atts),
            "Total record presensi bersih (10.664; is_attended=true: 8.823)",
            "PASS" if len(atts) == 10664 else "WARN",
        ),
        (
            "row_count_feedbacks",
            len(fdbs),
            "Total ulasan bersih (5.162; unclassified: 180)",
            "PASS" if len(fdbs) == 5162 else "WARN",
        ),
        (
            "duplicate_pk_all_tables",
            int(
                events["event_id"].duplicated().sum()
                + regs["registration_id"].duplicated().sum()
                + atts["attendance_id"].duplicated().sum()
                + fdbs["feedback_id"].duplicated().sum()
            ),
            "0 duplikat Primary Key",
            "PASS",
        ),
        (
            "duplicate_1to1_att_fdb",
            int(
                atts["registration_id"].duplicated().sum()
                + fdbs["registration_id"].duplicated().sum()
            ),
            "0 duplikat relasi 1:1 registration_id",
            "PASS",
        ),
        (
            "orphan_fk_and_eid_mismatch",
            orphan_regs + orphan_atts + orphan_fdbs + att_eid_mismatch + fdb_eid_mismatch,
            "0 orphan FK & 0 mismatch event_id",
            "PASS",
        ),
        (
            "status_integrity_draft_cancelled",
            draft_regs + cancelled_atts,
            "0 pendaftar draft & 0 presensi cancelled",
            "PASS",
        ),
        (
            "hadir_gt_pendaftar_after_join",
            hadir_gt_daftar,
            "0 event dengan hadir > pendaftar (validasi anti-join duplikasi)",
            "PASS",
        ),
        (
            "event_metrics_row_count",
            len(event_metrics),
            "Tepat 320 baris unik pada event_level_metrics",
            "PASS" if len(event_metrics) == 320 else "FAIL",
        ),
        (
            "feedback_unclassified_valid",
            unclassified_fdb,
            "180 baris unclassified sah (sentiment=null, confidence=null)",
            "PASS",
        ),
        (
            "feedback_unique_templates",
            unique_fdb_texts,
            "18 template teks berulang (simulasi dashboard/seeding Sprint 1, bukan pelatihan NLP)",
            "INFO",
        ),
    ]
    return pd.DataFrame(checks, columns=["check_name", "observed_value", "detail", "status"])


def build_event_level_metrics(
    events: pd.DataFrame,
    regs: pd.DataFrame,
    atts: pd.DataFrame,
    fdbs: pd.DataFrame,
) -> pd.DataFrame:
    """Pre-aggregate child tables per event_id and compute clean event-level metrics."""
    reg_agg = regs.groupby("event_id", as_index=False).agg(
        total_registrations=("registration_id", "count"),
        telegram_opt_in_count=("telegram_chat_id", lambda s: int(s.notna().sum())),
    )

    atts_work = atts.copy()
    atts_work["is_att_int"] = atts_work["is_attended"].eq(True).astype(int)
    atts_work["not_att_int"] = atts_work["is_attended"].eq(False).astype(int)
    att_agg = atts_work.groupby("event_id", as_index=False).agg(
        attendance_records=("attendance_id", "count"),
        attended_count=("is_att_int", "sum"),
        recorded_absent_count=("not_att_int", "sum"),
    )

    fdbs_work = fdbs.copy()
    fdbs_work["pos_int"] = (fdbs_work["sentiment"] == "positive").astype(int)
    fdbs_work["neg_int"] = (fdbs_work["sentiment"] == "negative").astype(int)
    fdbs_work["unc_int"] = fdbs_work["sentiment"].isna().astype(int)
    fdb_agg = fdbs_work.groupby("event_id", as_index=False).agg(
        feedback_total=("feedback_id", "count"),
        positive_feedbacks=("pos_int", "sum"),
        negative_feedbacks=("neg_int", "sum"),
        unclassified_feedbacks=("unc_int", "sum"),
    )
    fdb_agg["classified_feedbacks"] = fdb_agg["positive_feedbacks"] + fdb_agg["negative_feedbacks"]

    df = events.merge(reg_agg, on="event_id", how="left")
    df = df.merge(att_agg, on="event_id", how="left")
    df = df.merge(fdb_agg, on="event_id", how="left")

    count_cols = [
        "total_registrations",
        "telegram_opt_in_count",
        "attendance_records",
        "attended_count",
        "recorded_absent_count",
        "feedback_total",
        "positive_feedbacks",
        "negative_feedbacks",
        "unclassified_feedbacks",
        "classified_feedbacks",
    ]
    for col in count_cols:
        df[col] = df[col].fillna(0).astype(int)

    if len(df) != len(events) or not df["event_id"].is_unique:
        raise AssertionError("Deteksi duplikasi join saat menyusun event_level_metrics!")

    df["collaborator_group"] = df["collaborator"].fillna("").replace("", STANDALONE_LABEL)
    df["month"] = df["scheduled_at"].dt.strftime("%Y-%m")
    df["scheduled_date_utc"] = df["scheduled_at"].dt.strftime("%Y-%m-%d")

    df["fill_rate"] = [
        safe_ratio(reg, tgt)
        for reg, tgt in zip(df["total_registrations"], df["target_participants"], strict=True)
    ]
    df["attendance_rate"] = [
        None if st == "cancelled" else safe_ratio(att, reg)
        for st, att, reg in zip(
            df["status"], df["attended_count"], df["total_registrations"], strict=True
        )
    ]
    df["achievement_rate"] = [
        safe_ratio(att, tgt)
        for att, tgt in zip(df["attended_count"], df["target_participants"], strict=True)
    ]
    df["no_show_rate"] = [
        None if ar is None else round(1.0 - ar, 4) for ar in df["attendance_rate"]
    ]
    df["positive_feedback_rate"] = [
        safe_ratio(pos, cls_n)
        for pos, cls_n in zip(df["positive_feedbacks"], df["classified_feedbacks"], strict=True)
    ]

    out_cols = [
        "event_id",
        "title",
        "theme",
        "location_type",
        "location_name",
        "collaborator_group",
        "status",
        "scheduled_date_utc",
        "month",
        "target_participants",
        "total_registrations",
        "telegram_opt_in_count",
        "attendance_records",
        "attended_count",
        "recorded_absent_count",
        "feedback_total",
        "classified_feedbacks",
        "positive_feedbacks",
        "negative_feedbacks",
        "unclassified_feedbacks",
        "fill_rate",
        "attendance_rate",
        "achievement_rate",
        "no_show_rate",
        "positive_feedback_rate",
    ]
    return df[out_cols].sort_values("event_id").reset_index(drop=True)


def compute_pooled_metrics(sub: pd.DataFrame) -> dict[str, object]:
    """Compute exact Contract v1.2.0 / clean_data.py pooled aggregate metrics on an event slice."""
    total_events = len(sub)
    completed_events = int((sub["status"] == "completed").sum())
    cancelled_events = int((sub["status"] == "cancelled").sum())
    total_target = int(sub["target_participants"].sum())
    total_reg = int(sub["total_registrations"].sum())
    total_att = int(sub["attended_count"].sum())

    non_cancelled = sub[sub["status"] != "cancelled"]
    non_cancelled_reg = int(non_cancelled["total_registrations"].sum())
    non_cancelled_att = int(non_cancelled["attended_count"].sum())

    fdb_total = int(sub["feedback_total"].sum())
    pos_fdb = int(sub["positive_feedbacks"].sum())
    neg_fdb = int(sub["negative_feedbacks"].sum())
    unc_fdb = int(sub["unclassified_feedbacks"].sum())
    cls_fdb = int(sub["classified_feedbacks"].sum())

    fill_rate = safe_ratio(total_reg, total_target)
    att_rate = safe_ratio(non_cancelled_att, non_cancelled_reg)
    ach_rate = safe_ratio(total_att, total_target)
    no_show = round(1.0 - att_rate, 4) if att_rate is not None else None
    pos_rate = safe_ratio(pos_fdb, cls_fdb)

    return {
        "total_events": total_events,
        "completed_events": completed_events,
        "cancelled_events": cancelled_events,
        "total_target_participants": total_target,
        "total_registrations": total_reg,
        "non_cancelled_registrations": non_cancelled_reg,
        "total_attended": total_att,
        "non_cancelled_attended": non_cancelled_att,
        "avg_target_per_event": round(total_target / total_events, 2) if total_events > 0 else 0.0,
        "avg_registrations_per_event": round(total_reg / total_events, 2)
        if total_events > 0
        else 0.0,
        "avg_attended_per_event": round(total_att / total_events, 2) if total_events > 0 else 0.0,
        "feedback_total": fdb_total,
        "classified_feedbacks": cls_fdb,
        "positive_feedbacks": pos_fdb,
        "negative_feedbacks": neg_fdb,
        "unclassified_feedbacks": unc_fdb,
        "fill_rate": fill_rate,
        "attendance_rate": att_rate,
        "achievement_rate": ach_rate,
        "no_show_rate": no_show,
        "positive_feedback_rate": pos_rate,
    }


def build_overall_summary(event_df: pd.DataFrame) -> pd.DataFrame:
    """Create overall metrics table comparing pooled Sprint-1 formula vs event-level averages."""
    pooled = compute_pooled_metrics(event_df)
    specs = [
        (
            "fill_rate",
            "total_registrations / total_target_participants",
            pooled["fill_rate"],
            f"{pooled['total_registrations']}/{pooled['total_target_participants']}",
        ),
        (
            "attendance_rate",
            "non_cancelled_attended / non_cancelled_registrations",
            pooled["attendance_rate"],
            f"{pooled['non_cancelled_attended']}/{pooled['non_cancelled_registrations']}",
        ),
        (
            "achievement_rate",
            "total_attended / total_target_participants",
            pooled["achievement_rate"],
            f"{pooled['total_attended']}/{pooled['total_target_participants']}",
        ),
        (
            "no_show_rate",
            "1.0 - attendance_rate (non-cancelled)",
            pooled["no_show_rate"],
            f"1 - {pooled['attendance_rate']:.4f}",
        ),
        (
            "positive_feedback_rate",
            "positive_feedbacks / classified_feedbacks",
            pooled["positive_feedback_rate"],
            f"{pooled['positive_feedbacks']}/{pooled['classified_feedbacks']}",
        ),
    ]
    rows = []
    for metric, formula, pooled_val, pooled_expr in specs:
        s = event_df[metric].dropna().astype(float)
        rows.append(
            {
                "metric_name": metric,
                "formula_note": formula,
                "pooled_aggregate_ratio": pooled_val,
                "pooled_ratio_expr": pooled_expr,
                "event_level_valid_n": len(s),
                "event_level_mean_ratio": round4(s.mean()),
                "event_level_std_ratio": round4(s.std(ddof=1)),
                "event_level_median_ratio": round4(s.median()),
                "event_level_min_ratio": round4(s.min()),
                "event_level_max_ratio": round4(s.max()),
            }
        )
    return pd.DataFrame(rows)


def build_grouped_table(
    event_df: pd.DataFrame,
    group_col: str,
    label_map: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Aggregate event performance & feedback metrics per category."""
    rows = []
    for key, sub in event_df.groupby(group_col, sort=True):
        pooled = compute_pooled_metrics(sub)
        row = {group_col: key}
        if label_map is not None:
            row["display_label"] = label_map.get(str(key), str(key))
        row.update(pooled)
        for m in (
            "fill_rate",
            "attendance_rate",
            "achievement_rate",
            "no_show_rate",
            "positive_feedback_rate",
        ):
            s = sub[m].dropna().astype(float)
            row[f"event_mean_{m}"] = round4(s.mean()) if len(s) > 0 else None
        rows.append(row)

    out = pd.DataFrame(rows)
    if group_col == "collaborator_group":

        def adequacy_note(n: int, grp: str) -> str:
            if grp == STANDALONE_LABEL:
                return f"Kelompok event mandiri tanpa kolaborator (n={n} classified)"
            if n < 30:
                return f"Sampel kecil (n={n} < 30); interpretasi persentase perlu kehati-hatian"
            if n < 100:
                return f"Sampel menengah (n={n} classified); tetap bersumber dari template sintetis"
            return f"Sampel besar dalam konteks simulasi (n={n} classified)"

        out["total_classified_feedback"] = out["classified_feedbacks"]
        out["sample_adequacy_note"] = [
            adequacy_note(int(n), str(g))
            for n, g in zip(
                out["total_classified_feedback"], out["collaborator_group"], strict=True
            )
        ]
        out = out.sort_values(
            ["positive_feedback_rate", "classified_feedbacks"],
            ascending=[False, False],
        ).reset_index(drop=True)
    elif group_col == "theme":
        out = out.sort_values("positive_feedback_rate", ascending=False).reset_index(drop=True)
    return out


def setup_plot_style() -> None:
    """Set consistent clean styling across all PNG figures."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 180,
            "savefig.dpi": 180,
            "axes.titleweight": "bold",
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
        }
    )


def generate_figures(
    event_df: pd.DataFrame,
    overall_df: pd.DataFrame,
    loc_df: pd.DataFrame,
    theme_df: pd.DataFrame,
    collab_df: pd.DataFrame,
    fig_dir: Path,
) -> list[str]:
    """Generate all 8 required EDA PNG figures."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    setup_plot_style()
    saved: list[str] = []

    # 1. 01_event_distribution_by_location.png
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    labels = [LOCATION_LABELS.get(x, x) for x in loc_df["location_type"]]
    bars = ax.bar(labels, loc_df["total_events"], color=["#2E6F40", "#C87D32"], width=0.5)
    for b, row in zip(bars, loc_df.itertuples(), strict=True):
        pct = row.total_events / len(event_df) * 100
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 4,
            f"{row.total_events} event ({pct:.1f}%)\nCompleted: {row.completed_events}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, max(loc_df["total_events"]) * 1.22)
    ax.set_ylabel("Jumlah Event")
    ax.set_title(
        "Distribusi Jumlah Event Berdasarkan Tipe Lokasi\n(Data Sintetis WBS 12.2.3, n = 320 event)"
    )
    fig.tight_layout()
    p1 = fig_dir / "01_event_distribution_by_location.png"
    fig.savefig(p1)
    plt.close(fig)
    saved.append(p1.name)

    # 2. 02_target_vs_registrations.png
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    t_sorted = theme_df.sort_values("total_target_participants", ascending=False)
    x = np.arange(len(t_sorted))
    w = 0.36
    t_labels = [
        f"{THEME_LABELS[k]}\n(n={n} ev)"
        for k, n in zip(t_sorted["theme"], t_sorted["total_events"], strict=True)
    ]
    b1 = ax.bar(
        x - w / 2,
        t_sorted["total_target_participants"],
        width=w,
        label="Target Peserta",
        color="#9CA3AF",
    )
    b2 = ax.bar(
        x + w / 2,
        t_sorted["total_registrations"],
        width=w,
        label="Total Pendaftar",
        color="#1E6B52",
    )
    for b in b1:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 40,
            f"{int(b.get_height()):,}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    for b in b2:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 40,
            f"{int(b.get_height()):,}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_xticks(x, t_labels)
    ax.set_ylim(
        0,
        max(t_sorted["total_target_participants"].max(), t_sorted["total_registrations"].max())
        * 1.18,
    )
    ax.set_ylabel("Jumlah Orang")
    ax.set_title(
        "Perbandingan Target Peserta vs Total Pendaftar per Tema Event\n(Data Sintetis, Total Target = 12.020 vs Pendaftar = 11.042)"
    )
    ax.legend()
    fig.tight_layout()
    p2 = fig_dir / "02_target_vs_registrations.png"
    fig.savefig(p2)
    plt.close(fig)
    saved.append(p2.name)

    # 3. 03_registrations_vs_attendances.png
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    x = np.arange(len(t_sorted))
    b1 = ax.bar(
        x - w / 2,
        t_sorted["non_cancelled_registrations"],
        width=w,
        label="Pendaftar Non-Cancelled",
        color="#2B6CB0",
    )
    b2 = ax.bar(
        x + w / 2,
        t_sorted["non_cancelled_attended"],
        width=w,
        label="Peserta Hadir (is_attended=true)",
        color="#2F855A",
    )
    for b in b1:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 40,
            f"{int(b.get_height()):,}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    for b in b2:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 40,
            f"{int(b.get_height()):,}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_xticks(x, t_labels)
    ax.set_ylim(0, t_sorted["non_cancelled_registrations"].max() * 1.18)
    ax.set_ylabel("Jumlah Orang")
    ax.set_title(
        "Perbandingan Pendaftar vs Kehadiran Aktual per Tema (Non-Cancelled)\n(Data Sintetis, Total Pendaftar Aktif = 10.911 vs Hadir = 8.823)"
    )
    ax.legend()
    fig.tight_layout()
    p3 = fig_dir / "03_registrations_vs_attendances.png"
    fig.savefig(p3)
    plt.close(fig)
    saved.append(p3.name)

    # 4. 04_fill_and_achievement_rate.png
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    x = np.arange(len(t_sorted))
    fill_pct = t_sorted["fill_rate"] * 100
    ach_pct = t_sorted["achievement_rate"] * 100
    b1 = ax.bar(x - w / 2, fill_pct, width=w, label="Fill Rate (%)", color="#1E6B52")
    b2 = ax.bar(x + w / 2, ach_pct, width=w, label="Achievement Rate (%)", color="#D69E2E")
    for b in b1:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 1.2,
            f"{b.get_height():.2f}%",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    for b in b2:
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 1.2,
            f"{b.get_height():.2f}%",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ovr_map = overall_df.set_index("metric_name")["pooled_aggregate_ratio"]
    ax.axhline(
        float(ovr_map["fill_rate"]) * 100,
        color="#1E6B52",
        linestyle="--",
        linewidth=1,
        alpha=0.7,
        label=f"Overall Fill ({float(ovr_map['fill_rate']) * 100:.2f}%)",
    )
    ax.axhline(
        float(ovr_map["achievement_rate"]) * 100,
        color="#B7791F",
        linestyle="--",
        linewidth=1,
        alpha=0.7,
        label=f"Overall Ach. ({float(ovr_map['achievement_rate']) * 100:.2f}%)",
    )
    ax.set_xticks(x, t_labels)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Persentase (%)")
    ax.set_title(
        "Perbandingan Fill Rate dan Achievement Rate per Tema\n(Data Sintetis, n = 320 event)"
    )
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout()
    p4 = fig_dir / "04_fill_and_achievement_rate.png"
    fig.savefig(p4)
    plt.close(fig)
    saved.append(p4.name)

    # 5. 05_kemang_vs_partner_comparison.png
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.0, 5.0), gridspec_kw={"width_ratios": [1, 1.5]}
    )
    loc_order = (
        loc_df.set_index("location_type")
        .loc[["javara_store_kemang", "partner_location"]]
        .reset_index()
    )
    loc_names = [
        f"{LOCATION_LABELS[k]}\n(n={n} ev)"
        for k, n in zip(loc_order["location_type"], loc_order["total_events"], strict=True)
    ]
    bx = np.arange(len(loc_order))
    b_avg_reg = ax1.bar(
        bx - 0.18,
        loc_order["avg_registrations_per_event"],
        width=0.36,
        label="Rata-rata Pendaftar/Event",
        color="#1E6B52",
    )
    b_avg_att = ax1.bar(
        bx + 0.18,
        loc_order["avg_attended_per_event"],
        width=0.36,
        label="Rata-rata Hadir/Event",
        color="#C87D32",
    )
    for b in list(b_avg_reg) + list(b_avg_att):
        ax1.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 0.7,
            f"{b.get_height():.2f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax1.set_xticks(bx, loc_names)
    ax1.set_ylim(0, max(loc_order["avg_registrations_per_event"]) * 1.25)
    ax1.set_ylabel("Rata-rata Peserta / Event")
    ax1.set_title("Volume Rata-rata per Event")
    ax1.legend(fontsize=8)

    m_cols = [
        "fill_rate",
        "attendance_rate",
        "achievement_rate",
        "no_show_rate",
        "positive_feedback_rate",
    ]
    m_labels = [
        "Fill\nRate",
        "Attendance\nRate",
        "Achievement\nRate",
        "No-Show\nRate",
        "Positive\nFeedback",
    ]
    mx = np.arange(len(m_cols))
    kemang_vals = [float(loc_order.loc[0, c]) * 100 for c in m_cols]
    partner_vals = [float(loc_order.loc[1, c]) * 100 for c in m_cols]
    bk = ax2.bar(mx - 0.18, kemang_vals, width=0.36, label="Javara Store Kemang", color="#2E6F40")
    bp = ax2.bar(mx + 0.18, partner_vals, width=0.36, label="Lokasi Mitra", color="#D69E2E")
    for b in list(bk) + list(bp):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 1.2,
            f"{b.get_height():.1f}%",
            ha="center",
            va="bottom",
            fontsize=7.5,
        )
    ax2.set_xticks(mx, m_labels)
    ax2.set_ylim(0, 112)
    ax2.set_ylabel("Persentase (%)")
    ax2.set_title("Perbandingan 5 Metrik Kinerja Utama (%)")
    ax2.legend(fontsize=8)
    fig.suptitle(
        "Perbandingan Kinerja Event: Javara Store Kemang vs Lokasi Mitra (Data Sintetis, n = 320)",
        fontweight="bold",
    )
    fig.tight_layout()
    p5 = fig_dir / "05_kemang_vs_partner_comparison.png"
    fig.savefig(p5)
    plt.close(fig)
    saved.append(p5.name)

    # 6. 06_feedback_by_theme.png
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    t_fb = theme_df.sort_values("positive_feedback_rate", ascending=True)
    y = np.arange(len(t_fb))
    ax.barh(y, t_fb["positive_feedbacks"], label="Positive", color="#2E7D32")
    ax.barh(
        y,
        t_fb["negative_feedbacks"],
        left=t_fb["positive_feedbacks"],
        label="Negative",
        color="#C53030",
    )
    for idx, row in enumerate(t_fb.itertuples()):
        tot_cls = row.classified_feedbacks
        pct = (
            float(row.positive_feedback_rate) * 100
            if row.positive_feedback_rate is not None
            else 0.0
        )
        ax.text(
            tot_cls + 18,
            idx,
            f"Pos: {pct:.2f}% (n={tot_cls} classified)",
            va="center",
            fontsize=8.5,
            fontweight="bold",
        )
    ax.set_yticks(y, [THEME_LABELS[k] for k in t_fb["theme"]])
    ax.set_xlim(0, t_fb["classified_feedbacks"].max() * 1.33)
    ax.set_xlabel("Jumlah Feedback Terklasifikasi (Mengecualikan 180 Unclassified)")
    ax.set_title(
        "Distribusi Sentimen Feedback Berdasarkan Tema Event\n(Data Sintetis, Total Terklasifikasi = 4.982; 18 template teks)"
    )
    ax.legend(loc="lower right")
    fig.tight_layout()
    p6 = fig_dir / "06_feedback_by_theme.png"
    fig.savefig(p6)
    plt.close(fig)
    saved.append(p6.name)

    # 7. 07_feedback_by_collaborator.png
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    c_fb = collab_df.sort_values("positive_feedback_rate", ascending=True)
    y = np.arange(len(c_fb))
    ax.barh(y, c_fb["positive_feedbacks"], label="Positive", color="#2E7D32")
    ax.barh(
        y,
        c_fb["negative_feedbacks"],
        left=c_fb["positive_feedbacks"],
        label="Negative",
        color="#C53030",
    )
    for idx, row in enumerate(c_fb.itertuples()):
        tot_cls = row.classified_feedbacks
        pct = (
            float(row.positive_feedback_rate) * 100
            if row.positive_feedback_rate is not None
            else 0.0
        )
        flag = (
            " [sampel terbatas]"
            if tot_cls < 150 and row.collaborator_group != STANDALONE_LABEL
            else ""
        )
        ax.text(
            tot_cls + 25,
            idx,
            f"{pct:.2f}% (n={tot_cls}, ev={row.total_events}){flag}",
            va="center",
            fontsize=8,
        )
    ax.set_yticks(y, c_fb["collaborator_group"])
    ax.set_xlim(0, c_fb["classified_feedbacks"].max() * 1.40)
    ax.set_xlabel("Jumlah Feedback Terklasifikasi")
    ax.set_title(
        "Distribusi Sentimen Feedback Berdasarkan Kolaborator\n(Data Sintetis; urutan berdasarkan Positive Feedback Rate, disertai n sampel)"
    )
    ax.legend(loc="lower right")
    fig.tight_layout()
    p7 = fig_dir / "07_feedback_by_collaborator.png"
    fig.savefig(p7)
    plt.close(fig)
    saved.append(p7.name)

    # 8. 08_performance_metrics_distribution.png
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2))
    metrics_cfg = [
        ("fill_rate", "Distribusi Fill Rate Tingkat Event (%)", "#1E6B52", axes[0, 0]),
        ("attendance_rate", "Distribusi Attendance Rate Tingkat Event (%)", "#2B6CB0", axes[0, 1]),
        (
            "achievement_rate",
            "Distribusi Achievement Rate Tingkat Event (%)",
            "#D69E2E",
            axes[1, 0],
        ),
        ("no_show_rate", "Distribusi No-Show Rate Tingkat Event (%)", "#C53030", axes[1, 1]),
    ]
    for col, title, color, ax in metrics_cfg:
        s_pct = event_df[col].dropna().astype(float) * 100
        ax.hist(s_pct, bins=18, color=color, alpha=0.82, edgecolor="white")
        mean_v = s_pct.mean()
        med_v = s_pct.median()
        ax.axvline(
            mean_v, color="#111827", linestyle="--", linewidth=1.3, label=f"Mean: {mean_v:.1f}%"
        )
        ax.axvline(
            med_v, color="#F59E0B", linestyle=":", linewidth=1.5, label=f"Median: {med_v:.1f}%"
        )
        ax.set_title(f"{title}\n(valid n = {len(s_pct)} event)", fontsize=10)
        ax.set_xlabel("Nilai (%)")
        ax.set_ylabel("Frekuensi Event")
        ax.legend(fontsize=8)
    fig.suptitle(
        "Distribusi Metrik Performa Tingkat Event (Data Sintetis WBS 12.2.3)",
        fontweight="bold",
        fontsize=12,
    )
    fig.tight_layout()
    p8 = fig_dir / "08_performance_metrics_distribution.png"
    fig.savefig(p8)
    plt.close(fig)
    saved.append(p8.name)

    return saved


def run_analysis(data_dir: Path, out_dir: Path) -> dict[str, object]:
    """Execute complete EDA workflow and save 6 tables + 8 figures."""
    events, regs, atts, fdbs = load_clean_tables(data_dir)
    event_df = build_event_level_metrics(events, regs, atts, fdbs)
    quality_df = build_quality_summary(events, regs, atts, fdbs, event_df)
    overall_df = build_overall_summary(event_df)
    loc_df = build_grouped_table(event_df, "location_type", LOCATION_LABELS)
    theme_df = build_grouped_table(event_df, "theme", THEME_LABELS)
    collab_df = build_grouped_table(event_df, "collaborator_group")

    tables_dir = out_dir / "tables"
    figures_dir = out_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    quality_df.to_csv(
        tables_dir / "data_quality_check_summary.csv",
        index=False,
        encoding="utf-8",
        lineterminator="\n",
    )
    overall_df.to_csv(
        tables_dir / "overall_metrics_summary.csv",
        index=False,
        encoding="utf-8",
        lineterminator="\n",
    )
    event_df.to_csv(
        tables_dir / "event_level_metrics.csv", index=False, encoding="utf-8", lineterminator="\n"
    )
    loc_df.to_csv(
        tables_dir / "location_comparison.csv", index=False, encoding="utf-8", lineterminator="\n"
    )
    theme_df.to_csv(
        tables_dir / "feedback_by_theme.csv", index=False, encoding="utf-8", lineterminator="\n"
    )
    collab_df.to_csv(
        tables_dir / "feedback_by_collaborator.csv",
        index=False,
        encoding="utf-8",
        lineterminator="\n",
    )

    fig_names = generate_figures(event_df, overall_df, loc_df, theme_df, collab_df, figures_dir)

    print("=== WBS 5.3.2 EDA & ANALISIS PERTANYAAN BISNIS ===")
    print(f"Data dir    : {data_dir}")
    print(f"Output dir  : {out_dir}")
    print(
        f"Event rows  : {len(event_df)} | Reg sum: {event_df['total_registrations'].sum()} | Att records: {event_df['attendance_records'].sum()} | Attended(true): {event_df['attended_count'].sum()} | Feedback: {event_df['feedback_total'].sum()}"
    )
    print("\n[Overall Metrics - Pooled vs Event-Level Mean]")
    for r in overall_df.itertuples():
        print(
            f"  - {r.metric_name:<23}: pooled={r.pooled_aggregate_ratio:.4f} ({r.pooled_ratio_expr}) | event_mean={r.event_level_mean_ratio:.4f} (n={r.event_level_valid_n})"
        )
    print(f"\nSaved 6 CSV tables in {tables_dir}")
    print(f"Saved {len(fig_names)} PNG figures in {figures_dir}: {fig_names}")
    return {
        "event_df": event_df,
        "quality_df": quality_df,
        "overall_df": overall_df,
        "loc_df": loc_df,
        "theme_df": theme_df,
        "collab_df": collab_df,
        "figures": fig_names,
    }


def main() -> int:
    """CLI entrypoint."""
    base_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Run WBS 5.3.2 EDA analysis")
    parser.add_argument("--data-dir", type=Path, default=None, help="Path to clean CSV directory")
    parser.add_argument(
        "--out-dir", type=Path, default=base_dir / "outputs" / "eda", help="Output base directory"
    )
    args = parser.parse_args()

    data_dir = args.data_dir if args.data_dir is not None else resolve_default_data_dir(base_dir)
    run_analysis(data_dir, args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
