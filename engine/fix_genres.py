"""
engine/fix_genres.py

Rebuilds the Genre layer of the Neo4j Aura graph with clean genre names.

The original ETL stored raw FMA JSON strings as Genre node names.
This script:
  1. Wipes all Genre nodes and IN_GENRE relationships from the graph.
  2. Reads clean genre data from the consolidated parquet file.
  3. Re-creates Genre nodes and IN_GENRE relationships using MERGE.
     The UNIQUENESS constraint on Genre.name handles deduplication automatically.

No audio re-processing required. Track and Artist nodes are untouched.
"""

import ast
import re
import os
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

URI      = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

PARQUET_FILE = "data/processed/tracks.parquet"
BATCH_SIZE   = 200


def parse_genres(raw: str) -> list:
    """
    Parse the raw FMA JSON genre string into a list of clean genre titles.
    Handles both single-genre and multi-genre tracks.
    Returns ['Unknown'] if parsing fails.
    """
    try:
        if not isinstance(raw, str) or raw.strip() in ("", "Unknown", "nan", "[]"):
            return ["Unknown"]
        parsed = ast.literal_eval(raw)
        if isinstance(parsed, list) and len(parsed) > 0:
            titles = [g.get("genre_title", "Unknown") for g in parsed if isinstance(g, dict)]
            return [t for t in titles if t] or ["Unknown"]
        return ["Unknown"]
    except Exception:
        match = re.search(r"'genre_title':\s*'([^']+)'", str(raw))
        return [match.group(1)] if match else ["Unknown"]


def run_fix(driver):

    # --- Step 1: Load parquet ---
    print(f"[FIX] Loading track data from {PARQUET_FILE}...")
    df = pd.read_parquet(PARQUET_FILE, columns=["trackId", "genreName"])
    print(f"[FIX] {len(df)} tracks loaded.")

    # Expand multi-genre tracks into flat rows: [{trackId, genreName}, ...]
    rows = []
    for _, row in df.iterrows():
        for genre in parse_genres(row["genreName"]):
            rows.append({"trackId": str(row["trackId"]), "genreName": genre})

    print(f"[FIX] {len(rows)} track-genre pairs to rebuild.")

    with driver.session() as session:

        # --- Step 2: Wipe all Genre nodes and IN_GENRE edges ---
        print("[FIX] Removing all existing Genre nodes and IN_GENRE relationships...")
        session.run("MATCH (g:Genre) DETACH DELETE g")
        print("[FIX] Genre layer cleared.")

        # --- Step 3: Rebuild using MERGE in batches ---
        print(f"[FIX] Rebuilding Genre nodes and IN_GENRE edges (batch size={BATCH_SIZE})...")
        total = 0
        for i in range(0, len(rows), BATCH_SIZE):
            batch = rows[i : i + BATCH_SIZE]
            session.run(
                """
                UNWIND $batch AS row
                MATCH (t:Track {id: row.trackId})
                MERGE (g:Genre {name: row.genreName})
                MERGE (t)-[:IN_GENRE]->(g)
                """,
                batch=batch,
            )
            total += len(batch)
            print(f"  {min(total, len(rows)):>6} / {len(rows)} pairs written...", end="\r")

        print(f"\n[FIX] Rebuild complete.")

        # --- Step 4: Verify ---
        print("\n--- [ VERIFICATION ] ---")

        result = session.run("MATCH (g:Genre) RETURN count(g) AS n")
        print(f"Genre nodes          : {result.single()['n']}")

        result = session.run("MATCH ()-[:IN_GENRE]->() RETURN count(*) AS n")
        print(f"IN_GENRE edges       : {result.single()['n']}")

        result = session.run(
            "MATCH (t:Track)-[:IN_GENRE]->(g:Genre {name: 'Electronic'}) RETURN count(t) AS n"
        )
        print(f"Electronic tracks    : {result.single()['n']}")

        result = session.run(
            "MATCH (t:Track)-[:IN_GENRE]->(g:Genre {name: 'Folk'}) RETURN count(t) AS n"
        )
        print(f"Folk tracks          : {result.single()['n']}")

        result = session.run("MATCH (g:Genre) RETURN g.name LIMIT 8")
        print("Sample genre names   :")
        for r in result:
            print(f"  → {r['g.name']}")


def main():
    print("[INIT] Connecting to Neo4j Aura...")
    driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
    driver.verify_connectivity()
    print("[INIT] Connected successfully.\n")

    try:
        run_fix(driver)
        print("\n[SUCCESS] Genre layer rebuilt with clean names.")
        print("[SUCCESS] Cross-genre filtering is now fully operational.")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
