export async function uploadSlip(request, env) {
 if(request.method !== 'POST') return new Response('Method not allowed',{status:405});
 if(!env.SLIP_BUCKET) return new Response('Storage not configured',{status:503});
 if(Number(request.headers.get('content-length')||0)>11000000) return new Response('Too large',{status:413});
 try {
 const file=(await request.formData()).get('screenshot');
 if(!(file instanceof File)||file.size===0||file.size>10000000||!['image/png','image/jpeg','image/webp'].includes(file.type)) return new Response('Invalid image',{status:400});
 const id=crypto.randomUUID(), submittedAt=new Date().toISOString();
 await env.SLIP_BUCKET.put('incoming/'+id,file.stream(),{httpMetadata:{contentType:file.type},customMetadata:{participant:'test-01',submittedAt,status:'pending_review'}});
 return Response.json({id,submittedAt},{status:201});
 } catch {return new Response('Upload failed',{status:500});}
}
