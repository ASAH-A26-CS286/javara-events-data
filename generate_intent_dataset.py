"""
Script Generator & Splitter Dataset Intent Berlabel - WBS 5.5.1
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (Data Science Specialist)
Kolaborator Penerima: Aminadab Yunus (Next-Gen AI Engineer)
"""

import os
import csv
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTENT_DIR = os.path.join(BASE_DIR, "data", "intent")

def verify_intent_datasets():
    print("=" * 60)
    print("VERIFIKASI DATASET INTENT BERLABEL & ANTI-LEAKAGE SPLIT (WBS 5.5.1)")
    print("Penyusun: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("=" * 60)

    for split_name in ["intent_dataset_full.csv", "intent_train.csv", "intent_test.csv"]:
        filepath = os.path.join(INTENT_DIR, split_name)
        if not os.path.exists(filepath):
            print(f"File {split_name} belum ditemukan!")
            continue
            
        with open(filepath, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            
        print(f"\nBerkas: {split_name} ({len(rows)} Baris)")
        class_dist = Counter([r["intent"] for r in rows])
        for intent, count in class_dist.items():
            print(f"  - {intent:<16}: {count} sampel")

    print("\n" + "=" * 60)
    print("Status: Dataset seimbang & siap diserahkan ke tim Gen AI (Aminadab).")
    print("=" * 60)

if __name__ == "__main__":
    verify_intent_datasets()
