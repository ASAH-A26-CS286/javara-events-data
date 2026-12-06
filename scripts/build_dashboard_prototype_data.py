"""Script Builder Dataset JSON Prototipe Dashboard - WBS 5.4.1.

Proyek: Javara - Event Management & AI-Powered Promotional Content (Asah 2026)
Tim: A26-CS286
Penanggung Jawab WBS 5.4.1: Ahmad Zaky Alfuady (DS355B6Y0109)
Referensi: Kontrak Data v1.2.0, WBS 5.3.1, & hasil agregasi WBS 5.3.2

Mengagregasi 4 CSV bersih per event_id tanpa duplikasi join, memvalidasi paritas angka
terhadap overall_metrics_summary.csv (WBS 5.3.2), dan menulis dashboard_data.json
(rasio 0-1, 4 desimal, null untuk pembagi 0 / cancelled / unclassified).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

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
    """Resolve clean CSV input directory."""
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


def resolve_default_eda_summary(base_dir: Path) -> Path | None:
    """Locate WBS 5.3.2 overall_metrics_summary.csv if present."""
    candidates = [
        base_dir / "outputs" / "eda" / "tables" / "overall_metrics_summary.csv",
        base_dir.parent
        / "wbs_5.3.2_eda"
        / "outputs"
        / "eda"
        / "tables"
        / "overall_metrics_summary.csv",
    ]
    for p in candidates:
        if p.is_file():
            return p
    return None


def safe_ratio(num: int, denom: int) -> float | None:
    """Return 4-decimal ratio in [0, ...] or None when denominator <= 0."""
    if denom <= 0:
        return None
    return round(float(num) / float(denom), 4)


def build_dashboard_payload(data_dir: Path) -> dict[str, object]:
    """Aggregate clean CSVs into dashboard JSON payload matching WBS 5.3.2 100%."""
    events = pd.read_csv(
        data_dir / "events_clean.csv",
        encoding="utf-8",
        parse_dates=["scheduled_at", "created_at"],
    )
    regs = pd.read_csv(data_dir / "registrations_clean.csv", encoding="utf-8")
    atts = pd.read_csv(data_dir / "attendances_clean.csv", encoding="utf-8")
    fdbs = pd.read_csv(data_dir / "feedbacks_clean.csv", encoding="utf-8")

    reg_agg = regs.groupby("event_id", as_index=False).agg(
        total_registrations=("registration_id", "count")
    )
    atts_w = atts.copy()
    atts_w["att_true"] = atts_w["is_attended"].eq(True).astype(int)
    att_agg = atts_w.groupby("event_id", as_index=False).agg(attended_count=("att_true", "sum"))
    fdbs_w = fdbs.copy()
    fdbs_w["pos"] = (fdbs_w["sentiment"] == "positive").astype(int)
    fdbs_w["neg"] = (fdbs_w["sentiment"] == "negative").astype(int)
    fdbs_w["unc"] = fdbs_w["sentiment"].isna().astype(int)
    fdb_agg = fdbs_w.groupby("event_id", as_index=False).agg(
        feedback_total=("feedback_id", "count"),
        positive_feedbacks=("pos", "sum"),
        negative_feedbacks=("neg", "sum"),
        unclassified_feedbacks=("unc", "sum"),
    )

    df = (
        events.merge(reg_agg, on="event_id", how="left")
        .merge(att_agg, on="event_id", how="left")
        .merge(fdb_agg, on="event_id", how="left")
    )
    if len(df) != len(events) or not df["event_id"].is_unique:
        raise AssertionError("Join duplication detected while building dashboard JSON!")

    for col in (
        "total_registrations",
        "attended_count",
        "feedback_total",
        "positive_feedbacks",
        "negative_feedbacks",
        "unclassified_feedbacks",
    ):
        df[col] = df[col].fillna(0).astype(int)

    df["classified_feedbacks"] = df["positive_feedbacks"] + df["negative_feedbacks"]
    df["collaborator_label"] = df["collaborator"].fillna("").replace("", STANDALONE_LABEL)
    df["scheduled_date"] = df["scheduled_at"].dt.strftime("%Y-%m-%d")
    df["month"] = df["scheduled_at"].dt.strftime("%Y-%m")
    df = df.sort_values(["scheduled_date", "event_id"]).reset_index(drop=True)

    event_records: list[dict[str, object]] = []
    for row in df.itertuples():
        target = int(row.target_participants)
        reg = int(row.total_registrations)
        att = int(row.attended_count)
        cls_fdb = int(row.classified_feedbacks)
        pos_fdb = int(row.positive_feedbacks)

        fill_r = safe_ratio(reg, target)
        att_r = None if row.status == "cancelled" else safe_ratio(att, reg)
        ach_r = safe_ratio(att, target)
        no_show_r = round(1.0 - att_r, 4) if att_r is not None else None
        pos_r = safe_ratio(pos_fdb, cls_fdb)

        event_records.append(
            {
                "event_id": row.event_id,
                "title": row.title,
                "theme": row.theme,
                "theme_label": THEME_LABELS.get(row.theme, row.theme),
                "location_type": row.location_type,
                "location_label": LOCATION_LABELS.get(row.location_type, row.location_type),
                "location_name": row.location_name,
                "collaborator": row.collaborator_label,
                "status": row.status,
                "scheduled_date": row.scheduled_date,
                "month": row.month,
                "target_participants": target,
                "total_registrations": reg,
                "attended_count": att,
                "feedback_total": int(row.feedback_total),
                "classified_feedbacks": cls_fdb,
                "positive_feedbacks": pos_fdb,
                "negative_feedbacks": int(row.negative_feedbacks),
                "unclassified_feedbacks": int(row.unclassified_feedbacks),
                "fill_rate": fill_r,
                "attendance_rate": att_r,
                "achievement_rate": ach_r,
                "no_show_rate": no_show_r,
                "positive_feedback_rate": pos_r,
            }
        )

    total_events = len(event_records)
    total_target = sum(e["target_participants"] for e in event_records)
    total_reg = sum(e["total_registrations"] for e in event_records)
    total_att = sum(e["attended_count"] for e in event_records)
    non_cancel_reg = sum(
        e["total_registrations"] for e in event_records if e["status"] != "cancelled"
    )
    non_cancel_att = sum(e["attended_count"] for e in event_records if e["status"] != "cancelled")
    fdb_total = sum(e["feedback_total"] for e in event_records)
    cls_total = sum(e["classified_feedbacks"] for e in event_records)
    pos_total = sum(e["positive_feedbacks"] for e in event_records)
    neg_total = sum(e["negative_feedbacks"] for e in event_records)
    unc_total = sum(e["unclassified_feedbacks"] for e in event_records)

    fill_all = safe_ratio(total_reg, total_target)
    att_all = safe_ratio(non_cancel_att, non_cancel_reg)
    ach_all = safe_ratio(total_att, total_target)
    noshow_all = round(1.0 - att_all, 4) if att_all is not None else None
    pos_all = safe_ratio(pos_total, cls_total)

    collabs_named = sorted(c for c in df["collaborator_label"].unique() if c != STANDALONE_LABEL)
    collaborators = [STANDALONE_LABEL, *collabs_named]

    return {
        "metadata": {
            "source_type": "synthetic",
            "contract_version": "1.2.0",
            "disclaimer": "DATA SIMULASI / SYNTHETIC (WBS 12.2.3) - Bukan data operasional aktual UMKM Javara.",
            "date_min": str(df["scheduled_date"].min()),
            "date_max": str(df["scheduled_date"].max()),
            "locations": [
                {"value": "javara_store_kemang", "label": "Javara Store Kemang"},
                {"value": "partner_location", "label": "Lokasi Mitra"},
            ],
            "themes": [{"value": k, "label": v} for k, v in THEME_LABELS.items()],
            "collaborators": collaborators,
        },
        "overall_unfiltered": {
            "total_events": total_events,
            "total_target_participants": total_target,
            "total_registrations": total_reg,
            "non_cancelled_registrations": non_cancel_reg,
            "total_attended": total_att,
            "non_cancelled_attended": non_cancel_att,
            "feedback_total": fdb_total,
            "classified_feedbacks": cls_total,
            "positive_feedbacks": pos_total,
            "negative_feedbacks": neg_total,
            "unclassified_feedbacks": unc_total,
            "fill_rate": fill_all,
            "attendance_rate": att_all,
            "achievement_rate": ach_all,
            "no_show_rate": noshow_all,
            "positive_feedback_rate": pos_all,
        },
        "events": event_records,
    }


def verify_against_eda_summary(payload: dict[str, object], eda_summary_path: Path | None) -> None:
    """Assert 100% numeric parity with WBS 5.3.2 overall_metrics_summary.csv if available."""
    overall = payload["overall_unfiltered"]
    if eda_summary_path is None or not eda_summary_path.is_file():
        return
    eda_df = pd.read_csv(eda_summary_path, encoding="utf-8")
    eda_map = dict(zip(eda_df["metric_name"], eda_df["pooled_aggregate_ratio"], strict=True))
    for key in (
        "fill_rate",
        "attendance_rate",
        "achievement_rate",
        "no_show_rate",
        "positive_feedback_rate",
    ):
        expected = round(float(eda_map[key]), 4)
        actual = overall[key]
        if actual != expected:
            raise AssertionError(
                f"Mismatch metric {key} vs WBS 5.3.2: dashboard={actual} vs eda={expected}"
            )


def main() -> int:
    """CLI entrypoint."""
    base_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Build WBS 5.4.1 dashboard_data.json")
    parser.add_argument("--data-dir", type=Path, default=None, help="Path to clean CSV directory")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=base_dir / "outputs" / "dashboard-prototype",
        help="Output directory for dashboard_data.json",
    )
    parser.add_argument(
        "--eda-summary",
        type=Path,
        default=None,
        help="Optional WBS 5.3.2 overall_metrics_summary.csv",
    )
    args = parser.parse_args()

    data_dir = args.data_dir if args.data_dir is not None else resolve_default_data_dir(base_dir)
    eda_summary = (
        args.eda_summary if args.eda_summary is not None else resolve_default_eda_summary(base_dir)
    )
    payload = build_dashboard_payload(data_dir)
    verify_against_eda_summary(payload, eda_summary)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_json = args.out_dir / "dashboard_data.json"
    json_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    out_json.write_text(json_text, encoding="utf-8", newline="\n")

    html_path = args.out_dir / "index.html"
    if html_path.is_file():
        compact_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
            "</", "<\\/"
        )
        html_src = html_path.read_text(encoding="utf-8")
        pattern = re.compile(
            r'(<script\s+id="dashboard-data-json"\s+type="application/json">).*?(</script>)',
            flags=re.DOTALL,
        )
        if not pattern.search(html_src):
            raise AssertionError(f"Placeholder script tag not found in {html_path}")
        html_updated = pattern.sub(
            lambda m: f"{m.group(1)}{compact_json}{m.group(2)}", html_src, count=1
        )
        html_path.write_text(html_updated, encoding="utf-8", newline="\n")
        print(f"Synced HTML : {html_path}")

    ov = payload["overall_unfiltered"]
    print("=== WBS 5.4.1 DASHBOARD PROTOTYPE DATA BUILDER ===")
    print(f"Saved JSON  : {out_json}")
    print(
        f"Events      : {ov['total_events']} | Target: {ov['total_target_participants']} | Reg: {ov['total_registrations']} | Attended: {ov['total_attended']} | Fdb: {ov['feedback_total']} (cls={ov['classified_feedbacks']}, pos={ov['positive_feedbacks']})"
    )
    print(
        f"KPI Ratios  : fill={ov['fill_rate']:.4f}, att={ov['attendance_rate']:.4f}, "
        f"ach={ov['achievement_rate']:.4f}, noshow={ov['no_show_rate']:.4f}, pos_fb={ov['positive_feedback_rate']:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
