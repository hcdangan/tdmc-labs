import type { Metadata } from "next";
import type { ReactNode } from "react";
import SiteHeader from "../components/site-header";
import SiteFooter from "../components/site-footer";
import "./globals.css";

export const metadata: Metadata = {
  title: "CareTech Digital Laboratory Document Scanner",
  description:
    "Upload laboratory documents or clinical notes and review structured, FHIR-ready results with confidence scoring.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <SiteHeader />
        <main>{children}</main>
        <SiteFooter />
      </body>
    </html>
  );
}
