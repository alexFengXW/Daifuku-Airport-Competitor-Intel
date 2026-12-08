/* Built asset bytes and source IDs are appended by scripts/build_site_worker.mjs. */
const TYPES={html:'text/html; charset=utf-8',css:'text/css; charset=utf-8',js:'text/javascript; charset=utf-8',json:'application/json; charset=utf-8',png:'image/png',svg:'image/svg+xml; charset=utf-8'};
const reply=(body,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
const originHeaders={'Content-Security-Policy':"default-src 'self' https: data:; img-src 'self' https: data:; script-src 'self'; style-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'self'",'X-Content-Type-Options':'nosniff'};

async function handle(request,env){
  const url=new URL(request.url),pathname=url.pathname;
  if(pathname==='/api/link-reports/summary' && request.method==='GET'){
    if(!env.DB)return reply({error:'storage_unavailable'},503);
    const rows=await env.DB.prepare('SELECT reason,status,COUNT(*) AS n FROM link_reports GROUP BY reason,status').all();
    const result={total:0,pending:0,invalid:0,irrelevant:0,replaced:0,removed:0};
    for(const row of rows.results){result.total+=row.n;if(row.status==='pending')result.pending+=row.n;if(row.reason in result)result[row.reason]+=row.n;if(row.status==='replaced')result.replaced+=row.n;if(row.status==='removed')result.removed+=row.n;}
    return reply(result);
  }
  if(pathname==='/api/link-reports/pending' && request.method==='GET'){
    if(!env.DB)return reply({error:'storage_unavailable'},503);
    const user=request.headers.get('oai-authenticated-user-id');if(!user)return reply({error:'sign_in_required'},401);
    const rows=await env.DB.prepare("SELECT id,source_id,reported_url,reason,context,reported_at FROM link_reports WHERE status='pending' ORDER BY reported_at LIMIT 500").all();
    return reply({reports:rows.results});
  }
  const resolution=pathname.match(/^\/api\/link-reports\/([0-9a-f-]{36})$/);
  if(resolution && request.method==='PATCH'){
    if(!env.DB)return reply({error:'storage_unavailable'},503);
    const user=request.headers.get('oai-authenticated-user-id');if(!user)return reply({error:'sign_in_required'},401);
    let body;try{body=await request.json();}catch{return reply({error:'invalid_json'},400);}
    if(!['verified','replaced','dismissed','removed'].includes(body?.status))return reply({error:'invalid_status'},400);
    const replacement=body.status==='replaced'&&typeof body.replacement_source_id==='string'&&body.replacement_source_id in SOURCE_URLS?body.replacement_source_id:null;
    if(body.status==='replaced'&&!replacement)return reply({error:'replacement_source_required'},400);
    const result=await env.DB.prepare("UPDATE link_reports SET status=?,checked_at=?,replacement_source_id=?,resolution_note=? WHERE id=? AND status='pending'").bind(body.status,new Date().toISOString(),replacement,String(body.resolution_note||'').slice(0,500),resolution[1]).run();
    return result.meta?.changes?reply({ok:true}):reply({error:'not_pending'},409);
  }
  if(pathname==='/api/link-reports' && request.method==='POST'){
    if(!env.DB)return reply({error:'storage_unavailable'},503);
    if((Number(request.headers.get('content-length'))||0)>1000)return reply({error:'too_large'},413);
    const user=request.headers.get('oai-authenticated-user-id');
    if(!user)return reply({error:'sign_in_required'},401);
    let body;try{body=await request.json();}catch{return reply({error:'invalid_json'},400);}
    const id=body?.source_id,reason=body?.reason;
    if(typeof id!=='string'||!(id in SOURCE_URLS)||!['invalid','irrelevant'].includes(reason))return reply({error:'invalid_report'},400);
    const context=typeof body.context==='string'?body.context.slice(0,240):'';
    const reportId=crypto.randomUUID(),now=new Date().toISOString();
    await env.DB.prepare('INSERT OR IGNORE INTO link_reports(id,source_id,reported_url,reason,context,reporter_id,reported_at,status) VALUES(?,?,?,?,?,?,?,?)').bind(reportId,id,SOURCE_URLS[id],reason,context,user,now,'pending').run();
    return reply({ok:true,status:'pending'},201);
  }
  if(pathname.startsWith('/api/'))return reply({error:'not_found'},404);
  if(request.method!=='GET'&&request.method!=='HEAD')return reply({error:'method_not_allowed'},405);
  const path=pathname==='/'?'index.html':decodeURIComponent(pathname.slice(1));
  if(!Object.prototype.hasOwnProperty.call(ASSETS,path))return new Response('Not found',{status:404});
  const mime=TYPES[path.split('.').at(-1)]||'application/octet-stream';
  const bytes=Uint8Array.from(atob(ASSETS[path]),c=>c.charCodeAt(0));
  return new Response(request.method==='HEAD'?null:bytes,{headers:{...originHeaders,'Content-Type':mime,'Cache-Control':path==='intel.json'?'no-cache':'public, max-age=3600'}});
}
export default {fetch(request,env){return handle(request,env).catch(e=>{console.error('Site request error',e);return reply({error:'internal_error'},500);});}};
