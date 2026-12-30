import Anthropic from "@anthropic-ai/sdk";
import type { Config, Context } from "@netlify/functions";
import { budget, jobs, okId, photos, record, signedIn, spent } from "../lib.mts";

// Runs in the background, because a full styling answer can take longer than a normal request may.
export default async (req: Request, context: Context) => {
  if (!signedIn(context.cookies.get("fr"))) return;
  const b = await req.json().catch(() => null); if (!b || !okId(b.id) || typeof b.prompt !== "string" || b.prompt.length > 240_000) return;
  const ids: string[] = (Array.isArray(b.images) ? b.images : []).filter(okId).slice(0, 5), done = (v: object) => jobs().setJSON(b.id, v);
  try {
    if ((await spent()) >= budget()) return void (await done({ state: "error", code: "budget" }));
    const images = (await Promise.all(ids.map((id) => photos().getWithMetadata(id, { type: "arrayBuffer" })))).filter((p) => p !== null);
    const model = Netlify.env.get("AI_MODEL") || "claude-sonnet-5-5", [inUsd, outUsd] = (Netlify.env.get("AI_PRICE_PER_M") || "3,15").split(",").map(Number);
    const r = await new Anthropic({ maxRetries: 1 }).messages.create({
      model, max_tokens: 6000,
      messages: [{ role: "user", content: [
        ...images.map((p) => ({ type: "image" as const, source: { type: "base64" as const, media_type: p.metadata.type as "image/jpeg", data: Buffer.from(p.data).toString("base64") } })),
        { type: "text" as const, text: b.prompt + "\n\nYour whole reply will be parsed as JSON." },
      ] }],
    });
    await record((r.usage.input_tokens * inUsd + r.usage.output_tokens * outUsd) / 1e6, b.id);
    await done({ state: "done", text: r.content.map((c) => (c.type === "text" ? c.text : "")).join("") });
  } catch (e) {
    console.error("ask failed", e instanceof Error ? e.message : e);
    await done({ state: "error", code: (e as { status?: number })?.status === 429 ? "rate_limited" : "upstream_error" });
  } finally {
    await Promise.all(ids.filter((i) => i.startsWith("once-")).map((i) => photos().delete(i)));
  }
};

export const config: Config = { path: "/api/ask", background: true, method: "POST", rateLimit: { action: "rate_limit", aggregateBy: ["ip", "domain"], windowSize: 60, windowLimit: 12 } };
