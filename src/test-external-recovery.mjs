import assert from "node:assert/strict";
import {checkExternalRecovery} from "./external-recovery.mjs";
const now=Date.parse("2026-12-25T05:05:00Z");
const env={OMNIQUANT_RECOVERY_GH_TOKEN:"test-credential-never-log"};
const run={id:123,run_attempt:1,status:"completed",conclusion:"success",event:"schedule",created_at:"2026-12-25T04:48:00Z",run_started_at:"2026-12-25T04:49:00Z",updated_at:"2026-12-25T05:01:00Z"};
const p={schema_version:1,scope:"PUBLIC_RESEARCH_ONLY",mode:"TRACK_ONLY",status:"RECORDED",run_id:"123",attempt:"1",eastern_date:"2026-12-24",captured_utc:"2026-12-25T04:57:00Z",source_commit:"a".repeat(40),snapshot_sha256:"b".repeat(64),snapshot_path:"research_state/backend_runs/2026-12-24/123.1.json.gz",sources:Object.fromEntries(Object.entries({sports:"sports.json",totals:"model_predictions.json",reports:"daily_reports.json",outcomes:"outcome_predictions.json"}).map(([k,v])=>[k,{source:v,source_sha256:"c".repeat(64),source_timestamp:"2026-12-25T04:55:00Z",status:"FRESH",row_count:1}]))};
const json=(v,status=200)=>new Response(JSON.stringify(v),{status});
async function check(runs,receipt=p,opts={}) {
  const calls=[];
  const fetcher=async (url,init)=>{
    calls.push({url,init});
    assert.equal(init.redirect,"manual");
    if(url.includes("/runs?")){
      assert.equal(init.headers.Authorization,"Bearer "+env.OMNIQUANT_RECOVERY_GH_TOKEN);
      return opts.listStatus?json({},opts.listStatus):json({workflow_runs:runs});
    }
    if(url.includes("raw.githubusercontent.com")){
      assert(!init.headers.Authorization);
      assert(url.startsWith("https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/main/research_state/backend_runs/"));
      return url.includes("2026-12-24")? json(receipt,opts.receiptStatus??200):json({},404);
    }
    assert(url.endsWith("/actions/workflows/main.yml/dispatches"));
    assert.equal(init.method,"POST");
    assert.deepEqual(JSON.parse(init.body),{ref:"main",inputs:{recovery_only:"true"}});
    return new Response(null,{status:opts.dispatchStatus??204});
  };
  const r=await checkExternalRecovery(opts.env??env,{now,fetcher});
  assert(!JSON.stringify(r).includes(env.OMNIQUANT_RECOVERY_GH_TOKEN));
  assert(calls.filter(c=>c.init.method==="POST").length<=1);
  return {action:r.action,calls};
}
assert.deepEqual(await check([],p,{env:{}}),{action:"NOT_CONFIGURED",calls:[]});
assert.equal((await check([{...run,status:"in_progress"}])).action,"BACKEND_ALREADY_ACTIVE");
assert.equal((await check([run])).action,"HEALTHY");
assert.equal((await check([])).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([run],{...p,run_id:"999"})).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([run],{...p,snapshot_sha256:"bad"})).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([run],{...p,captured_utc:"2026-12-25T03:00:00Z"})).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([run],{...p,sources:{...p.sources,sports:{...p.sources.sports,source_timestamp:"2026-12-25T04:00:00Z"}}})).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([{...run,event:"workflow_dispatch"}],null)).action,"RECOVERY_COOLDOWN");
for (const status of [401,403,429,500]) {
  const r=await check([],p,{listStatus:status});assert.equal(r.action,"CHECK_FAILED");assert.equal(r.calls.length,status===500?2:1);
}
assert.equal((await check([run],p,{receiptStatus:403})).action,"CHECK_FAILED");
assert.equal((await check([run],p,{receiptStatus:404})).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([null])).action,"CHECK_FAILED");
assert.equal((await check([],p,{dispatchStatus:403})).action,"CHECK_FAILED");
// Exercise the production compatibility path without AbortSignal.timeout.
const originalTimeout=AbortSignal.timeout;
try {
  AbortSignal.timeout=undefined;
  assert.equal((await check([run])).action,"HEALTHY");
} finally { AbortSignal.timeout=originalTimeout; }

