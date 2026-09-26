import { build } from 'esbuild';
import { marked } from 'marked';
import { readFile, writeFile, mkdir, cp, readdir, rm, access } from 'node:fs/promises';
import { brotliCompressSync, constants } from 'node:zlib';
import path from 'node:path';
const root=path.resolve(import.meta.dirname,'..');
for(const asset of ['neutral.webp','area3.png','area4.png','area5.png'])await access(path.join(root,'public/media/colorPreview',asset));
for(const asset of ['clientOption1.webp','clientOption2.webp','interiorUnit1.png','interiorNavigation.json','hero.webp','service.webp','site.webp','sage-logo.svg','ondrick.glb','tour.mp4'])await access(path.join(root,'public/media',asset));
for(const file of ['clientOption1.blend','clientOption2.blend','ondrick-672-fuller.blend','ondrick-storefront.pdf','ondrick-service-facade.pdf','ondrick-building-site.pdf'])await access(path.join(root,'public/downloads',file));
for(const option of [1,2]){
  for(const asset of ['hero.webp','service.webp','site.webp','parking.webp','plan.webp','interiorUnit1.webp','interiorUnit4.webp','ondrick.glb','interiorNavigation.json','tour.mp4'])await access(path.join(root,`public/media/option${option}`,asset));
  for(const view of ['Storefront','Service','Site'])await access(path.join(root,`public/downloads/clientOption${option}${view}.pdf`));
}
await rm(path.join(root,'dist'),{recursive:true,force:true});
await mkdir(path.join(root,'dist'),{recursive:true});
await cp(path.join(root,'public'),path.join(root,'dist'),{recursive:true});
const markdown=await readFile(path.join(root,'../assumptions_and_conflicts.md'),'utf8');
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const renderer=new marked.Renderer();renderer.html=({text})=>escape(text);
renderer.link=function({href,tokens}){const text=this.parser.parseInline(tokens);return /^https?:\/\//i.test(href)?`<a href="${escape(href)}" rel="noopener noreferrer">${text}</a>`:text;};
const html=(await readFile(path.join(root,'index.html'),'utf8')).replace('{{PROJECT_NOTES}}',marked.parse(markdown,{renderer}));
await writeFile(path.join(root,'dist/index.html'),html);await writeFile(path.join(root,'dist/project-notes.md'),markdown);
await cp(path.join(root,'src/style.css'),path.join(root,'dist/style.css'));
await build({entryPoints:[path.join(root,'src/app.js')],outdir:path.join(root,'dist'),bundle:true,splitting:true,format:'esm',minify:true,target:['es2022'],chunkNames:'chunks/[name]-[hash]',sourcemap:false});
async function compress(dir){for(const entry of await readdir(dir,{withFileTypes:true})){const file=path.join(dir,entry.name);if(entry.isDirectory())await compress(file);else if(/\.(glb|js|css|html|md)$/.test(entry.name)){const data=await readFile(file);await writeFile(file+'.br',brotliCompressSync(data,{params:{[constants.BROTLI_PARAM_QUALITY]:6}}));}}}
await compress(path.join(root,'dist'));
console.log('Presentation built in website/dist. Run npm start to serve it with password protection.');
