import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Poker Strategy Analyzer",
  description: "Opponent profiling and leak tracking for online poker hand histories."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
