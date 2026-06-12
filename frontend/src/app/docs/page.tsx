"use client";

import { useState } from "react";
import { motion, Variants } from "framer-motion";
import Link from "next/link";
import { ArrowLeft, Terminal } from "lucide-react";

const pageVariants: Variants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.6, staggerChildren: 0.1 } },
};

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

const QUERIES = [
  "I really like the track 'Maya Angelou' by Harpoon Forever. Can you find me something that mathematically sounds exactly like it?",
  "Find me a track that sounds like 'One Hundred Millions Dancing Bats' by Gianluca Sgalambro, but make sure it is strictly in the Dance genre.",
  "Use your tools to analyze the Punk genre. What does it actually sound like based on the audio embeddings?",
  "Build me a sonic bridge playlist connecting 'Cheliuskin' by Antethic (Progressive) to 'Strange Meeting' by David Szesztay (Ambient).",
  "What is the average timbral envelope and spectral brightness of the Hip-Hop genre?",
  "Find an acoustic match for 'Good Friday' by Death of Samantha.",
  "I want something that shares the same DSP footprint as 'Inside (Reprise)' by Edward Shallow.",
  "Analyze the Chip Music genre. Is it mathematically brighter than Drum & Bass?",
  "Create a smooth transition from 'El Tiempo' by Guerra de Cerdos to 'Dead' by White Hills.",
  "Find me tracks that mathematically resonate with 'ExplosiON' by Alaclair Ensemble.",
  "I'm looking for a song that shares the harmonic footprint of 'This Love Is Faux Real' by Decktonic, but in the Indie-Rock genre.",
  "What does the Folk genre sound like mathematically? Use the Acoustic Landscape Analyzer.",
  "Build an acoustic gradient from 'Oj Jerusalem' by Ukrainian Village Voices to 'Condemned (Version)' by Inflammator.",
  "Find tracks that share a similar timbral envelope to 'Home' by HYPE.",
  "I love 'Snel gemaakte jungle' by Richard Jonas. Can you find nearest neighbors in the 33D vector space?",
  "Is the Industrial genre darker or brighter than House? Analyze both.",
  "Find an experimental track that mathematically aligns with 'Nulla in Mundo Pax Sincera (Vivaldi)' by Jaan Patterson.",
  "Build me a 5-track sonic bridge connecting 'Please Listen To My Demo' by EPMD to 'Two Sun Mountain' by Hudson.",
  "Search for tracks that sound identical to 'Fire In The Mist' by The Whips.",
  "Find me a track that shares the acoustic essence of 'Sous les Tropiques' by Smokey Hormel, but filter strictly for Rock.",
];

