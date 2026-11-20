"""
Script Pembersihan Data (Data Cleaning) dan Pencatatan Log - WBS 5.2.2
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (Data Science Specialist)
"""

import os
import csv
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
os.makedirs(CLEAN_DIR, exist_ok=True)

cleaning_logs = []
log_id_counter = 1

def log_action(table_name, record_id, column_name, anomaly_type, action_taken, old_val, new_val):
    global log_id_counter
    cleaning_logs.append({
        "log_id": f"LOG-{log_id_counter:04d}",
        "timestamp": "2026-11-26T10:00:00Z",
        "table_name": table_name,
        "record_id": record_id,
        "column_name": column_name,
        "anomaly_type": anomaly_type,
        "action_taken": action_taken,
        "old_value": str(old_val),
        "new_value": str(new_val)
    })
    log_id_counter += 1

def load_csv(filename):
    path = os.path.join(RAW_DIR, filename)
    with open(path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)

def save_csv(filename, fieldnames, data):
    path = os.path.join(CLEAN_DIR, filename)
    with open(path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"-> Berhasil menyimpan {len(data)} baris bersih ke {path}")

def run_cleaning_pipeline():
    print("=" * 60)
    print("MENJALANKAN PIPELINE PEMBERSIHAN DATA (DATA CLEANING) - WBS 5.2.2")
    print("Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("=" * 60)

    # 1. Cleaning Events
    headers_ev, raw_events = load_csv("events_raw.csv")
    clean_events = []
    seen_events = set()
    
    for ev in raw_events:
        if ev["event_id"] in seen_events:
            log_action("events", ev["event_id"], "ALL", "Duplicate Primary Key", "Drop duplicate record", ev, "DROPPED")
            continue
        seen_events.add(ev["event_id"])
        
        # Normalisasi nama lokasi
        if ev["location_type"] in ["javara store kemang", "Javara Kemang"]:
            old = ev["location_type"]
            ev["location_type"] = "Javara Store Kemang"
            log_action("events", ev["event_id"], "location_type", "Inconsistent Location Category", "Standardize to Javara Store Kemang", old, ev["location_type"])
        elif ev["location_type"] == "MITRA CAFE":
            old = ev["location_type"]
            ev["location_type"] = "Lokasi Mitra"
            log_action("events", ev["event_id"], "location_type", "Inconsistent Location Category", "Standardize to Lokasi Mitra", old, ev["location_type"])
            
        clean_events.push if False else clean_events.append(ev)

    # 2. Cleaning Registrations
    headers_reg, raw_regs = load_csv("registrations_raw.csv")
    clean_regs = []
    seen_regs = set()
    seen_contacts_per_event = set()
    
    for reg in raw_regs:
        if reg["registration_id"] in seen_regs:
            log_action("registrations", reg["registration_id"], "ALL", "Duplicate Primary Key", "Drop duplicate record", reg, "DROPPED")
            continue
            
        key = f"{reg['event_id']}_{reg['user_contact']}"
        if key in seen_contacts_per_event:
            log_action("registrations", reg["registration_id"], "user_contact", "Duplicate RSVP on same event", "Drop duplicate registration", reg["user_contact"], "DROPPED")
            continue
            
        seen_regs.add(reg["registration_id"])
        seen_contacts_per_event.add(key)
        clean_regs.append(reg)

    # 3. Cleaning Attendances
    headers_att, raw_atts = load_csv("attendances_raw.csv")
    clean_atts = []
    event_sched_map = {e["event_id"]: e["schedule"] for e in clean_events}
    
    for att in raw_atts:
        if att["is_attended"] == "true" and not att["attended_at"]:
            sched = event_sched_map.get(att["event_id"], "2026-03-15T10:00:00Z")
            log_action("attendances", att["attendance_id"], "attended_at", "Missing check-in timestamp", "Impute with event schedule", "NULL", sched)
            att["attended_at"] = sched
        clean_atts.append(att)

    # 4. Cleaning Feedbacks
    headers_fdb, raw_fdbs = load_csv("feedbacks_raw.csv")
    clean_fdbs = list(raw_fdbs)

    # Simpan dataset bersih
    save_csv("events_clean.csv", headers_ev, clean_events)
    save_csv("registrations_clean.csv", headers_reg, clean_regs)
    save_csv("attendances_clean.csv", headers_att, clean_atts)
    save_csv("feedbacks_clean.csv", headers_fdb, clean_fdbs)

    # Simpan cleaning log
    log_headers = ["log_id", "timestamp", "table_name", "record_id", "column_name", "anomaly_type", "action_taken", "old_value", "new_value"]
    save_csv("cleaning_log.csv", log_headers, cleaningLogs if False else cleaning_logs)

    print("\n" + "=" * 60)
    print(f"PEMBERSIHAN SUKSES! Total {len(cleaning_logs)} tindakan tercatat di cleaning_log.csv.")
    print("=" * 60)

if __name__ == "__main__":
    run_cleaning_pipeline()
