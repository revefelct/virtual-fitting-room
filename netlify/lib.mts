import { createHmac, timingSafeEqual, createHash } from "node:crypto";
import { getStore } from "@netlify/blobs";

export const closet = () => getStore({ name: "closet", consistency: "strong" });
export const photos = () => getStore({ name: "photos", consistency: "strong" });
export const jobs = () => getStore({ name: "jobs", consistency: "strong" });
export const spend = () => getStore({ name: "spend", consistency: "strong" });

const code = () => Netlify.env.get("FITTING_ROOM_CODE") || "";
export const configured = () => code().length >= 8;
const token = () => createHmac("sha256", code()).update("fitting-room-session-v1").digest("base64url");
const same = (a: string, b: string) => timingSafeEqual(createHash("sha256").update(a).digest(), createHash("sha256").update(b).digest());
export const rightCode = (given: unknown) => configured() && typeof given === "string" && same(given.trim(), code());
export const sessionCookie = () => ({ name: "fr", value: token(), httpOnly: true, secure: true, sameSite: "Lax" as const, path: "/", maxAge: 60 * 60 * 24 * 180 });
export const signedIn = (cookie: string | undefined) => configured() && !!cookie && same(cookie, token());

// Each AI call is logged as its own entry, with its cost in the key, so concurrent calls cannot overwrite a counter.
const month = () => new Date().toISOString().slice(0, 7);
export const budget = () => Number(Netlify.env.get("AI_MONTHLY_BUDGET_USD") || "0.75");
export async function spent() {
  const { blobs } = await spend().list({ prefix: month() + "/" });
  return blobs.reduce((s, b) => s + (Number(b.key.split("/")[1]?.split("-")[0]) || 0) / 1e6, 0);
}
export const record = (usd: number, id: string) => spend().set(`${month()}/${Math.ceil(usd * 1e6)}-${id}`, "");
export const okId = (s: unknown): s is string => typeof s === "string" && /^[\w-]{6,80}$/.test(s);
