/** Independent Cloudflare cron, fixed repository and recovery workflow only. */
const ROOT = "https://api.github.com/repos/edubcnb-blip/quantnotpruvate/actions/workflows/main.yml";
const RAW = "https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/main/";
const AGE = 45 * 60_000, COOLDOWN = 60 * 60_000;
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
export async function checkExternalRecovery(env,{fetcher=fetch,now=Date.now()}={}) {
  const result=(action,extra={})=>({action,checked_utc:new Date(now).toISOString(),...extra});
  const token=env?.OMNIQUANT_RECOVERY_GH_TOKEN;
  if(typeof token!=="string" || !token.trim()) return result("NOT_CONFIGURED");
  const apiHeaders={Authorization:"Bearer "+token,Accept:"application/vnd.github+json","User-Agent":"OmniQuant-Recovery/1","X-GitHub-Api-Version":"2022-11-28"};
  const read=(url,headers)=>fetcher(url,{headers,redirect:"error",signal:AbortSignal.timeout(8000)});
  try {
    const list=await read(ROOT+"/runs?branch=main&per_page=30",apiHeaders);
    if(!list.ok) return result("CHECK_FAILED",{stage:"runs",http_status:list.status});
    const runs=(await list.json())?.workflow_runs;
    if(!Array.isArray(runs) || runs.some(r=>!r || !digits(r.id) || !digits(r.run_attempt) ||
      !["completed",...ACTIVE].includes(r.status) || !Number.isFinite(stamp(r.created_at)) || typeof r.event!=="string"))
      return result("CHECK_FAILED",{stage:"invalid_runs"});
    if(runs.some(r=>ACTIVE.has(r.status))) return result("BACKEND_ALREADY_ACTIVE");
    const recent=runs.filter(r=>r.status==="completed" && r.conclusion==="success" && fresh(stamp(r.updated_at),now))
      .sort((a,b)=>stamp(b.updated_at)-stamp(a.updated_at)).slice(0,4);
    for(const run of recent) {
      const days=[...new Set([run.updated_at,run.run_started_at,run.created_at].map(stamp).filter(Number.isFinite).map(etDay))];
      for(const day of days) {
        const url=RAW+"research_state/backend_runs/"+day+"/"+run.id+"."+run.run_attempt+".json?check="+Math.floor(now/900000);
        const response=await read(url,{Accept:"application/json","Cache-Control":"no-cache"});
        if(response.status===404) continue;
        if(!response.ok) return result("CHECK_FAILED",{stage:"receipt",http_status:response.status});
        const p=await response.json();
        if(receiptValid(p,run,day,now)) return result("HEALTHY",{run_id:run.id,attempt:run.run_attempt,captured_utc:p.captured_utc});
      }
    }
    if(runs.some(r=>r.event==="workflow_dispatch" && (stamp(r.created_at)>now || now-stamp(r.created_at)<COOLDOWN)))
      return result("RECOVERY_COOLDOWN");
    const dispatch=await fetcher(ROOT+"/dispatches",{method:"POST",headers:{...apiHeaders,"Content-Type":"application/json"},
      body:JSON.stringify({ref:"main",inputs:{recovery_only:"true"}}),redirect:"error",signal:AbortSignal.timeout(8000)});
    return [200,204].includes(dispatch.status) ? result("DISPATCHED_FREE_ONLY") :
      result("CHECK_FAILED",{stage:"dispatch",http_status:dispatch.status});
  } catch { return result("CHECK_FAILED",{stage:"network_or_invalid_response"}); }
}
export async function runExternalRecovery(env) {
  const result=await checkExternalRecovery(env);
  console.log("OMNIQUANT_EXTERNAL_RECOVERY",JSON.stringify(result));
  return result;
}
