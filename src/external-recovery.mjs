/** Independent Cloudflare cron, fixed repository and recovery workflow only. */
const ROOT = "https://api.github.com/repos/edubcnb-blip/quantnotpruvate/actions/workflows/main.yml";
const RAW = "https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/main/";
// Preventive recovery target; the public stale classification remains 45 minutes.
const AGE = 25 * 60_000, COOLDOWN = 30 * 60_000, DEADLINE_MIN_GAP = 5 * 60_000, TIMEOUT = 8000;
// GitHub creates a dispatched run a few seconds after the Worker checks it.
// Do not lose a whole 15-minute scheduler tick to this small clock offset.
const MAX_COOLDOWN_WAIT = 10_000;
const delay = ms => new Promise(resolve => setTimeout(resolve,ms));
const TRANSIENT = new Set([408, 500, 502, 503, 504]);
// Use the standard AbortController API rather than a runtime-specific
// AbortSignal.timeout implementation. Keep secrets and exception text out of logs.
const errorKind = e => ["AbortError","TimeoutError","TypeError","SyntaxError"].includes(e?.name)
  ? e.name : "OtherError";
async function request(fetcher, url, init, parse = false) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT);
  try {
    // Manual redirects are supported by this Worker's pinned compatibility date.
    // Never follow a redirect: return its status to the existing fail-closed gate.
    const response = await fetcher(url,{...init,redirect:"manual",signal:controller.signal});
    return {status:response.status,ok:response.ok,doc:parse && response.ok ? await response.json() : null};
  } finally { clearTimeout(timer); }
}
// GET is safe to repeat once on transport failure or a transient server error.
// Do not retry authorization, rate limits, invalid JSON or ambiguous POSTs.
async function readJSON(fetcher,url,headers) {
  for (let attempt=0; attempt<2; attempt++) {
    try {
      const response=await request(fetcher,url,{headers},true);
      if(attempt===0 && TRANSIENT.has(response.status)) continue;
      return response;
    } catch(e) {
      if(attempt===0 && errorKind(e)!=="SyntaxError") continue;
      throw e;
    }
  }
}
const ACTIVE = new Set(["queued", "in_progress", "requested", "waiting", "pending"]);
const FILES = {sports:"sports.json",outcomes:"outcome_predictions.json",totals:"model_predictions.json",reports:"daily_reports.json"};
const dateFormatter = new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit"});
const stamp = v => typeof v === "string" && /(?:Z|[+-]\d\d:\d\d)$/.test(v) ? Date.parse(v) : NaN;
const fresh = (v, now) => Number.isFinite(v) && v <= now && now - v <= AGE;
const digits = v => typeof v === "number" && Number.isSafeInteger(v) && v > 0;
const hash = v => typeof v === "string" && /^[0-9a-f]{64}$/.test(v);
function etDay(ms) {
  const p = Object.fromEntries(dateFormatter.formatToParts(ms).map(({type,value})=>[type,value]));
  return p.year+"-"+p.month+"-"+p.day;
}
// A due report must not wait for the ordinary freshness threshold.
// The workflow records the outcome (including MISSED) using its actual clock.
function reportDue(p,now) {
  const due=(Array.isArray(p?.report_slots)?p.report_slots:[]).filter(r =>
    ["PENDING","AWAITING_SOURCE"].includes(r?.status) &&
    Number.isFinite(stamp(r.scheduled_utc)) && stamp(r.scheduled_utc)<=now).map(r=>stamp(r.scheduled_utc));
  return due.length?Math.max(...due):null;
}
function receiptValid(p,run,day,now) {
  const t=stamp(p?.captured_utc);
  return p?.schema_version===1 && p.scope==="PUBLIC_RESEARCH_ONLY" && p.mode==="TRACK_ONLY" &&
    p.status==="RECORDED" && p.run_id===String(run.id) && p.attempt===String(run.run_attempt) &&
    p.eastern_date===day && fresh(t,now) && etDay(t)===day &&
    p.snapshot_path==="research_state/backend_runs/"+day+"/"+run.id+"."+run.run_attempt+".json.gz" &&
    hash(p.snapshot_sha256) && typeof p.source_commit==="string" && /^[0-9a-f]{40}$/.test(p.source_commit) &&
    Object.entries(FILES).every(([name,file])=>{
      const s=p.sources?.[name], st=stamp(s?.source_timestamp);
      return s?.source===file && s.status==="FRESH" && hash(s.source_sha256) && fresh(st,now) && st<=t &&
        Number.isSafeInteger(s.row_count) && s.row_count>=0;
    });
}
export async function checkExternalRecovery(env,{fetcher=(url,init)=>globalThis.fetch(url,init),clock=Date.now,now=clock(),sleep=delay,allowCooldownWait=true}={}) {
  const result=(action,extra={})=>({action,checked_utc:new Date(now).toISOString(),...extra});
  const rawToken=env?.OMNIQUANT_RECOVERY_GH_TOKEN;
  const token=typeof rawToken==="string" ? rawToken.trim() : "";
  if(!token) return result("NOT_CONFIGURED");
  if(/[\r\n]/.test(token)) return result("CHECK_FAILED",{stage:"runs",error_type:"InvalidCredentialFormat"});
  const apiHeaders={Authorization:"Bearer "+token,Accept:"application/vnd.github+json","User-Agent":"OmniQuant-Recovery/1","X-GitHub-Api-Version":"2022-11-28"};
  let stage="runs";
  try {
    const list=await readJSON(fetcher,ROOT+"/runs?branch=main&per_page=30",apiHeaders);
    if(!list.ok) return result("CHECK_FAILED",{stage:"runs",http_status:list.status});
    const runs=list.doc?.workflow_runs;
    if(!Array.isArray(runs) || runs.some(r=>!r || !digits(r.id) || !digits(r.run_attempt) ||
      !["completed",...ACTIVE].includes(r.status) || !Number.isFinite(stamp(r.created_at)) || typeof r.event!=="string"))
      return result("CHECK_FAILED",{stage:"invalid_runs"});
    if(runs.some(r=>ACTIVE.has(r.status))) return result("BACKEND_ALREADY_ACTIVE");
    const recent=runs.filter(r=>r.status==="completed" && r.conclusion==="success" && fresh(stamp(r.updated_at),now))
      .sort((a,b)=>stamp(b.updated_at)-stamp(a.updated_at)).slice(0,4);
    let due=null;
    receipts: for(const run of recent) {
      const days=[...new Set([run.updated_at,run.run_started_at,run.created_at].map(stamp).filter(Number.isFinite).map(etDay))];
      for(const day of days) {
        const url=RAW+"research_state/backend_runs/"+day+"/"+run.id+"."+run.run_attempt+".json?check="+Math.floor(now/900000);
        stage="receipt";
        const response=await readJSON(fetcher,url,{Accept:"application/json","Cache-Control":"no-cache"});
        if(response.status===404) continue;
        if(!response.ok) return result("CHECK_FAILED",{stage:"receipt",http_status:response.status});
        const p=response.doc;
        if(receiptValid(p,run,day,now)) {
          due=reportDue(p,now);
          if(due!==null) break receipts;
          return result("HEALTHY",{run_id:run.id,attempt:run.run_attempt,captured_utc:p.captured_utc});
        }
      }
    }
    // Bypass the usual cooldown once for a newly due report only; never if
    // an intervening run exists or a dispatch was requested <5 minutes ago.
    const deadlineOverride=due!==null && due>=now-45*60_000 &&
      runs.every(r=>stamp(r.created_at)<due && now-stamp(r.created_at)>=DEADLINE_MIN_GAP);
    const dispatchTimes=runs.filter(r=>r.event==="workflow_dispatch").map(r=>stamp(r.created_at));
    if(dispatchTimes.some(t=>t>now)) return result("RECOVERY_COOLDOWN");
    const remaining=dispatchTimes.length ? Math.max(...dispatchTimes)+COOLDOWN-now : 0;
    if(remaining>0 && !deadlineOverride) {
      // Wait once, without relaxing the actual 30-minute gap. Then repeat
      // the complete read-only gate using the real clock (including active
      // run and receipt checks). Never retry a POST or wait recursively.
      if(allowCooldownWait && remaining<MAX_COOLDOWN_WAIT) {
        const wait=remaining+1;
        await sleep(wait);
        const rechecked=await checkExternalRecovery(env,{fetcher,clock,now:clock(),sleep,allowCooldownWait:false});
        return {...rechecked,cooldown_wait_ms:wait};
      }
      return result("RECOVERY_COOLDOWN",{cooldown_remaining_ms:remaining});
    }
    stage="dispatch";
    const dispatch=await request(fetcher,ROOT+"/dispatches",{method:"POST",headers:{...apiHeaders,"Content-Type":"application/json"},
      body:JSON.stringify({ref:"main",inputs:{recovery_only:"true"}})});
    return [200,204].includes(dispatch.status) ? result("DISPATCHED_FREE_ONLY") :
      result("CHECK_FAILED",{stage:"dispatch",http_status:dispatch.status});
  } catch(e) { return result("CHECK_FAILED",{stage,error_type:errorKind(e),dispatch_outcome:stage==="dispatch"?"UNKNOWN_DO_NOT_RETRY":undefined}); }
}
export async function runExternalRecovery(env) {
  const result=await checkExternalRecovery(env);
  const log=["CHECK_FAILED","NOT_CONFIGURED"].includes(result.action)?console.error:console.log;
  log("OMNIQUANT_EXTERNAL_RECOVERY",JSON.stringify(result));
  return result;
}

