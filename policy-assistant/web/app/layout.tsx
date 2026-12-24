import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "정책랩",
  description: "청년 정책 기획을 위한 나만의 정책랩",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
