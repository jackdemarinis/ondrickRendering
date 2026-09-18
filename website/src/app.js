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
let viewer, loading;
async function loadModel(view = 'entrance') {
  if (viewer) return viewer.setView(view);
  if (!loading) {
    const button = document.querySelector('#load-model');
    const status = document.querySelector('#model-status');
    button.disabled = true; button.textContent = 'Loading model…'; status.textContent = 'Preparing your view…';
    loading = import('./viewer.js').then(m => m.createViewer(document.querySelector('#model-viewer'), text => { status.textContent = text; })).then(v => {
      viewer = v; return v;
    }).catch(error => {
      console.error('Model viewer:', error); button.disabled = false; button.textContent = 'Try loading again';
      status.textContent = 'The model couldn’t load. Try again, or use the stills above.'; loading = undefined;
    });
  }
  const result = await loading;
  if (result) result.setView(view);
}
document.querySelector('#load-model').addEventListener('click', () => loadModel());
document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', async () => {
  await loadModel(button.dataset.view);
  if (!viewer) return;
  document.querySelectorAll('[data-view]').forEach(b => { const active = b.dataset.view === (button.dataset.view === 'reset' ? 'entrance' : button.dataset.view); b.classList.toggle('active', active); b.setAttribute('aria-pressed', String(active)); });
}));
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
