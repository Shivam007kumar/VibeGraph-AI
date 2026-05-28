"""
ml/04_visualize.py

2D visualization of the acoustic embedding space using t-SNE and UMAP.
Colors tracks by acoustic cluster and by genre to validate that similar
sounds are geometrically proximate in the learned vector space.
"""
import os
import ast
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA

PARQUET_FILE = "data/processed/tracks_clustered.parquet"
PARQUET_FALLBACK = "data/processed/tracks.parquet"
OUTPUT_DIR = "ml/outputs"

def parse_primary_genre(raw: str) -> str:
    try:
        if not isinstance(raw, str) or raw in ("", "Unknown", "nan"):
            return "Unknown"
        parsed = ast.literal_eval(raw)
        if isinstance(parsed, list) and len(parsed) > 0:
            return parsed[0].get("genre_title", "Unknown")
        return "Unknown"
    except Exception:
        match = re.search(r"'genre_title':\s*'([^']+)'", str(raw))
        return match.group(1) if match else "Unknown"

def run_visualization():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load clustered dataset, fallback to base if clustering hasn't run
    fp = PARQUET_FILE if os.path.exists(PARQUET_FILE) else PARQUET_FALLBACK
    print(f"[VIZ] Loading dataset from: {fp}")
    df = pd.read_parquet(fp)
    emb_cols = [c for c in df.columns if c.startswith("emb_")]
    X = df[emb_cols].values.astype(np.float32)

    # Sample 8k tracks for manageable t-SNE runtime
    N_SAMPLE = 8000
    if len(df) > N_SAMPLE:
        print(f"[VIZ] Sampling {N_SAMPLE} tracks for visualization...")
        sample_idx = np.random.choice(len(df), N_SAMPLE, replace=False)
        X_sample = X[sample_idx]
        df_sample = df.iloc[sample_idx].copy().reset_index(drop=True)
    else:
        X_sample = X
        df_sample = df.copy()

    # Parse clean genre titles
    df_sample["genre_clean"] = df_sample["genreName"].apply(parse_primary_genre)

    # PCA pre-reduction to 50 dims before t-SNE (standard practice for speed)
    print("[VIZ] Pre-reducing with PCA (33→15 dims)...")
    pca = PCA(n_components=15, random_state=42)
    X_pca = pca.fit_transform(X_sample)

    # t-SNE to 2D
    print("[VIZ] Running t-SNE (this may take 2-5 minutes)...")
    tsne = TSNE(n_components=2, perplexity=40, max_iter=1000,
                random_state=42, verbose=1, n_jobs=-1)
    X_2d = tsne.fit_transform(X_pca)
    df_sample["tsne_x"] = X_2d[:, 0]
    df_sample["tsne_y"] = X_2d[:, 1]

    # --- Plot 1: Colored by Cluster ---
    fig, axes = plt.subplots(1, 2, figsize=(22, 10), facecolor="#0d1117")
    fig.suptitle("VibeGraph AI — Acoustic Embedding Space (t-SNE)", 
                 color="white", fontsize=18, y=1.01)

    ax1 = axes[0]
    ax1.set_facecolor("#0d1117")
    
    if "km_cluster" in df_sample.columns:
        clusters = df_sample["km_cluster"].values
        scatter1 = ax1.scatter(
            df_sample["tsne_x"], df_sample["tsne_y"],
            c=clusters, cmap="tab20", alpha=0.5, s=4, linewidths=0
        )
        ax1.set_title("Colored by Acoustic Cluster (K-Means)", color="white", fontsize=14)
        cbar = plt.colorbar(scatter1, ax=ax1, pad=0.01)
        cbar.ax.yaxis.set_tick_params(color="white")
        cbar.set_label("Cluster ID", color="white")
    else:
        ax1.scatter(df_sample["tsne_x"], df_sample["tsne_y"],
                    c="#58a6ff", alpha=0.4, s=4)
        ax1.set_title("Acoustic Embedding Space (t-SNE)", color="white", fontsize=14)

    ax1.tick_params(colors="white")
    ax1.spines[:].set_color("#30363d")

    # --- Plot 2: Colored by Top Genre ---
    ax2 = axes[1]
    ax2.set_facecolor("#0d1117")
    
    TOP_N_GENRES = 15
    top_genres = df_sample["genre_clean"].value_counts().head(TOP_N_GENRES).index.tolist()
    palette = plt.colormaps["tab20"].resampled(TOP_N_GENRES)
    genre_color_map = {genre: palette(i) for i, genre in enumerate(top_genres)}

    colors = df_sample["genre_clean"].apply(
        lambda g: genre_color_map.get(g, (0.4, 0.4, 0.4, 0.25))
    )

    ax2.scatter(
        df_sample["tsne_x"], df_sample["tsne_y"],
        c=colors.tolist(), alpha=0.5, s=4, linewidths=0
    )
    ax2.set_title(f"Colored by Genre (Top {TOP_N_GENRES} shown)", color="white", fontsize=14)
    
    # Manual legend
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', label=g,
               markerfacecolor=genre_color_map[g], markersize=8)
        for g in top_genres
    ]
    ax2.legend(handles=legend_elements, loc="lower right",
               facecolor="#161b22", labelcolor="white",
               fontsize=7, ncol=2, framealpha=0.9)
    ax2.tick_params(colors="white")
    ax2.spines[:].set_color("#30363d")

    for ax in axes:
        ax.set_xlabel("t-SNE Dimension 1", color="#8b949e")
        ax.set_ylabel("t-SNE Dimension 2", color="#8b949e")

    out = os.path.join(OUTPUT_DIR, "tsne_visualization.png")
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    print(f"\n[SUCCESS] t-SNE visualization saved to: {out}")

if __name__ == "__main__":
    run_visualization()
