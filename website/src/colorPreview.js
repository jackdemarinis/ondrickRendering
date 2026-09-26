const palettes = {
  '1': ['#244833', '#c7cac8', '#eeeeeb'],
  '2': ['#c7cac8', '#244833', '#eeeeeb'],
};
const names = ['Upper entrance', 'Main walls', 'Lower entrance'];
const rgb = hex => [1, 3, 5].map(index => parseInt(hex.slice(index, index + 2), 16));

export function createColorPreview(root, onPreset) {
  const canvas = root.querySelector('canvas');
  const context = canvas.getContext('2d', { willReadFrequently: true });
  const status = root.querySelector('[data-color-status]');
  const fields = [...root.querySelectorAll('input[type=color]')];
  const controls = [...root.querySelectorAll('[data-preview-mode]')];
  let mode = '1', custom = [...palettes['1']], customEdited = false, ready = false, frame = 0;
  let neutral, areaIds, coverage, shading, presets;
  const loadImage = async src => { const img = new Image(); img.src = src; await img.decode(); return img; };
  function updateControls() {
    const colors = mode === 'custom' ? custom : palettes[mode];
    controls.forEach(button => {
      const active = button.dataset.previewMode === mode;
      button.classList.toggle('active', active); button.setAttribute('aria-pressed', String(active));
    });
    fields.forEach((field, index) => { field.value = colors[index]; field.nextElementSibling.textContent = colors[index].toUpperCase(); });
    status.textContent = mode === 'custom' ? 'Custom colors · image preview only' : `Option ${mode} · rendered finish`;
    canvas.setAttribute('aria-label', `${mode === 'custom' ? 'Custom' : `Option ${mode}`} building color preview. ${names.map((name, index) => `${name}: ${colors[index]}`).join('. ')}. Use the labeled color controls to adjust.`);
  }
  function draw() {
    frame = 0;
    if (!ready) return;
    if (mode !== 'custom') { context.drawImage(presets[mode], 0, 0, canvas.width, canvas.height); return; }
    const result = new ImageData(new Uint8ClampedArray(neutral.data), canvas.width, canvas.height);
    const colors = custom.map(rgb);
    for (let pixel = 0; pixel < areaIds.length; pixel++) {
      const area = areaIds[pixel]; if (!area) continue;
      const offset = pixel * 4, alpha = coverage[pixel], shade = shading[pixel];
      for (let channel = 0; channel < 3; channel++) {
        const tinted = Math.min(255, colors[area - 1][channel] * shade);
        result.data[offset + channel] = neutral.data[offset + channel] * (1 - alpha) + tinted * alpha;
      }
    }
    context.putImageData(result, 0, 0);
  }
  function requestDraw() { if (!frame) frame = requestAnimationFrame(draw); }
  function setPreset(option) {
    if (!palettes[option]) return;
    mode = option; updateControls(); requestDraw();
  }
  controls.forEach(button => button.addEventListener('click', () => {
    if (button.dataset.previewMode === 'custom' && mode !== 'custom' && !customEdited) custom = [...palettes[mode]];
    mode = button.dataset.previewMode;
    updateControls(); requestDraw();
    if (mode !== 'custom') onPreset(mode);
  }));
  fields.forEach((field, index) => field.addEventListener('input', () => {
    if (mode !== 'custom') custom = [...palettes[mode]];
    custom[index] = field.value; customEdited = true; mode = 'custom'; updateControls(); requestDraw();
  }));
  canvas.addEventListener('click', event => {
    if (!ready) return;
    const rect = canvas.getBoundingClientRect();
    const x = Math.min(canvas.width - 1, Math.floor((event.clientX - rect.left) / rect.width * canvas.width));
    const y = Math.min(canvas.height - 1, Math.floor((event.clientY - rect.top) / rect.height * canvas.height));
    const area = areaIds[y * canvas.width + x];
    if (area) { fields[area - 1].focus(); fields[area - 1].click(); }
  });
  root.querySelector('[data-reset-colors]').addEventListener('click', () => {
    custom = [...palettes['1']]; customEdited = true; mode = 'custom'; updateControls(); requestDraw();
  });
  root.querySelector('[data-save-colors]').addEventListener('click', () => {
    if (!ready) return;
    if (frame) { cancelAnimationFrame(frame); draw(); }
    canvas.toBlob(blob => {
      if (!blob) return;
      const url = URL.createObjectURL(blob), link = document.createElement('a');
      link.href = url; link.download = mode === 'custom' ? 'ondrickCustomColors.png' : `ondrickOption${mode}.png`;
      link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
    }, 'image/png');
  });
  const loaded = (async () => {
    try {
      const [base, first, second, ...masks] = await Promise.all([
        '/media/colorPreview/neutral.webp', '/media/option1/hero.webp', '/media/option2/hero.webp',
        ...[3, 4, 5].map(area => `/media/colorPreview/area${area}.png`),
      ].map(loadImage));
      canvas.width = base.width; canvas.height = base.height;
      context.drawImage(base, 0, 0); neutral = context.getImageData(0, 0, canvas.width, canvas.height);
      const pixels = canvas.width * canvas.height;
      areaIds = new Uint8Array(pixels); coverage = new Float32Array(pixels); shading = new Float32Array(pixels);
      const sums = [0, 0, 0], counts = [0, 0, 0];
      masks.forEach((mask, index) => {
        context.drawImage(mask, 0, 0, canvas.width, canvas.height);
        const data = context.getImageData(0, 0, canvas.width, canvas.height).data;
        let peak = 0; for (let p = 0; p < pixels; p++) peak = Math.max(peak, data[p * 4]);
        for (let p = 0; p < pixels; p++) {
          const alpha = data[p * 4] / Math.max(1, peak);
          if (alpha > coverage[p] && alpha > .01) { areaIds[p] = index + 1; coverage[p] = alpha; }
        }
      });
      for (let p = 0; p < pixels; p++) {
        const offset = p * 4;
        shading[p] = .2126 * neutral.data[offset] + .7152 * neutral.data[offset + 1] + .0722 * neutral.data[offset + 2];
        if (areaIds[p] && coverage[p] > .95) { sums[areaIds[p] - 1] += shading[p]; counts[areaIds[p] - 1]++; }
      }
      for (let p = 0; p < pixels; p++) if (areaIds[p]) shading[p] /= Math.max(1, sums[areaIds[p] - 1] / Math.max(1, counts[areaIds[p] - 1]));
      presets = { '1': first, '2': second }; ready = true;
      root.querySelector('[data-color-fallback]').hidden = true; canvas.hidden = false;
      root.querySelectorAll('button, input').forEach(control => control.disabled = false);
      updateControls(); draw(); root.dataset.ready = 'true';
    } catch (error) {
      status.textContent = 'Color controls could not load. The rendering is still available below.';
      console.error('Color preview:', error);
    }
  })();
  return { setPreset, loaded };
}
