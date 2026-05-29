# 🎸 VibeGraph AI: Judge's Live Demo Walkthrough

Welcome! Because this agent operates on a highly specific closed-domain acoustic dataset (25,000 tracks from the Free Music Archive), asking it about mainstream tracks (like "Play something by Taylor Swift") will result in the agent honestly replying that it doesn't have that data.

To see the true power of **VibeGraph AI**, you need to ask it about tracks that exist inside its 33-dimensional Neo4j Knowledge Graph. 

Try pasting these exact prompts into the [Live Web App](https://vibe-graph-ai.vercel.app/) to see the Acoustic Librarian in action!

---

### 🧪 Test 1: The Acoustic Similarity Engine

This test demonstrates the agent pulling a track's unique 33-dimensional DSP audio vector from the graph, executing a Neo4j Vector Index search (`db.index.vector.queryNodes`), and returning the closest physical sound waves.

**Copy & Paste this into the Chat:**
> *"I really like the track **'The Indefinite Time Yet to Come'** by **Bird Names**. Can you find me something that mathematically sounds exactly like it?"*

**What to look for:** The agent will not recommend tracks based on "People who liked this also liked...". It will recommend tracks whose timbral envelope and harmonic energy literally map to the same mathematical coordinates.

---

### 🧭 Test 2: Graph Traversal & Genre Filtering

This test proves the agent isn't just a flat vector database. It demonstrates the agent combining **Vector Search** with rigid **Graph Topology Constraints**.

**Copy & Paste this into the Chat:**
> *"Find me a track that sounds like **'When My Ship Comes In'** by **Clockcleaner**, but make sure the recommendation is strictly in the **Electronic** genre."*

**What to look for:** The agent will execute a multi-hop traversal. It will find the acoustic nearest neighbors, then traverse the graph `(Track)-[:IN_GENRE]->(Genre)` to filter out anything that isn't connected to the "Electronic" node.

---

### 📊 Test 3: Macro-Acoustic Analysis

This test showcases the agent running aggregation queries across the graph to mathematically define what a genre sounds like.

**Copy & Paste this into the Chat:**
> *"Use your tools to analyze the **Punk** genre. What does it actually sound like based on the audio embeddings?"*

**What to look for:** The agent will fire its `genre_acoustic_landscape` Cypher template, pulling thousands of tracks connected to the Punk node, averaging their Spectral Centroid and MFCC vectors, and explaining the physical brightness and texture of the genre.

---

### 🌉 Test 4: The Sonic Bridge (Advanced Traversal)

This test utilizes the explicit `[:SOUNDS_LIKE]` edges we pre-computed between tracks. It asks the agent to use shortest-path graph traversal to build a playlist that seamlessly bridges two completely different sonic profiles.

**Copy & Paste this into the Chat:**
> *"Build me a sonic bridge playlist connecting **'Caliente Queen'** by **Clockcleaner** (Punk) to **'The Tides Of Land'** by **Borful Tang** (Electronic)."*

**What to look for:** The agent will use variable-length path traversal (`MATCH p = shortestPath((start)-[:SOUNDS_LIKE*..8]-(end))`) to generate a step-by-step acoustic ramp, smoothly guiding the listener from gritty punk to electronic soundscapes.
