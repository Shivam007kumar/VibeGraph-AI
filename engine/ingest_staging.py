import os
import json
import glob
import shutil
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

class StagingLoader:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI")
        self.username = os.getenv("NEO4J_USERNAME")
        self.password = os.getenv("NEO4J_PASSWORD")
        
        if not all([self.uri, self.username, self.password]):
            raise ValueError("Missing database configuration inside environment variables.")
            
        self.driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
        print("[INIT] StagingLoader connected to Neo4j Aura Cloud.")
        
    def setup_schema(self):
        """Initializes the core graph schema, including unique node constraints and the primary vector index for semantic audio similarity."""
        print("[SCHEMA] Establishing core graph constraints and vector indexes...")
        with self.driver.session() as session:
            # 1. Uniqueness Constraints (Ensure no duplicate nodes)
            session.run("CREATE CONSTRAINT track_id IF NOT EXISTS FOR (t:Track) REQUIRE t.id IS UNIQUE")
            session.run("CREATE CONSTRAINT artist_name IF NOT EXISTS FOR (a:Artist) REQUIRE a.name IS UNIQUE")
            session.run("CREATE CONSTRAINT genre_name IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE")
            
            # 2. Configure Vector Index for semantic similarity search over 33-dimensional audio embeddings
            session.run("""
            CREATE VECTOR INDEX track_embedding IF NOT EXISTS
            FOR (t:Track) ON (t.audioEmbedding)
            OPTIONS {indexConfig: {
              `vector.dimensions`: 33,
              `vector.similarity_function`: 'cosine'
            }}
            """)
        print("[SCHEMA] Graph schema initialization complete.")

    def load_file_to_graph(self, file_path: str):
        """Pushes a single staged JSON batch array into Aura inside a managed transaction."""
        with open(file_path, "r") as f:
            batch_data = json.load(f)

        query = """
        UNWIND $batch AS row
        MERGE (t:Track {id: row.trackId})
        ON CREATE SET 
          t.title = row.title,
          t.audioEmbedding = row.embedding

        MERGE (a:Artist {name: row.artistName})
        MERGE (g:Genre {name: row.genreName})
        MERGE (e:Era {name: row.eraName})

        MERGE (t)-[:PERFORMED_BY]->(a)
        MERGE (t)-[:IN_GENRE]->(g)
        MERGE (t)-[:RELEASED_IN]->(e)

        WITH t, row
        UNWIND row.sonicTraits AS trait
        MERGE (s:SonicSignature {trait: trait})
        MERGE (t)-[:EXHIBITS]->(s)
        """
        
        print(f"[INGEST] Injecting {len(batch_data)} records from: {os.path.basename(file_path)}")
        with self.driver.session() as session:
            session.run(query, batch=batch_data)

    def process_all_staging(self):
        self.setup_schema()
        
        staging_files = glob.glob("data/staging/batch_*.json")
        if not staging_files:
            print("[INGEST] No pending staged JSON payloads identified.")
            return

        os.makedirs("data/archive", exist_ok=True)
        for file_path in staging_files:
            try:
                self.load_file_to_graph(file_path)
                # Archive file after a confirmed transaction to maintain idempotency
                shutil.move(file_path, os.path.join("data/archive", os.path.basename(file_path)))
                print(f"[SUCCESS] Archived: {os.path.basename(file_path)}")
            except Exception as e:
                print(f"[CRITICAL] Transaction failed for file {file_path}: {str(e)}")
                
        self.driver.close()

if __name__ == "__main__":
    loader = StagingLoader()
    loader.process_all_staging()
