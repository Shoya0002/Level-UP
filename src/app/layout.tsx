import type { Metadata, Viewport } from "next";
import { Orbitron, Space_Grotesk } from "next/font/google";
import "@/styles/globals.css";
import { AudioUnlock } from "@/components/shell/AudioUnlock";
import { AuthWatcher, StatusBanner } from "@/components/shell/StatusBanner";
import { PwaBoot } from "@/components/shell/PwaBoot";

const orbitron = Orbitron({ subsets: ["latin"], weight: ["500", "700", "900"], variable: "--font-orbitron", display: "swap" });
const grotesk = Space_Grotesk({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--font-grotesk", display: "swap" });

export const metadata: Metadata = {
  title: "Level Up",
  description: "Turn your real life into a game. Complete quests, earn XP, level up.",
};

export const viewport: Viewport = { themeColor: "#020817", colorScheme: "dark" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${orbitron.variable} ${grotesk.variable}`}>
      <body>
        <AudioUnlock />
        <AuthWatcher />
        <PwaBoot />
        <StatusBanner />
        {children}
      </body>
    </html>
  );
}
