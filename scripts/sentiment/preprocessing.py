"""Preprocessing teks dan audit dataset sentimen bebas kebocoran data (WBS 9.1.1)."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "sentiment"
VALID_SENTIMENTS = {"positive", "negative"}
REQUIRED_COLUMNS = ["text", "sentiment", "cluster_id", "feedback_id"]


def normalize(text: str) -> str:
    """Menurunkan huruf (lowercase) dan menormalisasi spasi berlebih."""
    return " ".join(str(text).lower().split())


def load_datasets(
    data_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Memuat dan memvalidasi full/train/test CSV tanpa kebocoran klaster atau teks."""
    base_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR
    frames = [pd.read_csv(base_dir / f"feedback_{name}.csv") for name in ("full", "train", "test")]
    for df in frames:
        missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        if df[REQUIRED_COLUMNS].isna().any().any():
            raise ValueError("Missing required value")
        df["text"] = df["text"].map(normalize)
        if (df["text"] == "").any() or not set(df["sentiment"]).issubset(VALID_SENTIMENTS):
            raise ValueError("Invalid text or label")
        if df.groupby("text")["sentiment"].nunique().max() > 1:
            raise ValueError("Conflicting labels")

    full, train, test = frames
    if set(train["cluster_id"]) & set(test["cluster_id"]):
        raise ValueError("Cluster leakage detected between train and test")
    if set(train["text"]) & set(test["text"]):
        raise ValueError("Exact text leakage detected between train and test")
    if set(train["feedback_id"]) & set(test["feedback_id"]):
        raise ValueError("Duplicate feedback_id detected between train and test")
    if set(full["feedback_id"]) != (set(train["feedback_id"]) | set(test["feedback_id"])):
        raise ValueError("Full dataset feedback_id does not match union of train and test")
    return full, train, test


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit dan validasi preprocessing sentimen.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Direktori berisi feedback_full.csv, feedback_train.csv, dan feedback_test.csv.",
    )
    args = parser.parse_args(argv)
    for name, frame in zip(("full", "train", "test"), load_datasets(args.data_dir), strict=True):
        print(name, len(frame), frame["sentiment"].value_counts().to_dict())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
