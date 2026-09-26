import http from 'node:http';
import { readFileSync, writeFileSync, existsSync, statSync, createReadStream, realpathSync } from 'node:fs';
import { randomBytes, scryptSync, timingSafeEqual, createHash } from 'node:crypto';
import path from 'node:path';

const root=import.meta.dirname, dist=path.join(root,'dist');
const production=process.env.NODE_ENV==='production';
const origin=process.env.APP_ORIGIN;
if(production){
  const problems=[];
  if(!process.env.SITE_PASSWORD)problems.push('SITE_PASSWORD is not set');
  else if(process.env.SITE_PASSWORD.length<12)problems.push(`SITE_PASSWORD is ${process.env.SITE_PASSWORD.length} characters; it must be at least 12`);
  if(!origin)problems.push('APP_ORIGIN is not set (expected the exact https:// site origin, no trailing slash)');
  else if(!origin.startsWith('https://'))problems.push(`APP_ORIGIN is "${origin}"; it must start with https://`);
  if(problems.length)throw new Error(`Production configuration is incomplete:\n  - ${problems.join('\n  - ')}`);
}
let password=process.env.SITE_PASSWORD;
if(!password){const file=path.join(root,'.local-password');if(!existsSync(file))writeFileSync(file,randomBytes(15).toString('base64url'),{mode:0o600});password=readFileSync(file,'utf8').trim();console.log('Local preview password is in website/.local-password (not committed).');}
const salt=randomBytes(32), passwordHash=scryptSync(password,salt,64);password=undefined;
const sessions=new Map(),attempts=new Map(),sessionLife=8*60*60*1000;
const hash=t=>createHash('sha256').update(t).digest('hex');
const secure=production?'; Secure':'';
const cookie=(token,age)=>`sage_session=${token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${age}${secure}`;
const mimes={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml','.mp4':'video/mp4','.json':'application/json; charset=utf-8','.glb':'model/gltf-binary','.md':'text/markdown; charset=utf-8','.wasm':'application/wasm','.pdf':'application/pdf','.blend':'application/octet-stream','.woff2':'font/woff2','.txt':'text/plain; charset=utf-8'};
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function send(res,status,body,type='text/plain; charset=utf-8',extra={}){res.writeHead(status,{'Content-Type':type,...extra});res.end(body);}
function redirect(res,to){res.writeHead(303,{Location:to});res.end();}
function loginHtml(error=''){return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Private project review — Sage</title><link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/style.css"></head><body class="login-page"><main class="login-card"><div class="brand"><img src="/media/sage-logo.svg" alt="Sage Engineering & Contracting, Inc." width="268" height="93"></div><p class="eyebrow">Private project review</p><h1>A new perspective.</h1><p>Enter your password to open the presentation.</p>${error?`<p class="login-error" role="alert">${escape(error)}</p>`:''}<form method="post" action="/login"><label for="password">Presentation password</label><input id="password" name="password" type="password" autocomplete="current-password" required maxlength="256" autofocus><button class="button primary" type="submit">Open presentation <span aria-hidden="true">↗</span></button></form><small>Prepared by Sage Engineering & Contracting, Inc.</small></main></body></html>`;}
async function body(req){const chunks=[];let size=0;for await(const chunk of req){size+=chunk.length;if(size>2048)throw new Error('Too large');chunks.push(chunk);}return new URLSearchParams(Buffer.concat(chunks).toString());}
function session(req){const match=(req.headers.cookie||'').match(/(?:^|;\s*)sage_session=([A-Za-z0-9_-]{43})(?:;|$)/);if(!match)return null;const key=hash(match[1]),expires=sessions.get(key);if(!expires||expires<Date.now()){sessions.delete(key);return null;}return key;}
function sameOrigin(req){const supplied=req.headers.origin;const expected=origin||`http://${req.headers.host}`;return supplied===expected || (!supplied&&req.headers['sec-fetch-site']==='same-origin');}
const publicPaths=new Set(['/style.css','/fonts.css','/fonts/orbitron.woff2','/fonts/montserrat.woff2','/favicon.svg','/media/sage-logo.svg']);
const assetAliases=new Map(Object.entries({
  "/media/hero.webp": "/media/option1/hero.webp",
  "/media/service.webp": "/media/option1/service.webp",
  "/media/site.webp": "/media/option1/site.webp",
  "/media/ondrick.glb": "/media/option1/ondrick.glb",
  "/media/interiorNavigation.json": "/media/option1/interiorNavigation.json",
  "/media/tour.mp4": "/media/option1/tour.mp4",
  "/media/clientOption1.webp": "/media/option1/hero.webp",
  "/media/clientOption2.webp": "/media/option2/hero.webp",
  "/media/interiorUnit1.png": "/media/option1/interiorUnit1.webp",
  "/downloads/ondrick-672-fuller.blend": "/downloads/clientOption1.blend",
  "/downloads/ondrick-storefront.pdf": "/downloads/clientOption1Storefront.pdf",
  "/downloads/ondrick-service-facade.pdf": "/downloads/clientOption1Service.pdf",
  "/downloads/ondrick-building-site.pdf": "/downloads/clientOption1Site.pdf"
}));
const server=http.createServer(async(req,res)=>{
  res.setHeader('Cache-Control','private, no-store');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('X-Frame-Options','DENY');res.setHeader('Referrer-Policy','same-origin');res.setHeader('X-Robots-Tag','noindex, nofollow');
  res.setHeader('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; connect-src 'self'; font-src 'self'; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'");
  if(production)res.setHeader('Strict-Transport-Security','max-age=31536000');
  try{
    const now=Date.now();for(const[k,v]of attempts)if(v.until<now)attempts.delete(k);for(const[k,v]of sessions)if(v<now)sessions.delete(k);
    let pathname;try{pathname=decodeURIComponent(new URL(req.url,'http://local').pathname);}catch{return send(res,400,'Bad request');}
    if(req.method==='GET'&&pathname==='/health')return send(res,200,'ok');
    if(req.method==='POST'&&(pathname==='/login'||pathname==='/logout')){
      if(!sameOrigin(req))return send(res,403,'Request origin not allowed.');
      if(pathname==='/logout'){const key=session(req);if(key)sessions.delete(key);res.setHeader('Set-Cookie',cookie('',0));return redirect(res,'/login');}
      if(!String(req.headers['content-type']).startsWith('application/x-www-form-urlencoded'))return send(res,415,'Unsupported content type');
      const ip=process.env.TRUST_PROXY==='1'?String(req.headers['x-forwarded-for']||req.socket.remoteAddress).split(',')[0].trim():req.socket.remoteAddress;
      const attempt=attempts.get(ip)||{count:0,until:now+15*60*1000};
      if(attempt.count>=8||attempts.size>=10000)return send(res,429,loginHtml('Too many attempts. Please try again in 15 minutes.'),'text/html; charset=utf-8',{'Retry-After':'900'});
      const data=await body(req),candidate=data.get('password')||'';
      if(candidate.length>256)return send(res,400,'Password is too long.');
      if(!timingSafeEqual(scryptSync(candidate,salt,64),passwordHash)){attempt.count++;attempts.set(ip,attempt);return send(res,401,loginHtml('That password didn’t match. Please try again.'),'text/html; charset=utf-8');}
      attempts.delete(ip);const previous=session(req);if(previous)sessions.delete(previous);
      if(sessions.size>=10000)sessions.delete(sessions.keys().next().value);
      const token=randomBytes(32).toString('base64url');sessions.set(hash(token),now+sessionLife);res.setHeader('Set-Cookie',cookie(token,sessionLife/1000));return redirect(res,'/');
    }
    if(!['GET','HEAD'].includes(req.method))return send(res,405,'Method not allowed','text/plain',{'Allow':'GET, HEAD, POST'});
    const authenticated=Boolean(session(req));
    if(pathname==='/login'){if(authenticated)return redirect(res,'/');return send(res,200,req.method==='HEAD'?'':loginHtml(),'text/html; charset=utf-8');}
    if(!authenticated&&!publicPaths.has(pathname)){if(pathname==='/')return redirect(res,'/login');return send(res,401,'Please sign in to view this project.');}
    if(pathname.includes('\0')||pathname.includes('\\')||pathname.split('/').some(p=>p.startsWith('.')))return send(res,404,'Not found');
    const assetPath=assetAliases.get(pathname)||pathname;
    let file=path.resolve(dist,assetPath==='/'?'index.html':'.'+assetPath);
    if(!file.startsWith(dist+path.sep)||!existsSync(file))return send(res,404,'Not found');
    if(!realpathSync(file).startsWith(realpathSync(dist)+path.sep)||!statSync(file).isFile()||file.endsWith('.br'))return send(res,404,'Not found');
    const type=mimes[path.extname(file)]||'application/octet-stream';
    res.setHeader('Content-Type',type);
    if(pathname==='/project-notes.md')res.setHeader('Content-Disposition','attachment; filename="project-notes.md"');
    if(pathname.startsWith('/downloads/'))res.setHeader('Content-Disposition',`attachment; filename="${path.basename(pathname).replace(/[^A-Za-z0-9._-]/g,'_')}"`);
    let size=statSync(file).size,start=0,end=size-1,status=200;
    if(req.headers.range){const match=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);if(!match||(!match[1]&&!match[2]))return send(res,416,'Invalid range','text/plain',{'Content-Range':`bytes */${size}`});
      if(!match[1]){const suffix=Number(match[2]);start=Math.max(0,size-suffix);}else{start=Number(match[1]);end=match[2]?Math.min(Number(match[2]),size-1):size-1;}
      if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start<0||start>end||start>=size)return send(res,416,'Invalid range','text/plain',{'Content-Range':`bytes */${size}`});status=206;res.setHeader('Content-Range',`bytes ${start}-${end}/${size}`);
    }else if(/\bbr\b/.test(req.headers['accept-encoding']||'')&&existsSync(file+'.br')){file+='.br';size=statSync(file).size;end=size-1;res.setHeader('Content-Encoding','br');res.setHeader('Vary','Accept-Encoding');}
    res.setHeader('Accept-Ranges','bytes');res.setHeader('Content-Length',end-start+1);res.writeHead(status);
    if(req.method==='HEAD')return res.end();const stream=createReadStream(file,{start,end});stream.on('error',()=>res.destroy());res.on('close',()=>stream.destroy());stream.pipe(res);
  }catch(error){console.error('Request failed:',error.message);if(!res.headersSent)send(res,400,'Unable to process request.');else res.destroy();}
});
server.requestTimeout=15000;server.headersTimeout=10000;
server.listen(Number(process.env.PORT||4173),process.env.HOST||(production?'0.0.0.0':'127.0.0.1'),()=>console.log(`Sage presentation ready on port ${server.address().port}`));
