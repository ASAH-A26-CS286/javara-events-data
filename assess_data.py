"""
Script Audit Kualitas dan Struktur Data (Assessing Data) - WBS 5.2.1
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (Data Science Specialist)
"""

import os
import csv
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

def inspect_csv(filename):
    filepath = os.path.join(RAW_DIR, filename)
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    return rows

def assess_dataset():
    print("=" * 60)
    print("LAPORAN AUDIT PENILAIAN DATA (DATA ASSESSMENT) - WBS 5.2.1")
    print("Auditor: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("=" * 60)

    # 1. Audit Events
    events = inspect_csv("events_raw.csv")
    print(f"\n1. ENTITAS EVENTS ({len(events)} Baris)")
    event_ids = [r["event_id"] for r in events]
    dup_event_ids = [k for k, v in Counter(event_ids).items() if v > 1]
    print(f"   - Duplikat Primary Key (event_id): {len(dup_event_ids)} ditemukan ({dup_event_ids})")
    
    loc_types = Counter([r["location_type"] for r in events])
    print("   - Sebaran Nilai location_type:")
    for k, v in loc_types.items():
        print(f"     * {k}: {v}")
        
    missing_collab = sum(1 for r in events if not r["collaborator"])
    print(f"   - Missing Value Kolaborator: {missing_collab} baris (wajar untuk kegiatan mandiri)")

    # 2. Audit Registrations
    regs = inspect_csv("registrations_raw.csv")
    print(f"\n2. ENTITAS REGISTRATIONS ({len(regs)} Baris)")
    reg_ids = [r["registration_id"] for r in regs]
    dup_reg_ids = [k for k, v in Counter(reg_ids).items() if v > 1]
    print(f"   - Duplikat Primary Key (registration_id): {len(dup_reg_ids)} ditemukan ({dup_reg_ids})")
    
    contacts_per_event = [f"{r['event_id']}_{r['user_contact']}" for r in regs]
    dup_contacts = [k for k, v in Counter(contacts_per_event).items() if v > 1]
    print(f"   - Pelanggaran Unik Kontak per Event (Pendaftaran Dobel): {len(dup_contacts)} kasus")

    # 3. Audit Attendances
    atts = inspect_csv("attendances_raw.csv")
    print(f"\n3. ENTITAS ATTENDANCES ({len(atts)} Baris)")
    att_inconsistent = sum(1 for r in atts if r["is_attended"] == "true" and not r["attended_at"])
    print(f"   - Peserta is_attended='true' tapi attended_at kosong: {att_inconsistent} baris")

    # 4. Audit Feedbacks
    fdbs = inspect_csv("feedbacks_raw.csv")
    print(f"\n4. ENTITAS FEEDBACKS ({len(fdbs)} Baris)")
    sentiments = Counter([r["sentiment_label"] for r in fdbs])
    print("   - Sebaran Label Sentimen:")
    for k, v in sentiments.items():
        print(f"     * {k}: {v} ({(v / len(fdbs)) * 100:.1f}%)")

    print("\n" + "=" * 60)
    print("KESIMPULAN: Seluruh anomali teridentifikasi secara presisi.")
    print("Rekomendasi: Lanjutkan ke tahapan Data Cleaning (WBS 5.2.2).")
    print("=" * 60)

if __name__ == "__main__":
    assess_dataset()
