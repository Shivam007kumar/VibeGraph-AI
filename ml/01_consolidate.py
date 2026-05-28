"""
ml/01_consolidate.py

Reads all staged batch JSON files from data/archive/ and consolidates
them into a single, columnar Parquet file for efficient downstream ML consumption.
"""
import os
import glob
import json
import numpy as np
import pandas as pd

ARCHIVE_DIR = "data/archive"
OUTPUT_DIR = "data/processed"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "tracks.parquet")

def consolidate():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("[CONSOLIDATE] Scanning archive for batch files...")
    batch_files = sorted(glob.glob(f"{ARCHIVE_DIR}/batch_*.json"))

    if not batch_files:
        print("[ERROR] No batch files found in data/archive/")
        return

    print(f"[CONSOLIDATE] Found {len(batch_files)} batch files. Loading into memory...")

    records = []
    for fp in batch_files:
        with open(fp, "r") as f:
            records.extend(json.load(f))

    print(f"[CONSOLIDATE] Total records loaded: {len(records)}")

    df = pd.DataFrame(records)

    # Explode the 33D embedding list into named columns (emb_0 ... emb_32)
    embedding_matrix = np.array(df["embedding"].tolist(), dtype=np.float32)
    emb_cols = [f"emb_{i}" for i in range(embedding_matrix.shape[1])]
    emb_df = pd.DataFrame(embedding_matrix, columns=emb_cols)

    # Drop raw embedding list, merge named columns
    df = df.drop(columns=["embedding"])
    df = pd.concat([df.reset_index(drop=True), emb_df], axis=1)

    # Normalize sonicTraits list to a comma-separated string for parquet compatibility
    df["sonicTraits"] = df["sonicTraits"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))

    print(f"[CONSOLIDATE] Schema: {list(df.columns)}")
    print(f"[CONSOLIDATE] Shape: {df.shape}")
    print(df[["trackId", "title", "artistName", "genreName"]].head(5))

    df.to_parquet(OUTPUT_FILE, index=False)
    print(f"\n[SUCCESS] Consolidated dataset saved to: {OUTPUT_FILE}")
    print(f"          File size: {os.path.getsize(OUTPUT_FILE) / (1024 * 1024):.1f} MB")

if __name__ == "__main__":
    consolidate()
