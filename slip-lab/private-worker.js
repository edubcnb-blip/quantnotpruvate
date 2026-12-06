// Deploy separately from public dashboard. Secrets and private bucket required.
const json=(data,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
async function same(a,b){if(!a||!b)return false;const enc=new TextEncoder();const x=new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(a))),y=new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(b)));let d=0;for(let i=0;i<x.length;i++)d|=x[i]^y[i];return d===0}
export default {async fetch(req,env){
const path=new URL(req.url).pathname;
if(!env.PARTICIPANT_TOKEN||!env.ADMIN_TOKEN||!env.SLIP_BUCKET)return json({error:'Not configured'},503);
const token=req.headers.get('Authorization')?.replace(/^Bearer /,'');
const admin=await same(token,env.ADMIN_TOKEN),participant=await same(token,env.PARTICIPANT_TOKEN);
if(!admin&&!participant)return json({error:'Unauthorized'},401);
try{
if(path==='/api/slips'&&req.method==='POST'&&participant){
if(Number(req.headers.get('content-length')||0)>11000000)return json({error:'Too large'},413);
const f=await req.formData(),file=f.get('screenshot'),raw=f.get('selections');
let legs=[];if(raw){legs=JSON.parse(raw);if(!Array.isArray(legs)||legs.length>30||legs.some(x=>!x||typeof x.selection!=='string'||!x.selection.trim()||x.selection.length>300||!Number.isInteger(x.odds)||Math.abs(x.odds)<100||Math.abs(x.odds)>100000))return json({error:'Invalid selections or American odds'},400);}
const hasFile=file instanceof File&&file.size>0;
if(!hasFile&&!legs.length)return json({error:'Screenshot or selections required'},400);
if(hasFile&&(file.size>10000000||!['image/png','image/jpeg','image/webp'].includes(file.type)))return json({error:'Invalid image'},400);
if(legs.length&&f.get('confirmed')!=='yes')return json({error:'Confirm selections first'},400);
const id=crypto.randomUUID(),submittedAt=new Date().toISOString();
if(hasFile)await env.SLIP_BUCKET.put('images/'+id,file.stream(),{httpMetadata:{contentType:file.type}});
const record={id,participant:'test-01',submittedAt,hasFile,legs:legs.map(x=>({selection:x.selection,odds:x.odds})),status:legs.length?'confirmed':'pending_review'};
try{await env.SLIP_BUCKET.put('records/'+id,JSON.stringify(record));}catch(e){if(hasFile)await env.SLIP_BUCKET.delete('images/'+id);throw e;}
return json({id,submittedAt,status:record.status},201);
}
if(path==='/api/admin/slips'&&req.method==='GET'&&admin){
const cursor=new URL(req.url).searchParams.get('cursor')||undefined;
const page=await env.SLIP_BUCKET.list({prefix:'records/',limit:50,cursor});
const records=await Promise.all(page.objects.map(async o=>{const v=await env.SLIP_BUCKET.get(o.key);return v?await v.json():null}));
return json({records:records.filter(Boolean),cursor:page.truncated?page.cursor:null});
}
return json({error:'Not found'},404);
}catch{return json({error:'Request failed'},400)}
}};