export default function DocsPage() {
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

  return (
    <div className="noise-overlay">
      <main className="relative min-h-screen w-full bg-black overflow-y-auto no-scrollbar pb-24">
        {/* Background Texture */}
        <div
          className="fixed inset-0 bg-cover bg-center opacity-30 pointer-events-none"
          style={{ backgroundImage: "url('/bg-amp.jpg')" }}
        />
        <div className="fixed inset-0 bg-black/85 pointer-events-none" />

        <motion.div
          className="relative z-10 max-w-4xl mx-auto px-8 md:px-14 py-16"
          variants={pageVariants}
          initial="hidden"
          animate="visible"
        >
          {/* Header */}
          <motion.header variants={itemVariants} className="flex items-center justify-between border-b border-zinc-800 pb-8 mb-12">
            <div className="flex items-center gap-4">
              <img src="/sound-waves.png" alt="Sound Waves" className="h-8 md:h-10 w-auto opacity-90" />
              <h1 className="font-oswald text-[#D4AF37] tracking-[0.15em] uppercase text-2xl md:text-3xl">
                System Documentation
              </h1>
            </div>
            <Link
              href="/?chat=true"
              className="flex items-center gap-2 font-oswald text-zinc-500 hover:text-white uppercase tracking-widest transition-colors text-sm"
            >
              <ArrowLeft className="w-4 h-4" />
              [ RETURN TO CHAT ]
            </Link>
          </motion.header>

          {/* Section 1: What is VibeGraph AI? */}
          <motion.section variants={itemVariants} className="mb-16">
            <h2 className="font-oswald text-white text-xl uppercase tracking-widest mb-6 flex items-center gap-3">
              <Terminal className="w-5 h-5 text-[#D4AF37]" />
              01 // The Core Engine
            </h2>
            <div className="space-y-6 font-inter text-zinc-400 leading-relaxed text-lg border-l-2 border-[#D4AF37] pl-8">
              <p>
                <strong className="text-white">VibeGraph AI</strong> is a deterministic, graph-native recommendation engine. It ignores collaborative filtering (e.g., "users who liked this also liked...").
              </p>
              <p>
                Instead, every track in our 25,000-song database is decomposed using Digital Signal Processing into a 33-Dimensional Acoustic Fingerprint. This vector maps the <strong className="text-zinc-200">Timbral Envelope</strong> (texture), <strong className="text-zinc-200">Harmonic Footprint</strong> (pitch), and <strong className="text-zinc-200">Spectral Brightness</strong> (energy) of the raw audio wave.
              </p>
              <p>
                <strong>Zero-Hallucination Design:</strong> The agent cannot lie. It traverses a Neo4j Knowledge Graph utilizing strict vector similarity and pre-computed `[:SOUNDS_LIKE]` acoustic edges. If an electronic match for a heavy punk track doesn't physically exist in the math, the agent will tell you.
              </p>
            </div>
          </motion.section>

          {/* Section 2: Test Cases */}
          <motion.section variants={itemVariants}>
            <h2 className="font-oswald text-white text-xl uppercase tracking-widest mb-6 flex items-center gap-3">
              <Terminal className="w-5 h-5 text-[#D4AF37]" />
              02 // Live Acoustic Queries
            </h2>
            <p className="font-inter text-zinc-400 mb-8 text-lg">
              Because this is a closed-domain graph of 25,000 independent tracks, asking for mainstream top-40 hits will return a "not found" response. To test the raw power of the agent's acoustic tools, copy and paste these exact queries into the chat interface.
            </p>

            <div className="grid gap-4">
              {QUERIES.map((query, index) => (
                <div
                  key={index}
                  className="group relative bg-zinc-900/50 border border-zinc-800 p-5 hover:border-[#D4AF37]/50 transition-colors cursor-copy flex items-start gap-4"
                  onClick={() => {
                    const fallbackCopy = (text: string) => {
                      const textArea = document.createElement("textarea");
                      textArea.value = text;
                      // Prevent scrolling to bottom
                      textArea.style.position = "fixed";
                      textArea.style.top = "0";
                      textArea.style.left = "0";
                      textArea.style.opacity = "0";
                      document.body.appendChild(textArea);
                      textArea.focus();
                      textArea.select();
                      try {
                        document.execCommand('copy');
                      } catch (err) {
                        console.error('Fallback copy failed', err);
                      }
                      document.body.removeChild(textArea);
                    };

                    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
                      navigator.clipboard.writeText(query).catch(() => fallbackCopy(query));
                    } else {
                      fallbackCopy(query);
                    }
                    
                    setCopiedIndex(index);
                    setTimeout(() => setCopiedIndex(null), 2000);
                  }}
                  title="Click to copy"
                >
                  <span className="font-oswald text-zinc-600 text-sm tracking-widest mt-0.5 w-6 shrink-0">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                  <p className="font-inter text-zinc-300 leading-relaxed text-[1.05rem] group-hover:text-white transition-colors pr-16">
                    "{query}"
                  </p>
                  <div className={`absolute right-5 top-1/2 -translate-y-1/2 transition-opacity ${copiedIndex === index ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'}`}>
                    <span className="bg-[#D4AF37] text-black font-oswald text-xs px-2 py-1 uppercase tracking-widest transition-all">
                      {copiedIndex === index ? "Copied!" : "Copy"}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </motion.section>

        </motion.div>
      </main>
    </div>
  );
}
