const video = document.querySelector('#tour-video');
const sound = document.querySelector('#sound-toggle');
function updateSound() { sound.textContent = video.muted ? 'Sound off' : 'Sound on'; sound.setAttribute('aria-pressed', String(video.muted)); }
sound.addEventListener('click', () => { video.muted = !video.muted; updateSound(); });
video.addEventListener('volumechange', updateSound);
document.querySelector('a[href="#tour"].button').addEventListener('click', () => { video.play().catch(() => {}); });
const lightbox = document.querySelector('#lightbox');
document.querySelectorAll('[data-image]').forEach(button => button.addEventListener('click', () => {
  const img = document.querySelector('#lightbox-image'); img.src = button.dataset.image; img.alt = button.querySelector('img').alt;
  document.querySelector('#lightbox-caption').textContent = button.dataset.caption;
  lightbox.showModal(); document.body.style.overflow = 'hidden';
}));
lightbox.querySelector('button').addEventListener('click', () => lightbox.close());
lightbox.addEventListener('click', event => { if (event.target === lightbox) { const r = lightbox.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) lightbox.close(); } });
lightbox.addEventListener('close', () => { document.body.style.overflow = ''; });
let viewer, loading, requestedView='entrance';
function updateView(name, inside){
  document.querySelectorAll('[data-view]').forEach(button=>{const active=button.dataset.view===name;button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});
  const label=inside?'Interior · Tenant '+name.slice(-1):'Exterior · '+({entrance:'Entrance',service:'Service facade',aerial:'Aerial'}[name]);
  document.querySelector('#view-label').textContent=label;
  const help=inside?'Drag to look around. W/A/S/D or on-screen arrows to walk. Choose another tenant to move between spaces.':'Drag to orbit. Scroll or pinch to zoom. Right-drag or two fingers to pan.';
  document.querySelector('#viewer-help').textContent=help;
  document.querySelector('#viewer-announcement').textContent=label+'. '+help;
}
async function loadModel(view = 'entrance') {
  requestedView=view;
  if (viewer) return viewer.setView(view);
  if (!loading) {
    const button = document.querySelector('#load-model');
    const status = document.querySelector('#model-status');
    button.disabled = true; button.textContent = 'Loading model…'; status.textContent = 'Preparing your view…';
    loading = import('./viewer.js').then(m => m.createViewer(document.querySelector('#model-viewer'), text => { status.textContent = text; }, updateView)).then(v => {
      viewer = v; return v;
    }).catch(error => {
      console.error('Model viewer:', error); button.disabled = false; button.textContent = 'Try loading again';
      status.textContent = 'The model couldn’t load. Try again, or use the stills above.'; loading = undefined;
    });
  }
  const result = await loading;
  if (result) result.setView(requestedView);
}
document.querySelector('#load-model').addEventListener('click', () => loadModel());
document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => loadModel(button.dataset.view)));
document.querySelector('[data-enter-interior]').addEventListener('click',()=>loadModel('unit1'));
document.querySelector('#reset-view').addEventListener('click',()=>{if(viewer)viewer.setView('reset');});
const shell = document.querySelector('#viewer-shell');
const fullscreen = document.querySelector('#fullscreen');
function updateFullscreen(){const expanded=Boolean(document.fullscreenElement)||shell.classList.contains('expanded');fullscreen.innerHTML=expanded?'Exit full screen <span aria-hidden="true">⛶</span>':'Full screen <span aria-hidden="true">⛶</span>';fullscreen.setAttribute('aria-label',expanded?'Exit fullscreen model view':'Enter fullscreen model view');}
fullscreen.addEventListener('click', async () => {
  if(shell.classList.contains('expanded')){shell.classList.remove('expanded');document.body.style.overflow='';updateFullscreen();return;}
  try { if (document.fullscreenElement) await document.exitFullscreen(); else await shell.requestFullscreen(); }
  catch { shell.classList.add('expanded');document.body.style.overflow='hidden'; }
  updateFullscreen();
});
document.addEventListener('fullscreenchange',updateFullscreen);
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&shell.classList.contains('expanded')){shell.classList.remove('expanded');document.body.style.overflow='';updateFullscreen();}});
