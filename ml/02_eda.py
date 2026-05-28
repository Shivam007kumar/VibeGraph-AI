"""
ml/02_eda.py

Exploratory Data Analysis on the consolidated acoustic embedding dataset.
Analyzes embedding distributions, genre spread, artist diversity, and
spectral brightness to validate feature engineering quality.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns

import os
import ast
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns

PARQUET_FILE = "data/processed/tracks.parquet"
OUTPUT_DIR = "ml/outputs"

def parse_primary_genre(raw: str) -> str:
    """Extracts the first genre_title from the FMA raw JSON genre string."""
    try:
        if not isinstance(raw, str) or raw in ("", "Unknown", "nan"):
            return "Unknown"
        parsed = ast.literal_eval(raw)
        if isinstance(parsed, list) and len(parsed) > 0:
            return parsed[0].get("genre_title", "Unknown")
        return "Unknown"
    except Exception:
        # Fallback: regex extract
        match = re.search(r"'genre_title':\s*'([^']+)'", str(raw))
        return match.group(1) if match else "Unknown"

def run_eda():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("[EDA] Loading consolidated dataset...")
    df = pd.read_parquet(PARQUET_FILE)
    emb_cols = [c for c in df.columns if c.startswith("emb_")]
    embeddings = df[emb_cols].values

    print(f"[EDA] Dataset shape: {df.shape}")
    print(f"[EDA] Embedding dimensions: {len(emb_cols)}")

    # Parse clean genre titles from raw FMA JSON strings
    df["genre_clean"] = df["genreName"].apply(parse_primary_genre)

    print("\n--- [ DATASET OVERVIEW ] ---")
    print(f"Total Tracks       : {len(df):,}")
    print(f"Unique Artists     : {df['artistName'].nunique():,}")
    print(f"Unique Genres      : {df['genre_clean'].nunique():,}")
    print(f"Bright Tracks      : {(df['sonicTraits'].str.contains('Brightness', na=False)).sum():,}")

    print("\n--- [ TOP 10 GENRES ] ---")
    print(df['genre_clean'].value_counts().head(10).to_string())

    print("\n--- [ TOP 10 ARTISTS (by track count) ] ---")
    print(df['artistName'].value_counts().head(10).to_string())

    # --- Visualization ---
    sns.set_theme(style="dark", palette="muted")
    fig = plt.figure(figsize=(20, 14), facecolor="#0d1117")
    fig.suptitle("VibeGraph AI — Acoustic Embedding EDA", fontsize=20, color="white", y=0.98)
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

    # 1. Genre distribution (top 20)
    ax1 = fig.add_subplot(gs[0, :2])
    top_genres = df['genre_clean'].value_counts().head(20)
    bars = ax1.barh(top_genres.index[::-1], top_genres.values[::-1],
                    color=sns.color_palette("viridis", 20))
    ax1.set_facecolor("#161b22")
    ax1.set_title("Top 20 Genres by Track Count", color="white", fontsize=13)
    ax1.tick_params(colors="white")
    ax1.spines[:].set_color("#30363d")

    # 2. Spectral centroid (emb_32 is normalized centroid) distribution
    ax2 = fig.add_subplot(gs[0, 2])
    ax2.hist(embeddings[:, 32], bins=60, color="#58a6ff", edgecolor="none", alpha=0.85)
    ax2.set_facecolor("#161b22")
    ax2.set_title("Spectral Centroid Distribution", color="white", fontsize=13)
    ax2.set_xlabel("Normalized Value", color="#8b949e")
    ax2.tick_params(colors="white")
    ax2.spines[:].set_color("#30363d")

    # 3. MFCC mean values (emb_0 to emb_19)
    ax3 = fig.add_subplot(gs[1, 0])
    mfcc_means = embeddings[:, :20].mean(axis=0)
    ax3.bar(range(20), mfcc_means, color="#3fb950", edgecolor="none")
    ax3.set_facecolor("#161b22")
    ax3.set_title("Mean MFCC Coefficients (emb_0–19)", color="white", fontsize=13)
    ax3.set_xlabel("Coefficient Index", color="#8b949e")
    ax3.tick_params(colors="white")
    ax3.spines[:].set_color("#30363d")

    # 4. Chroma mean values (emb_20 to emb_31)
    ax4 = fig.add_subplot(gs[1, 1])
    pitch_classes = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
    chroma_means = embeddings[:, 20:32].mean(axis=0)
    ax4.bar(pitch_classes, chroma_means, color="#f78166", edgecolor="none")
    ax4.set_facecolor("#161b22")
    ax4.set_title("Mean Chroma (Harmonic Footprint)", color="white", fontsize=13)
    ax4.set_xlabel("Pitch Class", color="#8b949e")
    ax4.tick_params(colors="white")
    ax4.spines[:].set_color("#30363d")

    # 5. Embedding L2 norm distribution via KDE (avoids bin-range issues on tight normalized data)
    ax5 = fig.add_subplot(gs[1, 2])
    norms = np.linalg.norm(embeddings, axis=1)
    sns.kdeplot(norms, ax=ax5, color="#bc8cff", fill=True, alpha=0.6, linewidth=2)
    ax5.axvline(float(np.mean(norms)), color="#f78166", linestyle="--", linewidth=1.5,
                label=f"Mean = {np.mean(norms):.6f}")
    ax5.legend(facecolor="#161b22", labelcolor="white", fontsize=9)
    ax5.set_facecolor("#161b22")
    ax5.set_title("Embedding L2 Norm Distribution\n(Expected ≈ 1.0 if normalized)", color="white", fontsize=13)
    ax5.set_xlabel("L2 Norm", color="#8b949e")
    ax5.tick_params(colors="white")
    ax5.spines[:].set_color("#30363d")

    output_path = os.path.join(OUTPUT_DIR, "eda_report.png")
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    print(f"\n[SUCCESS] EDA report saved to: {output_path}")

if __name__ == "__main__":
    run_eda()
