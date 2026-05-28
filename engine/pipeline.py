import os
import glob
import json
import time
import pandas as pd
import concurrent.futures
from engine.audio_dsp import AudioDSPPipeline

def process_single_fma_track(mp3_path: str, metadata: dict) -> dict:
    """Standalone process function for Multiprocessing CPU execution."""
    try:
        dsp = AudioDSPPipeline()
        metrics = dsp.extract_features(mp3_path)
        
        traits = ["Acoustic Core"]
        if metrics.get("is_bright"): traits.append("High-Frequency Brightness")
        
        return {
            "trackId": metadata.get("track_id"),
            "title": metadata.get("title", "Unknown"),
            "artistName": metadata.get("artist", "Unknown"),
            "genreName": metadata.get("genre", "Unknown"),
            "eraName": "2010s",
            "embedding": metrics["embedding"],
            "sonicTraits": traits
        }
    except Exception as e:
        print(f"[SKIP] Failed to process {os.path.basename(mp3_path)}: {e}")
        return None

class VibeGraphETL:
    def __init__(self):
        # Auto-detect which FMA dataset the user downloaded
        self.dataset_dir = None
        for tier in ["fma_large", "fma_medium", "fma_small"]:
            if os.path.exists(f"data/{tier}"):
                self.dataset_dir = f"data/{tier}"
                break
                
        if not self.dataset_dir:
            self.dataset_dir = "data/fma_medium" # default fallback
            
        self.metadata_csv = "data/fma_metadata/raw_tracks.csv"
        os.makedirs("data/staging", exist_ok=True)
        
    def load_batch(self, batch: list):
        filename = f"data/staging/batch_{int(time.time() * 1000)}.json"
        with open(filename, "w") as f:
            json.dump(batch, f, indent=2)
        print(f"[STAGING] Saved {len(batch)} processed vectors to {filename}")

    def run_pipeline(self):
        print("[INIT] Booting Multiprocessing ETL Pipeline...")
        
        if not os.path.exists(self.metadata_csv):
            print(f"[ERROR] Could not find metadata at {self.metadata_csv}.")
            print("Please ensure you have extracted 'raw_tracks.csv' into 'data/fma_metadata/'")
            return

        if not os.path.exists(self.dataset_dir):
            print(f"[ERROR] Could not find MP3 dataset at {self.dataset_dir}.")
            print("Please ensure you have extracted the MP3s into 'data/fma_medium/'")
            return

        print("[INIT] Loading FMA tracks metadata into RAM...")
        df = pd.read_csv(self.metadata_csv, low_memory=False)
        # Pad track IDs to 6 digits to match filenames (e.g., '000002.mp3')
        if 'track_id' in df.columns:
            df['track_id'] = df['track_id'].astype(str).str.zfill(6)
        
        meta_dict = {}
        for _, row in df.iterrows():
            track_id = str(row.get('track_id', '')).zfill(6)
            meta_dict[track_id] = {
                "track_id": track_id,
                "artist": str(row.get('artist_name', 'Unknown')),
                "title": str(row.get('track_title', 'Unknown')),
                "genre": str(row.get('track_genres', 'Unknown'))
            }

        print("[INIT] Scanning local file system for MP3s...")
        mp3_files = glob.glob(f"{self.dataset_dir}/*/*.mp3")
        
        if not mp3_files:
            # Handle flattened directory structures as fallback
            mp3_files = glob.glob(f"{self.dataset_dir}/*.mp3")
            
        print(f"[INIT] Found {len(mp3_files)} MP3s on disk.")

        checkpoint_file = "data/processed_fma_tracks.json"
        processed_tracks = set()
        if os.path.exists(checkpoint_file):
            with open(checkpoint_file, "r") as f:
                processed_tracks = set(json.load(f))

        pending_files = []
        for mp3_path in mp3_files:
            track_id = os.path.basename(mp3_path).replace('.mp3', '')
            if track_id not in processed_tracks:
                pending_files.append(mp3_path)

        print(f"[START] Commencing parallel DSP on {len(pending_files)} pending tracks.")
        
        # Determine logical threads for maximum throughput
        max_workers = os.cpu_count() or 4
        print(f"[CPU] Firing up {max_workers} dedicated DSP workers...")

        processed_batch = []
        
        # Parallel Execution Core
        with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for mp3_path in pending_files:
                track_id = os.path.basename(mp3_path).replace('.mp3', '')
                track_meta = meta_dict.get(track_id, {
                    "track_id": track_id, "artist": "Unknown", "title": "Unknown", "genre": "Unknown"
                })
                # Dispatch to worker process
                futures[executor.submit(process_single_fma_track, mp3_path, track_meta)] = track_id
                
            # Process results as they return from workers
            for future in concurrent.futures.as_completed(futures):
                track_id = futures[future]
                try:
                    res = future.result()
                    if res:
                        processed_batch.append(res)
                    processed_tracks.add(track_id)
                except Exception as e:
                    print(f"[ERROR] Worker collapsed on {track_id}: {e}")
                    
                # Save chunk to disk
                if len(processed_batch) >= 100:
                    self.load_batch(processed_batch)
                    processed_batch = []
                    # Update crash-proof checkpoint
                    with open(checkpoint_file, "w") as f:
                        json.dump(list(processed_tracks), f)
                        
        if processed_batch:
            self.load_batch(processed_batch)
            with open(checkpoint_file, "w") as f:
                json.dump(list(processed_tracks), f)
                
        print("[COMPLETE] Multiprocessing ETL finished. All tracks saved to data/staging/!")

if __name__ == "__main__":
    etl = VibeGraphETL()
    etl.run_pipeline()
