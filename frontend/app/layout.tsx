import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Sentinel — Pipeline Defense Network",
  description: "AI-governed real-time pipeline monitoring and threat detection for Nigeria's oil & gas sector.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
