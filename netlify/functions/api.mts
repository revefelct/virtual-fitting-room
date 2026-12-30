import type { Config, Context } from "@netlify/functions";
import { budget, closet, configured, jobs, okId, photos, rightCode, sessionCookie, signedIn, spent } from "../lib.mts";

const no = (status: number, error: string) => Response.json({ error }, { status });
const TYPES = ["image/jpeg", "image/png", "image/webp"];
const COLLECTIONS = ["items", "looks", "settings"];

export default async (req: Request, context: Context) => {
  const path = new URL(req.url).pathname, inside = signedIn(context.cookies.get("fr"));
  if (path === "/api/session") {
    if (!inside) return Response.json({ in: false, configured: configured() });
    return Response.json({ in: true, ai: (await spent()) < budget() });
  }
  if (path === "/api/login" && req.method === "POST") {
    const body = await req.json().catch(() => null);
    if (!rightCode(body?.code)) return no(401, "wrong_code");
    context.cookies.set(sessionCookie());
    return Response.json({ in: true });
  }
  if (!inside) return no(401, "signed_out");
  // Cookies are SameSite=Lax; also refuse writes that another site started.
  if (req.method !== "GET" && (req.headers.get("sec-fetch-site") || "same-origin") !== "same-origin") return no(403, "cross_site");

  if (path === "/api/logout") { context.cookies.delete({ name: "fr", path: "/" }); return Response.json({ in: false }); }

  if (path === "/api/closet" && req.method === "GET") {
    const { blobs } = await closet().list(), docs: Record<string, unknown> = {};
    for (let i = 0; i < blobs.length; i += 40) await Promise.all(blobs.slice(i, i + 40).map(async (b) => { const v = await closet().get(b.key, { type: "json" }); if (v) docs[b.key] = v; }));
    return Response.json(docs, { headers: { "cache-control": "no-store" } });
  }
  if (path.startsWith("/api/doc/")) {
    const [c, id] = path.slice(9).split("/"); if (!COLLECTIONS.includes(c) || !/^[\w-]{1,80}$/.test(id || "")) return no(400, "bad_path");
    if (req.method === "PUT") { const text = await req.text(); if (text.length > 60_000) return no(413, "too_big"); try { JSON.parse(text); } catch { return no(400, "bad_json"); } await closet().set(`${c}/${id}`, text); return Response.json({ ok: true }); }
    if (req.method === "DELETE") { await closet().delete(`${c}/${id}`); return Response.json({ ok: true }); }
  }
  if (path === "/api/photo" && req.method === "POST") {
    const type = req.headers.get("content-type") || "", data = await req.arrayBuffer();
    if (!TYPES.includes(type)) return no(415, "unsupported_type"); if (data.byteLength > 4_000_000) return no(413, "too_big");
    // Photos sent only for Claude to look at are marked and removed as soon as it has answered.
    const id = (new URL(req.url).searchParams.has("once") ? "once-" : "") + crypto.randomUUID(); await photos().set(id, data, { metadata: { type } }); return Response.json({ id });
  }
  if (path.startsWith("/_blob/")) {
    const id = path.slice(7); if (!okId(id)) return no(400, "bad_id");
    if (req.method === "DELETE") { await photos().delete(id); return Response.json({ ok: true }); }
    const p = await photos().getWithMetadata(id, { type: "arrayBuffer" }); if (!p) return no(404, "not_found");
    return new Response(p.data, { headers: { "content-type": TYPES.includes(p.metadata.type as string) ? (p.metadata.type as string) : "application/octet-stream", "cache-control": "private, max-age=31536000, immutable", "x-content-type-options": "nosniff" } });
  }
  if (path.startsWith("/api/job/")) {
    const id = path.slice(9); if (!okId(id)) return no(400, "bad_id");
    const j = await jobs().get(id, { type: "json" }); if (!j) return Response.json({ state: "working" }, { headers: { "cache-control": "no-store" } });
    await jobs().delete(id); return Response.json(j, { headers: { "cache-control": "no-store" } });
  }
  return no(404, "not_found");
};

export const config: Config = {
  path: ["/api/session", "/api/login", "/api/logout", "/api/closet", "/api/doc/*", "/api/photo", "/api/job/*", "/_blob/*"],
  rateLimit: { action: "rate_limit", aggregateBy: ["ip", "domain"], windowSize: 60, windowLimit: 240 },
};
