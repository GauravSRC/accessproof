import { NextRequest, NextResponse } from "next/server";
import { cloud } from "./cloud";

// A fresh nonce for each HTML response lets the framework bootstrap without
// allowing arbitrary inline scripts. Send it to the renderer as well as the client.
export function proxy(request: NextRequest) {
  const nonce = Buffer.from(crypto.randomUUID()).toString("base64");
  const development = process.env.NODE_ENV === "development";
  const policy = [
    "default-src 'self'",
    "base-uri 'none'",
    "frame-ancestors 'none'",
    "form-action 'self'",
    "object-src 'none'",
    "img-src 'self' data: blob:",
    "connect-src 'self'" + (development ? " ws: wss:" : "") +
      (request.nextUrl.pathname === "/review" && cloud ? " " + cloud.origin : ""),
    "script-src 'self' 'nonce-" + nonce + "' 'strict-dynamic'" + (development ? " 'unsafe-eval'" : ""),
    "style-src 'self'" + (development ? " 'unsafe-inline'" : " 'nonce-" + nonce + "'"),
  ].join("; ");
  const key = "Content-Security-Policy";
  const headers = new Headers(request.headers);
  headers.set(key, policy);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set(key, policy);
  response.headers.set("X-Content-Type-Options", "nosniff");
  response.headers.set("Referrer-Policy", "no-referrer");
  response.headers.set("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  return response;
}

export const config = { matcher: ["/", "/review"] };
