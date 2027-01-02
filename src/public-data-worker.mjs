import { LIVE_PATH, serveLive } from "./live-feed.mjs";
import { runExternalRecovery } from "./external-recovery.mjs";
import { runOvernightRecovery } from "./overnight-recovery.mjs";
import { privateRoute, privateRefresh } from "./private-desk.mjs";
export { ParlayDesk } from "./private-desk.mjs";
// Deliver only the five public, generated data files from the trusted main branch.
// The odds credential remains in GitHub Actions, never here or in the browser.
const PUBLIC_FILES = new Set(["/sports.json", "/model_predictions.json", "/expanded_stats.json", "/outcome_predictions.json", "/daily_reports.json", "/historical_results.json", "/torch_predictions.json"]);
const RAW = "https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/main/public";
const TTL = 60;
const ROWS = {"/sports.json":"games","/expanded_stats.json":"games","/historical_results.json":"games",
  "/model_predictions.json":"predictions","/outcome_predictions.json":"predictions","/torch_predictions.json":"predictions","/daily_reports.json":"reports"};
const validTime = x=>typeof x==="string" && Number.isFinite(Date.parse(x)) && Date.parse(x)<=Date.now()+60000;
export function validSnapshot(path,p) {
  if (!p || p.mode!=="TRACK_ONLY" || !Array.isArray(p[ROWS[path]]) ||
      p[ROWS[path]].some(x=>!x || typeof x!=="object" || Array.isArray(x))) return false;
  // Daily reports have an ET calendar date instead of a timestamp in older releases.
  if (path==="/daily_reports.json") return /^\d{4}-\d{2}-\d{2}$/.test(p.date||"") &&
      Number.isFinite(Date.parse(p.date)) && (!p.generated_utc || validTime(p.generated_utc));
  if (!validTime(path==="/sports.json" ? p.updated_utc : p.generated_utc)) return false;
  if (path==="/outcome_predictions.json") return p.scope==="TEAM_OUTCOME_RESEARCH" &&
      p.calibrated===false && Array.isArray(p.results) && Array.isArray(p.locked_results) && p.lock_policy===1;
  if (path==="/historical_results.json") return Array.isArray(p.segments);
  return true;
}
async function validatedResponse(path,response) {
  if (!response || !response.ok) return null;
  try { const p=await response.clone().json(); return validSnapshot(path,p) ? p : null; } catch { return null; }
}

export default {
  async scheduled(event,env,ctx){ctx.waitUntil(privateRefresh(env));ctx.waitUntil(runExternalRecovery(env));ctx.waitUntil(runOvernightRecovery(env));},
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/private" || url.pathname === "/api/private-markets") return privateRoute(request,env);
    if (url.pathname === LIVE_PATH && request.method === "GET") return serveLive(url,ctx);
    if (!PUBLIC_FILES.has(url.pathname) || request.method !== "GET") {
      return env.ASSETS.fetch(request);
    }
    // Discard caller-controlled query strings for cache identity.
    const cacheKey = new Request(url.origin + url.pathname + "?cache-schema=7");
    const cache = caches.default;
    const cached = await cache.match(cacheKey);
    if (cached && await validatedResponse(url.pathname,cached)) return cached;
    try {
      // Use a server-controlled minute bucket, not caller parameters, to bypass stale upstream CDN variants.
      const bucket = Math.floor(Date.now() / (TTL * 1000));
      const result = await fetch(RAW + url.pathname + "?snapshot=" + bucket, {
        cf: { cacheTtl: 0, cacheEverything: false },
        headers: { "Accept": "application/json", "Cache-Control": "no-cache" },
        signal: AbortSignal.timeout(url.pathname === "/sports.json" ? 20000 : 8000)
      });
      if (!result.ok) throw Error("upstream HTTP " + result.status);
      let payload = await result.json();
      if (!validSnapshot(url.pathname,payload)) throw Error("invalid upstream snapshot");
      let source = "github-main";
      // A CDN may serve a valid but older document than the current release.
      if ((url.pathname === "/sports.json" && Date.now()-Date.parse(payload.updated_utc)>300000) ||
          url.pathname === "/outcome_predictions.json") {
        try {
          const packaged = await (await env.ASSETS.fetch(request)).json();
          const isOutcome = url.pathname === "/outcome_predictions.json";
          const newer = isOutcome
            ? packaged.lock_policy === 1 && Array.isArray(packaged.locked_results) &&
              Array.isArray(packaged.predictions) &&
              (!payload.lock_policy || Date.parse(packaged.generated_utc)>Date.parse(payload.generated_utc) ||
                (packaged.generated_utc===payload.generated_utc && Date.parse(packaged.locks_finalized_utc??packaged.generated_utc)>Date.parse(payload.locks_finalized_utc??payload.generated_utc)))
            : Array.isArray(packaged.games) && Date.parse(packaged.updated_utc)>Date.parse(payload.updated_utc);
          if (validSnapshot(url.pathname,packaged) && newer) {
            payload=packaged;
            source="newer-deployed-snapshot";
          }
        } catch { /* Keep the available upstream data. */ }
      }
      const response = new Response(JSON.stringify(payload), {
        headers: {
          "Content-Type": "application/json; charset=utf-8",
          "Cache-Control": "public, max-age=" + TTL,
          "X-OmniQuant-Source": source
        }
      });
      ctx.waitUntil(cache.put(cacheKey, response.clone()).catch(() => {}));
      return response;
    } catch {
      let fallback;
      try { fallback=await env.ASSETS.fetch(request); } catch {}
      if (!await validatedResponse(url.pathname,fallback)) {
        return new Response(JSON.stringify({status:"SNAPSHOT_UNAVAILABLE",mode:"TRACK_ONLY"}),{status:503,
          headers:{"Content-Type":"application/json","Cache-Control":"no-store","X-OmniQuant-Source":"unavailable"}});
      }
      const headers = new Headers(fallback.headers);
      headers.set("X-OmniQuant-Source", "deployed-fallback");
      headers.set("Cache-Control", "no-store");
      return new Response(fallback.body, {status: fallback.status, headers});
    }
  }
};

