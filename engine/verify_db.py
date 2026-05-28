import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

def verify_aura_graph():
    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")
    
    if not all([uri, username, password]):
        print("[ERROR] Missing database configuration.")
        return

    print("[INIT] Connecting to Neo4j Aura Graph...")
    driver = GraphDatabase.driver(uri, auth=(username, password))
    
    with driver.session() as session:
        print("\n--- [ GRAPH METRICS ] ---")
        
        # 1. Node Counts
        track_count = session.run("MATCH (t:Track) RETURN count(t) AS c").single()["c"]
        artist_count = session.run("MATCH (a:Artist) RETURN count(a) AS c").single()["c"]
        genre_count = session.run("MATCH (g:Genre) RETURN count(g) AS c").single()["c"]
        
        print(f"Tracks Seeded: {track_count}")
        print(f"Artists Identified: {artist_count}")
        print(f"Genres Mapped: {genre_count}")
        
        # 2. Vector Index Health
        print("\n--- [ VECTOR INDEX STATUS ] ---")
        try:
            indexes = session.run("SHOW INDEXES YIELD name, type, state").data()
            vector_index = next((idx for idx in indexes if idx['name'] == 'track_embedding'), None)
            if vector_index:
                print(f"Index Name: {vector_index['name']}")
                print(f"Index Type: {vector_index['type']}")
                print(f"State: {vector_index['state']}")
            else:
                print("[WARNING] Vector Index 'track_embedding' is missing!")
        except Exception as e:
            print(f"[ERROR] Could not fetch index status: {e}")
            
    driver.close()
    print("\n[SUCCESS] Verification complete.")

if __name__ == "__main__":
    verify_aura_graph()
