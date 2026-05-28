import type { Metadata } from "next";
import { Oswald, Inter } from "next/font/google";
import "./globals.css";

const oswald = Oswald({
  variable: "--font-oswald",
  subsets: ["latin"],
  weight: ["500", "700"],
});

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "VibeGraph AI | Acoustic Logic",
  description: "The Audiophile's Acoustic Signal Linker — 25,000 tracks, pure DSP mathematics.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${oswald.variable} ${inter.variable} h-full`}>
      <head>
        {/* Preload both background images to prevent crossfade stutter */}
        <link rel="preload" as="image" href="/bg-live.jpg" />
        <link rel="preload" as="image" href="/bg-amp.jpg" />
      </head>
      <body
        className="min-h-full flex flex-col bg-black text-white overflow-x-hidden"
        suppressHydrationWarning
      >
        {children}
      </body>
    </html>
  );
}
