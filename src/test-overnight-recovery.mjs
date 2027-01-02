import assert from "node:assert/strict";
import {checkOvernightRecovery} from "./overnight-recovery.mjs";
const now=Date.parse("2027-01-02T07:15:00Z"),env={OMNIQUANT_RECOVERY_GH_TOKEN:"fixture-only"};
async function check(runs,{time=now,token=env,status=200,throwPost=false}={}){
 const calls=[];
 const r=await checkOvernightRecovery(token,{now:time,fetcher:async(url,init)=>{
  calls.push({url,init});
  assert.equal(init.redirect,"manual");
  assert(url.includes("/overnight-backtest.yml/"));
  if(init.method==="POST"){
   assert.deepEqual(JSON.parse(init.body),{ref:"main",inputs:{ml_lab_recovery_only:"true"}});
   if(throwPost)throw Error("ambiguous post");
   return new Response(null,{status:204});
  }
  return new Response(JSON.stringify({workflow_runs:runs}),{status});
 }});
 assert(calls.filter(x=>x.init.method==="POST").length<=1);
 return {action:r.action,calls:calls.length};
}
assert.deepEqual(await check([],{time:now-31*60000}),{action:"OUTSIDE_WINDOW",calls:0});
assert.deepEqual(await check([],{time:now+16*60000}),{action:"OUTSIDE_WINDOW",calls:0});
assert.deepEqual(await check([],{token:{}}),{action:"NOT_CONFIGURED",calls:0});
assert.deepEqual(await check([]),{action:"DISPATCHED_ML_LAB_ONLY",calls:2});
const prior={id:1,status:"completed",created_at:"2027-01-02T07:00:00Z"};
assert.deepEqual(await check([prior]),{action:"ALREADY_ATTEMPTED",calls:1});
assert.deepEqual(await check([{...prior,status:"queued"}]),{action:"ALREADY_ACTIVE",calls:1});
assert.deepEqual(await check([{...prior,created_at:"2027-01-02T06:15:00Z",run_started_at:"2027-01-02T07:01:00Z"}]),{action:"ALREADY_ATTEMPTED",calls:1});
assert.deepEqual(await check([null]),{action:"INVALID_METADATA",calls:1});
assert.deepEqual(await check([],{status:401}),{action:"CHECK_FAILED",calls:1});
assert.deepEqual(await check([],{throwPost:true}),{action:"CHECK_FAILED",calls:2});
assert.deepEqual(await check([],{time:Date.parse("2027-07-01T06:15:00Z")}),{action:"DISPATCHED_ML_LAB_ONLY",calls:2});
console.log("11 overnight recovery cases passed; no real API calls");
