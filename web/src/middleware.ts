import { NextResponse, type NextRequest } from "next/server";

export function middleware(req: NextRequest) {
  // Sign-in, sign-up and reset are limited per visitor address (api/app/ratelimit.py). The API only sees
  // this site's proxy, so pass on the address Vercel saw. Vercel sets x-forwarded-for itself and doesn't
  // trust one sent by the browser; a forged x-gl-client-ip from the browser is always replaced or removed.
  if (req.nextUrl.pathname.startsWith("/api/")) {
    const headers = new Headers(req.headers);
    const ip = (req.headers.get("x-real-ip") ?? req.headers.get("x-forwarded-for")?.split(",")[0] ?? "").trim();
    if (ip) headers.set("x-gl-client-ip", ip);
    else headers.delete("x-gl-client-ip");
    return NextResponse.next({ request: { headers } });
  }

  // Cheap gate for signed-in pages; the API still verifies the session on every call.
  if (!req.cookies.has("gl_session")) {
    const url = new URL("/login", req.url);
    url.searchParams.set("next", req.nextUrl.pathname);
    return NextResponse.redirect(url);
  }
}

export const config = { matcher: ["/account/:path*", "/api/auth/:path*"] };
