"""
engine/compute_similarity_edges.py

Calculates the top 5 acoustically similar tracks for every single track in the 
database using their 33D Audio Embeddings, and injects them back into Neo4j
as explicit `[:SOUNDS_LIKE]` edges.

This allows the Aura Agent to perform multi-hop structural traversals for music
recommendations instantly, without invoking a runtime vector search.
"""

import os
import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

URI      = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

PARQUET_FILE = "data/processed/tracks.parquet"
BATCH_SIZE   = 2000
N_NEIGHBORS  = 6  # 1 for itself, 5 for the closest neighbors

def run_knn_and_upload(driver):
    print(f"[KNN] Loading tracks from {PARQUET_FILE}...")
    df = pd.read_parquet(PARQUET_FILE)
    
    # Extract the 33D embeddings
    emb_cols = [f"emb_{i}" for i in range(33)]
    X = df[emb_cols].values
    track_ids = df['trackId'].values

    print(f"[KNN] Computing {N_NEIGHBORS-1} nearest neighbors for {len(X)} tracks...")
    # Use cosine distance to match the Neo4j vector index logic
    nn = NearestNeighbors(n_neighbors=N_NEIGHBORS, metric='cosine', n_jobs=-1)
    nn.fit(X)
    
    distances, indices = nn.kneighbors(X)

    print("[KNN] Building edge list...")
    edges = []
    # indices[i][0] is the track itself (distance=0.0). We skip it.
    for i in range(len(track_ids)):
        source_id = track_ids[i]
        for j in range(1, N_NEIGHBORS):
            target_id = track_ids[indices[i][j]]
            # Convert cosine distance to cosine similarity score
            score = float(1.0 - distances[i][j])
            edges.append({
                "source": str(source_id),
                "target": str(target_id),
                "score": round(score, 4)
            })

    print(f"[KNN] Generated {len(edges)} [:SOUNDS_LIKE] edges.")

    with driver.session() as session:
        print("[NEO4J] Wiping existing [:SOUNDS_LIKE] edges to ensure idempotency...")
        session.run("MATCH ()-[r:SOUNDS_LIKE]->() DELETE r")
        
        print(f"[NEO4J] Batch uploading edges to Aura (batch size = {BATCH_SIZE})...")
        total_written = 0
        for i in range(0, len(edges), BATCH_SIZE):
            batch = edges[i : i + BATCH_SIZE]
            session.run("""
                UNWIND $batch AS row
                MATCH (t1:Track {id: row.source})
                MATCH (t2:Track {id: row.target})
                MERGE (t1)-[r:SOUNDS_LIKE]->(t2)
                SET r.score = row.score
            """, batch=batch)
            total_written += len(batch)
            print(f"  {min(total_written, len(edges)):>7} / {len(edges)} edges uploaded...", end="\r")
        
        print("\n[NEO4J] Upload complete.")
        
        # Verify
        res = session.run("MATCH ()-[r:SOUNDS_LIKE]->() RETURN count(r) AS n")
        print(f"[VERIFY] Total [:SOUNDS_LIKE] edges in graph: {res.single()['n']}")


def main():
    print("[INIT] Connecting to Neo4j Aura...")
    driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
    driver.verify_connectivity()
    print("[INIT] Connected successfully.\n")

    try:
        run_knn_and_upload(driver)
        print("\n[SUCCESS] Graph Upgrade Complete. [:SOUNDS_LIKE] edges are live.")
    finally:
        driver.close()

if __name__ == "__main__":
    main()
