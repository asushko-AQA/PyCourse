/**
 * Base URL for browser → FastAPI calls.
 *
 * Local dev defaults to port 8000. On Grok Build Apps / Vercel Services we set
 * NEXT_PUBLIC_BACKEND_URL to "" so requests stay same-origin and auth cookies work.
 */
export function getBackendUrl(): string {
  const raw = process.env.NEXT_PUBLIC_BACKEND_URL;
  if (raw === "") {
    return "";
  }
  return (raw ?? "http://localhost:8000").replace(/\/$/, "");
}