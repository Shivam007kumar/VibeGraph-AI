"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, Volume2, Loader2 } from "lucide-react";
import Link from "next/link";

/* ─── Types ─────────────────────────────────────────────────────────────── */
type Message = {
  id: string;
  sender: "user" | "agent";
  text: string;
};

/* ─── Animation variants ────────────────────────────────────────────────── */
const heroExit = {
  opacity: 0,
  y: -60,
  filter: "blur(12px)",
  transition: { duration: 0.55, ease: [0.22, 1, 0.36, 1] as const },
};

const heroHeadlineVariants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.12 } },
};

const heroWordVariant = {
  hidden: { opacity: 0, y: 40, skewY: 4 },
  visible: { opacity: 1, y: 0, skewY: 0, transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] as const } },
};

const chatEnterVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.5, delay: 0.2, staggerChildren: 0.15 } },
};

const chatSlideDown = {
  hidden: { opacity: 0, y: -30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] as const } },
};

const chatSlideUp = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] as const } },
};

/* ─── Page ──────────────────────────────────────────────────────────────── */
export default function Home() {
  const [isChatActive, setIsChatActive] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "init",
      sender: "agent",
      text: "System online. I have full semantic access to 25,000 acoustic audio embeddings via the Neo4j Knowledge Graph. Ask me to find something that mathematically sounds like your favourite track.",
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const sessionIdRef = useRef("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  /* Generate session ID only on client to avoid hydration mismatch */
  useEffect(() => {
    sessionIdRef.current = Math.random().toString(36).slice(2, 9);
    
    // Auto-open chat if returning from docs
    if (typeof window !== "undefined" && window.location.search.includes("chat=true")) {
      setIsChatActive(true);
    }
  }, []);

  /* Auto-scroll */
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  /* Focus input when chat opens */
  useEffect(() => {
    if (isChatActive) setTimeout(() => inputRef.current?.focus(), 900);
  }, [isChatActive]);

  /* Mechanical click sound */
  const playClick = useCallback(() => {
    try {
      const audio = new Audio("/switch.wav");
      audio.volume = 0.6;
      audio.play();
    } catch (_) { /* silence */ }
  }, []);

  const activateChat = useCallback(() => {
    playClick();
    setIsChatActive(true);
  }, [playClick]);

  /* Send message */
  const handleSend = useCallback(async () => {
    if (!input.trim() || isLoading) return;
    const userMsg: Message = { id: Date.now().toString(), sender: "user", text: input };
    setMessages((p) => [...p, userMsg]);
    setInput("");
    setIsLoading(true);

    try {
      const res = await fetch("/api/agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sessionId: sessionIdRef.current, message: userMsg.text }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setMessages((p) => [
        ...p,
        { id: (Date.now() + 1).toString(), sender: "agent", text: data.message ?? "No reply." },
      ]);
    } catch (err: any) {
      setMessages((p) => [
        ...p,
        { id: (Date.now() + 1).toString(), sender: "agent", text: `⚠ Connection error: ${err.message}` },
      ]);
    } finally {
      setIsLoading(false);
    }
  }, [input, isLoading]);

  /* ─── Render ──────────────────────────────────────────────────────────── */
  return (
    /* Noise overlay wrapper */
    <div className="noise-overlay">
      <main className="relative flex h-screen w-full overflow-hidden bg-black">
        <AnimatePresence mode="wait">

          {/* ════════════════════════════════════════════════════════════════
              HERO — Landing Page
          ════════════════════════════════════════════════════════════════ */}
          {!isChatActive && (
            <motion.div
            key="hero"
            className="absolute inset-0 flex flex-col justify-center px-8 md:px-24 lg:px-32"
            exit={heroExit}
          >
            {/* Ken Burns animated background */}
            <div
              className="kb absolute inset-0 bg-cover bg-center bg-no-repeat"
              style={{
                backgroundImage: "url('/bg-live.jpg')",
                willChange: "transform",
              }}
            />
            {/* Dark gradient — left side is black so text is 100% legible */}
            <div className="absolute inset-0" style={{ background: "linear-gradient(100deg, rgba(0,0,0,0.95) 0%, rgba(0,0,0,0.75) 55%, rgba(0,0,0,0.35) 100%)" }} />

              {/* Content */}
              <div className="relative z-10 max-w-5xl">
                <motion.div
                  initial={{ opacity: 0, y: 16 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: 0.1 }}
                  className="flex items-center gap-5 mb-8"
                >
                  <img src="/sound-waves.png" alt="Sound Waves" className="h-8 md:h-10 w-auto opacity-90" />
                  <p className="font-oswald text-[#D4AF37] tracking-[0.25em] text-base md:text-xl uppercase">
                    VibeGraph AI&nbsp;&nbsp;//&nbsp;&nbsp;Acoustic Logic Node
                  </p>
                </motion.div>

                {/* Staggered headline words */}
                <motion.h1
                  variants={heroHeadlineVariants}
                  initial="hidden"
                  animate="visible"
                  className="font-oswald font-bold uppercase leading-[0.88] tracking-tighter"
                >
                  {[
                    { text: "TAKE THE", white: true },
                    { text: "BIG STAGE", white: false },
                    { text: "WITH YOU.", white: true },
                  ].map(({ text, white }) => (
                    <motion.span
                      key={text}
                      variants={heroWordVariant}
                      className={`block ${white ? "text-white" : "text-zinc-500"}`}
                      style={{ fontSize: "clamp(3.5rem, 8vw, 8rem)", lineHeight: 0.88 }}
                    >
                      {text}
                    </motion.span>
                  ))}
                </motion.h1>

                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.6, delay: 0.7 }}
                  className="mt-10 max-w-xl font-inter text-zinc-400 leading-relaxed"
                style={{ fontSize: "clamp(1.1rem, 1.5vw, 1.4rem)" }}
              >
                Discover music through pure DSP mathematics. No skip-rates. No
                black-box algorithms. Just raw acoustic signal matching across
                25,000 tracks.
              </motion.p>

                <motion.button
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: 0.85 }}
                  onClick={activateChat}
                  className="group mt-14 inline-flex items-center gap-5 bg-white text-black px-12 py-6 font-oswald uppercase tracking-widest hover:bg-[#D4AF37] transition-colors duration-300 focus:outline-none focus:ring-2 focus:ring-[#D4AF37] focus:ring-offset-2 focus:ring-offset-black"
                  style={{ fontSize: "clamp(1rem, 1.3vw, 1.3rem)" }}
                >
                  Initialize Librarian
                  <ArrowRight className="w-7 h-7 group-hover:translate-x-2 transition-transform duration-300" />
                </motion.button>
              </div>


            </motion.div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              CHAT — Audio Control Panel
          ════════════════════════════════════════════════════════════════ */}
          {isChatActive && (
            <motion.div
              key="chat"
              className="absolute inset-0 flex flex-col"
              variants={chatEnterVariants}
              initial="hidden"
              animate="visible"
            >
              {/* Background: amp photo, very heavy overlay */}
              <div
                className="absolute inset-0 bg-cover bg-center"
                style={{ backgroundImage: "url('/bg-amp.jpg')" }}
              />
              <div className="absolute inset-0 bg-black/88" />

              {/* Inner panel */}
              <div className="relative z-10 flex flex-col h-full max-w-5xl w-full mx-auto px-8 md:px-14 py-10">

                {/* ── Header ── */}
                <motion.header
                  variants={chatSlideDown}
                  className="flex items-center justify-between border-b border-zinc-800 pb-6 mb-8 shrink-0"
                >
                  <div className="flex items-center gap-4">
                    <img src="/sound-waves.png" alt="Sound Waves" className="h-6 md:h-7 w-auto opacity-90" />
                    <h2 className="font-oswald text-[#D4AF37] tracking-[0.12em] uppercase" style={{ fontSize: "clamp(1.1rem, 1.5vw, 1.5rem)" }}>
                      Acoustic Librarian
                    </h2>
                  </div>
                  <div className="flex items-center gap-6">
                    <Link
                      href="/docs"
                      className="font-oswald text-zinc-600 hover:text-[#D4AF37] uppercase tracking-widest transition-colors"
                      style={{ fontSize: "clamp(0.75rem, 0.9vw, 1rem)" }}
                    >
                      [ HELP & DOCS ]
                    </Link>
                    <button
                      onClick={() => setIsChatActive(false)}
                      className="font-oswald text-zinc-600 hover:text-white uppercase tracking-widest transition-colors"
                      style={{ fontSize: "clamp(0.75rem, 0.9vw, 1rem)" }}
                    >
                      [ END SESSION ]
                    </button>
                  </div>
                </motion.header>

                {/* ── Messages ── */}
                <div className="flex-1 overflow-y-auto no-scrollbar flex flex-col gap-6 pb-4">
                  {messages.map((msg) => (
                    <motion.div
                      key={msg.id}
                      initial={{ opacity: 0, x: msg.sender === "user" ? 24 : -24 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.35, ease: "easeOut" }}
                      className={`flex flex-col gap-2 max-w-[80%] ${msg.sender === "user" ? "self-end items-end" : ""}`}
                    >
                      <span className="font-oswald text-zinc-600 uppercase tracking-[0.15em]" style={{ fontSize: "clamp(0.65rem, 0.8vw, 0.85rem)" }}>
                        {msg.sender === "user" ? "You" : "VibeGraph AI"}
                      </span>
                      {msg.sender === "agent" ? (
                        <div className="border-l-2 border-[#D4AF37] pl-6 pr-5 py-5 bg-white/[0.03] font-inter text-zinc-300 leading-relaxed whitespace-pre-wrap" style={{ fontSize: "clamp(0.95rem, 1.1vw, 1.15rem)" }}>
                          {msg.text}
                        </div>
                      ) : (
                        <div className="bg-[#D4AF37] text-black px-7 py-5 font-inter leading-relaxed font-medium whitespace-pre-wrap" style={{ fontSize: "clamp(0.95rem, 1.1vw, 1.15rem)" }}>
                          {msg.text}
                        </div>
                      )}
                    </motion.div>
                  ))}

                  {/* Loading indicator */}
                  {isLoading && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="flex flex-col gap-1.5 max-w-[85%]"
                    >
                      <span className="font-oswald text-zinc-600 text-[0.7rem] uppercase tracking-[0.15em]">
                        VibeGraph AI
                      </span>
                      <div className="border-l-2 border-[#D4AF37] pl-6 pr-5 py-5 bg-white/[0.03] flex items-center gap-3 font-oswald text-[#D4AF37] uppercase tracking-widest" style={{ fontSize: "clamp(0.8rem, 0.95vw, 1rem)" }}>
                        <Loader2 className="w-4 h-4 animate-spin shrink-0" />
                        Analyzing signal...
                      </div>
                    </motion.div>
                  )}

                  <div ref={messagesEndRef} />
                </div>

                {/* ── Input ── */}
                <motion.div
                  variants={chatSlideUp}
                  className="shrink-0 pt-6 border-t border-zinc-800"
                >
                  <div className="flex bg-zinc-900 focus-within:ring-1 focus-within:ring-[#D4AF37] transition-all duration-200">
                    <input
                      ref={inputRef}
                      type="text"
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
                      placeholder="Find me something that sounds like..."
                      disabled={isLoading}
                      className="flex-1 bg-transparent border-none px-6 py-5 text-white font-inter placeholder:text-zinc-700 focus:outline-none disabled:opacity-40"
                      style={{ fontSize: "clamp(0.95rem, 1.1vw, 1.15rem)" }}
                    />
                    <button
                      onClick={handleSend}
                      disabled={isLoading || !input.trim()}
                      className="bg-white text-black px-10 font-oswald uppercase tracking-widest hover:bg-[#D4AF37] transition-colors duration-200 disabled:opacity-40 disabled:cursor-not-allowed shrink-0"
                      style={{ fontSize: "clamp(0.85rem, 1vw, 1.05rem)" }}
                    >
                      Transmit
                    </button>
                  </div>
                </motion.div>

              </div>
            </motion.div>
          )}

        </AnimatePresence>
      </main>
    </div>
  );
}