let calls=0;
let result=await checkExternalRecovery(env,{now,fetcher:async (url,init)=>{
  assert(init.signal instanceof AbortSignal);
  if(++calls===1) throw new TypeError("secret transport text "+env.OMNIQUANT_RECOVERY_GH_TOKEN);
  if(url.includes("/runs?")) return json({workflow_runs:[run]});
  return json(p);
}});
assert.equal(result.action,"HEALTHY");
assert.equal(calls,4);
calls=0;
result=await checkExternalRecovery(env,{now,fetcher:async()=>{calls++; throw new TypeError(env.OMNIQUANT_RECOVERY_GH_TOKEN);}});
assert.equal(calls,2);
assert.equal(result.action,"CHECK_FAILED");
assert.equal(result.stage,"runs");
assert.equal(result.error_type,"TypeError");
assert(!JSON.stringify(result).includes(env.OMNIQUANT_RECOVERY_GH_TOKEN));
calls=0;
result=await checkExternalRecovery(env,{now,fetcher:async(url)=>{
  calls++;
  if(url.includes("/runs?")) return json({workflow_runs:[run]});
  throw new TypeError("receipt transport");
}});
assert.equal(result.stage,"receipt");
assert.equal(calls,3);
calls=0;
result=await checkExternalRecovery(env,{now,fetcher:async(url)=>{
  calls++;
  if(url.includes("/runs?")) return new Response("invalid json",{status:200});
  throw Error("must not dispatch");
}});
assert.equal(result.error_type,"SyntaxError");
assert.equal(calls,1);
calls=0;
result=await checkExternalRecovery(env,{now,fetcher:async(url,init)=>{
  calls++;
  if(url.includes("/runs?")) return json({workflow_runs:[]});
  assert.equal(init.method,"POST");
  throw new TypeError("ambiguous dispatch");
}});
assert.equal(result.stage,"dispatch");
assert.equal(result.dispatch_outcome,"UNKNOWN_DO_NOT_RETRY");
assert.equal(calls,2);
// Cloudflare's pinned pre-2026-12-22 compatibility date must not require redirect:error.
for (const status of [301,302,303,307,308]) {
  const r=await check([],p,{listStatus:status});
  assert.equal(r.action,"CHECK_FAILED");
  assert.equal(r.calls.length,1);
}
const redirectedDispatch=await check([],p,{dispatchStatus:307});
assert.equal(redirectedDispatch.action,"CHECK_FAILED");
assert.equal(redirectedDispatch.calls.length,2);
assert.equal((await check([run],p,{env:{OMNIQUANT_RECOVERY_GH_TOKEN:"  "+env.OMNIQUANT_RECOVERY_GH_TOKEN+"\n"}})).action,"HEALTHY");
assert.deepEqual(await check([],p,{env:{OMNIQUANT_RECOVERY_GH_TOKEN:"bad\r\ninternal"}}),{action:"CHECK_FAILED",calls:[]});
const oldFetch=globalThis.fetch;
let globalCalls=0;
try {
  globalThis.fetch=async function(url,init) {
    // Workers-compatible shim: default path invokes global fetch directly.
    assert.equal(this,globalThis);
    assert.equal(init.redirect,"manual");
    globalCalls++;
    if(url.includes("/runs?")) return json({workflow_runs:[run]});
    return json(p);
  };
  assert.equal((await checkExternalRecovery(env,{now})).action,"HEALTHY");
  assert.equal(globalCalls,3);
} finally { globalThis.fetch=oldFetch; }
// Preventive freshness target and bounded dispatch cooldown are aligned with Python.
const atAge = minutes => new Date(now-minutes*60_000).toISOString();
const receiptAt = minutes => ({...p,captured_utc:atAge(minutes),sources:Object.fromEntries(
  Object.entries(p.sources).map(([k,v])=>[k,{...v,source_timestamp:atAge(minutes)}]))});
