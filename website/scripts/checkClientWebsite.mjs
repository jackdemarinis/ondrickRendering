// Offline browser QA: fulfill all requests from workspace files; no HTTP server.
import { build } from 'esbuild';
import { marked } from 'marked';
import { readFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import assert from 'node:assert/strict';
const root = path.resolve(import.meta.dirname, '..');
const output = path.join(root, '../artifacts/clientWebsiteQa');
await mkdir(output, { recursive: true });
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PACKAGE || process.argv[2] || 'playwright');
await build({ entryPoints: [path.join(root, 'src/app.js')], outdir: output, bundle: true, splitting: true, format: 'esm', chunkNames: 'chunks/[name]-[hash]' });
const html = (await readFile(path.join(root, 'index.html'), 'utf8')).replace('{{PROJECT_NOTES}}', marked.parse(await readFile(path.join(root, '../assumptions_and_conflicts.md'), 'utf8')));
const browser = await chromium.launch({ headless: true });
const errors = [];
const requestedModels = [];
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.json': 'application/json', '.glb': 'model/gltf-binary', '.mp4': 'video/mp4' };
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 1100 }, reducedMotion: 'reduce' });
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.hostname !== 'ondrick.test') return route.abort();
    if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: html });
    const file = url.pathname === '/style.css' ? path.join(root, 'src/style.css')
      : url.pathname.endsWith('.js') ? path.join(output, url.pathname)
      : path.join(root, 'public', url.pathname);
    if (url.pathname.endsWith('.glb')) requestedModels.push(url.pathname);
    try { await route.fulfill({ contentType: types[path.extname(file)] || 'application/octet-stream', body: await readFile(file) }); }
    catch (error) { errors.push(`Missing asset: ${url.pathname}`); await route.fulfill({ status: 404, body: 'Not found' }); }
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  await page.goto('http://ondrick.test/');
  await page.locator('#colorOptions img').last().waitFor();
  await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.querySelectorAll('#colorOptions img')].map(img => img.decode())); });
  await page.screenshot({ path: path.join(output, 'desktop.png') });
  await page.locator('#colorCustomizer[data-ready="true"]').waitFor();
  await page.locator('[data-preview-mode="2"]').click();
  assert.equal(await page.locator('[data-option="2"]').getAttribute('aria-pressed'), 'true');
  await page.locator('[data-preview-mode="custom"]').click();
  await page.evaluate(() => new Promise(requestAnimationFrame));
  const sample = () => page.locator('#colorCustomizer canvas').evaluate(canvas => {
    const context = canvas.getContext('2d');
    return {
      wall: [...context.getImageData(310, 380, 1, 1).data],
      lower: [...context.getImageData(400, 550, 1, 1).data],
      main: [...context.getImageData(900, 450, 1, 1).data],
      sky: [...context.getImageData(800, 100, 1, 1).data],
    };
  });
  const before = await sample();
  await page.getByLabel('Upper entrance color', { exact: true }).fill('#993366');
  await page.evaluate(() => new Promise(requestAnimationFrame));
  const after = await sample();
  assert.notDeepEqual(after.wall, before.wall, 'Upper wall color changes');
  assert.deepEqual(after.sky, before.sky, 'Background remains unchanged');
  await page.getByLabel('Lower entrance color', { exact: true }).fill('#e64a19');
  await page.evaluate(() => new Promise(requestAnimationFrame));
  const lowerChanged = await sample();
  assert.ok(lowerChanged.lower.slice(0, 3).some((value, index) => Math.abs(value - after.lower[index]) > 30), 'Visible lower cladding changes color');
  assert.deepEqual(lowerChanged.wall, after.wall, 'Lower color leaves upper wall unchanged');
  assert.deepEqual(lowerChanged.main, after.main, 'Lower color leaves main walls unchanged');
  assert.deepEqual(lowerChanged.sky, after.sky, 'Lower color leaves background unchanged');
  assert.equal(await page.locator('[data-preview-mode="custom"]').getAttribute('aria-pressed'), 'true');
  await page.addStyleTag({ content: '.option-selector{position:static!important}' });
  await page.locator('#colorCustomizer').screenshot({ path: path.join(output, 'customColors.png') });
  const downloadPromise = page.waitForEvent('download');
  await page.locator('[data-save-colors]').click();
  assert.equal((await downloadPromise).suggestedFilename(), 'ondrickCustomColors.png');
  await page.locator('[data-reset-colors]').click();
  assert.equal(await page.getByLabel('Upper entrance color', { exact: true }).inputValue(), '#244833');
  for (const option of ['2', '1']) {
    await page.locator(`[data-option="${option}"]`).click();
    assert.equal(await page.locator(`[data-option="${option}"]`).getAttribute('aria-pressed'), 'true');
    const urls = await page.locator('[data-option-asset]').evaluateAll(elements => elements.map(e => e.tagName === 'IMG' ? e.src : e.tagName === 'BUTTON' ? e.dataset.image : e.href));
    assert.ok(urls.every(url => url.includes(`/media/option${option}/`)));
    assert.ok((await page.locator('#tour-video source').getAttribute('src')).includes(`/option${option}/`));
    for (const href of await page.locator('[data-option-download]').evaluateAll(links => links.map(link => link.href))) assert.ok(href.includes(`clientOption${option}`));
  }
  await page.locator('#colorOptions [data-image]').first().click();
  assert.equal(await page.locator('#lightbox').evaluate(dialog => dialog.open), true);
  await page.locator('.lightbox-close').click();
  await page.locator('#load-model').click();
  await page.locator('#model-viewer canvas').waitFor({ timeout: 60000 });
  await page.locator('[data-option="2"]').click();
  await page.waitForFunction(() => document.querySelector('#optionStatus').textContent.includes('throughout'), { timeout: 60000 });
  assert.deepEqual(requestedModels, ['/media/option1/ondrick.glb', '/media/option2/ondrick.glb']);
  await page.locator('[data-view="unit1"]').click();
  assert.equal(await page.locator('#model-viewer').getAttribute('data-mode'), 'interior');
  await page.locator('[data-view="entrance"]').click();
  await page.locator('#explore').screenshot({ path: path.join(output, 'option2Viewer.png') });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: path.join(output, 'mobile.png') });
  await page.locator('#colorOptions').screenshot({ path: path.join(output, 'mobileOptions.png') });
  await page.locator('#colorCustomizer').screenshot({ path: path.join(output, 'mobileColorCustomizer.png') });
  const overflow = await page.evaluate(() => [...document.querySelectorAll('body *')].filter(element => {
    const rect = element.getBoundingClientRect(); return rect.width > 0 && (rect.right > innerWidth + 1 || rect.left < -1);
  }).map(element => ({ tag: element.tagName, class: element.className, width: element.getBoundingClientRect().width, text: element.textContent.slice(0, 70) })));
  if (overflow.length) console.log('Overflow elements:', JSON.stringify(overflow));
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'No mobile horizontal overflow');
  for (const option of [1, 2]) {
    const film = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames:format=duration', '-of', 'json', path.join(root, `public/media/option${option}/tour.mp4`)], { encoding: 'utf8' }));
    assert.ok(Math.abs(Number(film.format.duration) - 10) < .1);
    assert.equal(film.streams[0].width, 1280); assert.equal(film.streams[0].height, 720);
    assert.equal(film.streams[0].r_frame_rate, '30/1'); assert.equal(Number(film.streams[0].nb_frames), 300);
  }
  assert.deepEqual(errors, []);
  console.log('PASS: desktop/mobile layout, custom wall recoloring and PNG download, both presets and asset sets, lightbox, both 3D models, interior navigation; ffprobe verifies both 10-second videos. No HTTP server used.');
} finally { await browser.close(); }
