"""
ml/03_clustering.py

Applies K-Means and DBSCAN clustering to the 33-dimensional acoustic embedding space.
Uses PCA for pre-processing and evaluates cluster quality via Silhouette Score
and Davies-Bouldin Index to validate that the embeddings capture meaningful acoustic structure.
"""
import os
import json
import ast
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.preprocessing import LabelEncoder

PARQUET_FILE = "data/processed/tracks.parquet"
OUTPUT_DIR = "ml/outputs"
RESULTS_FILE = os.path.join(OUTPUT_DIR, "clustering_results.json")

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

def run_clustering():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("[CLUSTER] Loading dataset...")
    df = pd.read_parquet(PARQUET_FILE)
    emb_cols = [c for c in df.columns if c.startswith("emb_")]
    X = df[emb_cols].values.astype(np.float32)

    print(f"[CLUSTER] Embedding matrix shape: {X.shape}")

    # Parse clean genre titles from raw FMA JSON strings
    df["genre_clean"] = df["genreName"].apply(parse_primary_genre)

    # --- PCA Reduction for Clustering ---
    print("[CLUSTER] Reducing to 15 principal components for clustering...")
    pca_cluster = PCA(n_components=15, random_state=42)
    X_pca = pca_cluster.fit_transform(X)
    variance_explained = pca_cluster.explained_variance_ratio_.sum()
    print(f"[CLUSTER] Variance retained by 15 PCs: {variance_explained:.2%}")

    # --- K-Means: Elbow Method ---
    print("\n[CLUSTER] Running K-Means elbow analysis (k = 5 to 50)...")
    k_range = range(5, 51, 5)
    inertias = []
    silhouette_scores = []

    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init="auto", max_iter=200)
        labels = km.fit_predict(X_pca)
        inertias.append(km.inertia_)
        sil = silhouette_score(X_pca, labels, sample_size=5000, random_state=42)
        silhouette_scores.append(sil)
        print(f"  k={k:3d} | Inertia: {km.inertia_:,.0f} | Silhouette: {sil:.4f}")

    best_k_idx = int(np.argmax(silhouette_scores))
    best_k = list(k_range)[best_k_idx]
    print(f"\n[CLUSTER] Optimal K by Silhouette Score: k={best_k}")

    # --- Final K-Means with Best K ---
    print(f"\n[CLUSTER] Fitting final K-Means model (k={best_k})...")
    final_km = KMeans(n_clusters=best_k, random_state=42, n_init="auto", max_iter=300)
    km_labels = final_km.fit_predict(X_pca)
    df["km_cluster"] = km_labels

    final_sil = silhouette_score(X_pca, km_labels, sample_size=8000, random_state=42)
    final_dbi = davies_bouldin_score(X_pca, km_labels)
    print(f"  Silhouette Score : {final_sil:.4f}  (higher is better, >0.2 = meaningful structure)")
    print(f"  Davies-Bouldin   : {final_dbi:.4f}  (lower is better, <1.0 = well-separated)")

    # --- Genre Purity per Cluster ---
    print("\n[CLUSTER] Analyzing genre purity per cluster...")
    cluster_genre_summary = []
    for cid in sorted(df["km_cluster"].unique()):
        cluster_df = df[df["km_cluster"] == cid]
        top_genre = cluster_df["genre_clean"].value_counts().idxmax()
        top_count = cluster_df["genre_clean"].value_counts().max()
        purity = top_count / len(cluster_df)
        cluster_genre_summary.append({
            "cluster": int(cid),
            "size": len(cluster_df),
            "dominant_genre": top_genre,
            "genre_purity": round(purity, 4)
        })
        print(f"  Cluster {cid:3d}: {len(cluster_df):5d} tracks | Dominant: {top_genre:30s} | Purity: {purity:.2%}")

    # --- DBSCAN ---
    print("\n[CLUSTER] Running DBSCAN for density-based cluster discovery...")
    dbscan = DBSCAN(eps=0.5, min_samples=10, n_jobs=-1)
    db_labels = dbscan.fit_predict(X_pca)
    n_clusters_db = len(set(db_labels)) - (1 if -1 in db_labels else 0)
    n_noise = (db_labels == -1).sum()
    print(f"  DBSCAN Clusters Found: {n_clusters_db}")
    print(f"  Noise Points (outliers): {n_noise} ({n_noise/len(df):.1%} of dataset)")
    df["db_cluster"] = db_labels

    # --- Save Results ---
    results = {
        "pca_variance_explained": float(variance_explained),
        "optimal_k": best_k,
        "kmeans_silhouette": float(final_sil),
        "kmeans_davies_bouldin": float(final_dbi),
        "dbscan_clusters": n_clusters_db,
        "dbscan_noise_ratio": float(n_noise / len(df)),
        "cluster_genre_summary": cluster_genre_summary
    }
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    # Save enriched parquet with cluster labels
    df.to_parquet(PARQUET_FILE.replace(".parquet", "_clustered.parquet"), index=False)

    # --- Elbow Curve Visualization ---
    sns.set_theme(style="dark")
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor="#0d1117")
    fig.suptitle("VibeGraph AI — K-Means Cluster Analysis", color="white", fontsize=16)

    ax1 = axes[0]
    ax1.plot(list(k_range), inertias, color="#58a6ff", marker="o", linewidth=2)
    ax1.set_facecolor("#161b22")
    ax1.set_title("Elbow Curve (Inertia vs K)", color="white")
    ax1.set_xlabel("Number of Clusters (K)", color="#8b949e")
    ax1.set_ylabel("Inertia", color="#8b949e")
    ax1.axvline(x=best_k, color="#f78166", linestyle="--", label=f"Optimal K={best_k}")
    ax1.legend(facecolor="#161b22", labelcolor="white")
    ax1.tick_params(colors="white")
    ax1.spines[:].set_color("#30363d")

    ax2 = axes[1]
    ax2.plot(list(k_range), silhouette_scores, color="#3fb950", marker="o", linewidth=2)
    ax2.set_facecolor("#161b22")
    ax2.set_title("Silhouette Score vs K", color="white")
    ax2.set_xlabel("Number of Clusters (K)", color="#8b949e")
    ax2.set_ylabel("Silhouette Score", color="#8b949e")
    ax2.axvline(x=best_k, color="#f78166", linestyle="--", label=f"Best K={best_k}")
    ax2.legend(facecolor="#161b22", labelcolor="white")
    ax2.tick_params(colors="white")
    ax2.spines[:].set_color("#30363d")

    out = os.path.join(OUTPUT_DIR, "clustering_elbow.png")
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    print(f"\n[SUCCESS] Clustering report saved to: {out}")
    print(f"[SUCCESS] Results JSON saved to: {RESULTS_FILE}")

if __name__ == "__main__":
    run_clustering()
