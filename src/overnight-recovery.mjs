// Independent, existing cron fallback for the isolated ML Lab ONLY.
// No provider requests, new cron, new credentials, or automatic promotion.
const ROOT="https://api.github.com/repos/edubcnb-blip/quantnotpruvate/actions/workflows/overnight-backtest.yml";
const ACTIVE=new Set(["queued","in_progress","requested","waiting","pending"]);
const fmt=new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
function parts(t){return Object.fromEntries(fmt.formatToParts(t).map(x=>[x.type,x.value]));}
function sameDay(a,b){return ["year","month","day"].every(k=>a[k]===b[k]);}
async function request(fetcher,url,init){
 const c=new AbortController(),timer=setTimeout(()=>c.abort(),8000);
 try{return await fetcher(url,{...init,redirect:"manual",signal:c.signal});}
 finally{clearTimeout(timer);}
}
export async function checkOvernightRecovery(env,{fetcher=(url,init)=>globalThis.fetch(url,init),now=Date.now()}={}){
 const result=(action,extra={})=>({action,checked_utc:new Date(now).toISOString(),...extra});
 const local=parts(now);
 if(local.hour!=="02"||+local.minute<15||+local.minute>30)return result("OUTSIDE_WINDOW");
 const token=typeof env?.OMNIQUANT_RECOVERY_GH_TOKEN==="string"?env.OMNIQUANT_RECOVERY_GH_TOKEN.trim():"";
 if(!token)return result("NOT_CONFIGURED");
 if(/[\r\n]/.test(token))return result("CHECK_FAILED");
 const headers={Authorization:"Bearer "+token,Accept:"application/vnd.github+json","User-Agent":"OmniQuant-Overnight-Recovery/1"};
 let stage="runs";
 try{
  const response=await request(fetcher,ROOT+"/runs?branch=main&per_page=30",{headers});
  if(!response.ok)return result("CHECK_FAILED",{stage,http_status:response.status});
  const runs=(await response.json())?.workflow_runs;
  if(!Array.isArray(runs)||runs.some(r=>!r||!Number.isSafeInteger(r.id)||!Number.isFinite(Date.parse(r.created_at))||!["completed",...ACTIVE].includes(r.status)))return result("INVALID_METADATA");
  if(runs.some(r=>ACTIVE.has(r.status)))return result("ALREADY_ACTIVE");
  if(runs.some(r=>[r.created_at,r.run_started_at].some(stamp=>{
    const t=Date.parse(stamp); if(!Number.isFinite(t))return false;
    const p=parts(t);return sameDay(p,local)&&p.hour==="02";
  })))return result("ALREADY_ATTEMPTED");
  stage="dispatch";
  const d=await request(fetcher,ROOT+"/dispatches",{method:"POST",headers:{...headers,"Content-Type":"application/json"},body:JSON.stringify({ref:"main",inputs:{ml_lab_recovery_only:"true"}})});
  return [200,204].includes(d.status)?result("DISPATCHED_ML_LAB_ONLY"):result("CHECK_FAILED",{stage,http_status:d.status});
 }catch{return result("CHECK_FAILED",{stage,dispatch_outcome:stage==="dispatch"?"UNKNOWN_DO_NOT_RETRY":undefined});}
}
export async function runOvernightRecovery(env){
 const r=await checkOvernightRecovery(env);
 if(r.action!=="OUTSIDE_WINDOW")console.log("OMNIQUANT_OVERNIGHT_RECOVERY",JSON.stringify(r));
 return r;
}
