import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import path from 'node:path';

test('password gate protects all project files and supports private playback',async t=>{
  const password='test-only-password-672',origin='https://review.example';
  const proc=spawn(process.execPath,['server.mjs'],{cwd:path.resolve(import.meta.dirname,'..'),env:{...process.env,PORT:'0',HOST:'127.0.0.1',NODE_ENV:'production',SITE_PASSWORD:password,APP_ORIGIN:origin},stdio:['ignore','pipe','pipe']});
  t.after(()=>proc.kill());
  let output='';const port=await new Promise((resolve,reject)=>{proc.stdout.on('data',d=>{output+=d;const m=output.match(/ready on port (\d+)/);if(m)resolve(m[1]);});proc.on('exit',code=>reject(new Error(`Server exited: ${code}`)));proc.stderr.on('data',d=>{output+=d;});setTimeout(()=>reject(new Error(output||'Startup timed out')),5000).unref();});
  const url=`http://127.0.0.1:${port}`;
  const get=(route,options={})=>fetch(url+route,{redirect:'manual',...options});
  const login=(value,from=origin)=>get('/login',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded',Origin:from},body:new URLSearchParams({password:value})});
  await t.test('public login and brand load; project files and source do not',async()=>{
    assert.equal((await get('/')).status,303);assert.equal((await get('/login')).status,200);assert.equal((await get('/media/sage-logo.svg')).status,200);
    for(const font of ['/fonts/orbitron.woff2','/fonts/montserrat.woff2']){const response=await get(font);assert.equal(response.status,200,font);assert.equal(response.headers.get('content-type'),'font/woff2',font);}
    for(const route of ['/media/option1/hero.webp','/media/option2/ondrick.glb','/media/option2/tour.mp4','/downloads/clientOption2.blend','/downloads/clientOption1Storefront.pdf','/media/interiorUnit1.png','/media/interiorNavigation.json','/interiorModelNotes.md','/media/hero.webp','/media/ondrick.glb','/media/tour.mp4','/downloads/ondrick-672-fuller.blend','/downloads/ondrick-storefront.pdf','/project-notes.md','/index.html','/app.js','/.local-password','/server.mjs'])assert.equal((await get(route)).status,401,route);
  });
  await t.test('cross-origin and wrong-password logins fail',async()=>{assert.equal((await login(password,'https://attacker.example')).status,403);const r=await login('incorrect');assert.equal(r.status,401);assert.match(await r.text(),/didn’t match/);assert.equal(r.headers.get('set-cookie'),null);});
  const signedIn=await login(password);assert.equal(signedIn.status,303);const fullCookie=signedIn.headers.get('set-cookie');assert.match(fullCookie,/HttpOnly/);assert.match(fullCookie,/SameSite=Strict/);assert.match(fullCookie,/Secure/);const cookie=fullCookie.split(';')[0];
  const privateGet=(route,options={})=>get(route,{...options,headers:{Cookie:cookie,...options.headers}});
  await t.test('legacy aliases serve canonical bytes, including compressed models',async()=>{
    for(const [alias,canonical] of [['/media/clientOption1.webp','/media/option1/hero.webp'],['/media/clientOption2.webp','/media/option2/hero.webp'],['/media/ondrick.glb','/media/option1/ondrick.glb'],['/media/interiorUnit1.png','/media/option1/interiorUnit1.webp']]){
      const old=await privateGet(alias,{headers:{'Accept-Encoding':'br'}}), current=await privateGet(canonical,{headers:{'Accept-Encoding':'br'}});
      assert.equal(old.status,200);assert.equal(current.status,200);
      assert.equal(old.headers.get('content-type'),current.headers.get('content-type'));
      assert.deepEqual(Buffer.from(await old.arrayBuffer()),Buffer.from(await current.arrayBuffer()));
      if(alias.endsWith('.glb'))assert.equal(old.headers.get('content-encoding'),'br');
    }
  });
  await t.test('signed-in page contains the current notes and both revised option sets',async()=>{const r=await privateGet('/');assert.equal(r.status,200);const html=await r.text();assert.match(html,/Plan differences &amp; project notes|Plan differences & project notes/);assert.match(html,/Client SketchUp file/);assert.equal((html.match(/data-image=/g)||[]).length,9);assert.match(r.headers.get('cache-control'),/no-store/);});
  await t.test('binary assets support HEAD and byte ranges',async()=>{const head=await privateGet('/media/hero.webp',{method:'HEAD'});assert.equal(head.status,200);assert.ok(Number(head.headers.get('content-length'))>1000);const part=await privateGet('/media/hero.webp',{headers:{Range:'bytes=0-15'}});assert.equal(part.status,206);assert.equal((await part.arrayBuffer()).byteLength,16);const invalid=await privateGet('/media/hero.webp',{headers:{Range:'bytes=999999999-'}});assert.equal(invalid.status,416);});
  await t.test('the protected tour is a real MP4 and can be sought',async()=>{const r=await privateGet('/media/tour.mp4',{headers:{Range:'bytes=0-31'}});assert.equal(r.status,206);assert.equal(r.headers.get('content-type'),'video/mp4');const bytes=Buffer.from(await r.arrayBuffer());assert.equal(bytes.length,32);assert.equal(bytes.subarray(4,8).toString(),'ftyp');});
  await t.test('the model and all three PDF downloads require a session and download as attachments',async()=>{for(const file of ['ondrick-672-fuller.blend','ondrick-storefront.pdf','ondrick-service-facade.pdf','ondrick-building-site.pdf']){const r=await privateGet('/downloads/'+file,{method:'HEAD'});assert.equal(r.status,200);assert.equal(r.headers.get('content-disposition'),`attachment; filename="${file}"`);assert.ok(Number(r.headers.get('content-length'))>1000);if(file.endsWith('.pdf')){assert.equal(r.headers.get('content-type'),'application/pdf');const part=await privateGet('/downloads/'+file,{headers:{Range:'bytes=0-4'}});assert.equal(await part.text(),'%PDF-');}}assert.equal((await privateGet('/downloads/SketchUpModel.skp')).status,404);});
  await t.test('source files and forged sessions remain blocked',async()=>{assert.equal((await privateGet('/server.mjs')).status,404);assert.equal((await privateGet('/.local-password')).status,404);assert.equal((await get('/media/hero.webp',{headers:{Cookie:'sage_session='+'a'.repeat(43)}})).status,401);});
  await t.test('logout invalidates the session, including direct file access',async()=>{assert.equal((await get('/logout',{method:'POST',headers:{Cookie:cookie,Origin:origin}})).status,303);assert.equal((await privateGet('/media/hero.webp')).status,401);});
  await t.test('repeated incorrect passwords are rate limited',async()=>{for(let i=0;i<8;i++)assert.equal((await login('wrong')).status,401);assert.equal((await login(password)).status,429);});
});
