import type { Metadata } from "next";
import { connection } from "next/server";
import "@fontsource-variable/dm-sans/index.css";
import "./site.css";

export const metadata: Metadata = {
  title: "AccessProof — Offline AI for repeatable access inspections",
  description: "A guided Android workflow for campus teams to revisit entrances, record temporary obstructions and compare evidence offline.",
};

export default async function Layout({ children }: { children: React.ReactNode }) {
  await connection(); // The CSP nonce is unique to each request.
  return <html lang="en"><body>{children}</body></html>;
}