assert.equal((await check([run],receiptAt(25))).action,"HEALTHY");
assert.equal((await check([run],receiptAt(26))).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([{...run,event:"workflow_dispatch",created_at:atAge(29)}],null)).action,"RECOVERY_COOLDOWN");
assert.equal((await check([{...run,event:"workflow_dispatch",created_at:atAge(30)}],null)).action,"DISPATCHED_FREE_ONLY");
for (const status of ["PENDING","AWAITING_SOURCE"]) {
  assert.equal((await check([run],{...p,report_slots:[{status,scheduled_utc:atAge(1)}]})).action,"DISPATCHED_FREE_ONLY");
}
for (const status of ["RECORDED","MISSED"]) {
  assert.equal((await check([run],{...p,report_slots:[{status,scheduled_utc:atAge(1)}]})).action,"HEALTHY");
}
assert.equal((await check([run],{...p,report_slots:[{status:"PENDING",scheduled_utc:new Date(now+60_000).toISOString()}]})).action,"HEALTHY");
const dueReceipt={...p,report_slots:[{status:"PENDING",scheduled_utc:atAge(1)}]};
const olderDispatch={...run,event:"workflow_dispatch"};
assert.equal((await check([olderDispatch],dueReceipt)).action,"DISPATCHED_FREE_ONLY");
assert.equal((await check([{...olderDispatch,created_at:atAge(2)}],dueReceipt)).action,"RECOVERY_COOLDOWN");
assert.equal((await check([olderDispatch,{...run,id:124,created_at:atAge(0)}],dueReceipt)).action,"RECOVERY_COOLDOWN");
assert.equal((await check([olderDispatch,{...run,id:124,status:"queued"}],dueReceipt)).action,"BACKEND_ALREADY_ACTIVE");
// Observed production pattern: cron 55.35 seconds, GitHub created at 57.
// Wait the real remaining time, re-query, and never POST before 30 minutes.
async function nearBoundary({remaining=1650,advance=true,secondRuns=null}={}) {
  let clockTime=now, reads=0, posts=0, waited=0;
  const recent={...run,event:"workflow_dispatch",conclusion:"failure",
    created_at:new Date(now-30*60_000+remaining).toISOString()};
  const r=await checkExternalRecovery(env,{
    clock:()=>clockTime,
    sleep:async ms=>{waited+=ms;if(advance) clockTime+=ms;},
    fetcher:async(url,init)=>{
      if(url.includes("/runs?")) {
        ++reads;
        return json({workflow_runs:reads===2 && secondRuns!==null?secondRuns:[recent]});
      }
      assert.equal(init.method,"POST");
      assert(clockTime>=Date.parse(recent.created_at)+30*60_000);
      ++posts;
      assert.deepEqual(JSON.parse(init.body),{ref:"main",inputs:{recovery_only:"true"}});
      return new Response(null,{status:204});
    }});
  return {r,reads,posts,waited};
}
let boundary=await nearBoundary();
assert.equal(boundary.r.action,"DISPATCHED_FREE_ONLY");
assert.equal(boundary.r.cooldown_wait_ms,1651);
assert.equal(boundary.reads,2);
assert.equal(boundary.posts,1);
boundary=await nearBoundary({remaining:10001});
assert.equal(boundary.r.action,"RECOVERY_COOLDOWN");
assert.equal(boundary.waited,0);
assert.equal(boundary.posts,0);
boundary=await nearBoundary({advance:false});
assert.equal(boundary.r.action,"RECOVERY_COOLDOWN");
assert.equal(boundary.reads,2);
assert.equal(boundary.posts,0);
boundary=await nearBoundary({secondRuns:[{...run,status:"queued"}]});
assert.equal(boundary.r.action,"BACKEND_ALREADY_ACTIVE");
assert.equal(boundary.posts,0);
boundary=await nearBoundary({secondRuns:[{...run,event:"workflow_dispatch",conclusion:"failure",created_at:new Date(now).toISOString()}]});
assert.equal(boundary.r.action,"RECOVERY_COOLDOWN");
assert.equal(boundary.posts,0);
console.log("External recovery assertions passed; no real API calls");

