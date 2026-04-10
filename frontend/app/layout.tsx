import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "InternBD — Find Internships in Bangladesh",
    template: "%s | InternBD",
  },
  description:
    "Bangladesh's internship marketplace. Engineering, business, and more — find your next internship today.",
  metadataBase: new URL(process.env.NEXT_PUBLIC_APP_URL ?? "https://internbd.com"),
  openGraph: {
    siteName: "InternBD",
    locale: "en_BD",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col antialiased">{children}</body>
    </html>
  );
}
