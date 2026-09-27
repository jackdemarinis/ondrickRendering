// Exercise actual HTTP/auth/CSP and browser decoding, not mocked asset responses.
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { randomBytes } from 'node:crypto';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PACKAGE || process.argv[2] || 'playwright');
const root = path.resolve(import.meta.dirname, '..');
const password = randomBytes(24).toString('hex');
const server = spawn(process.execPath, ['server.mjs'], { cwd: root, env: { ...process.env, PORT: '0', HOST: '127.0.0.1', NODE_ENV: 'test', APP_ORIGIN: '', SITE_PASSWORD: password }, stdio: ['ignore', 'pipe', 'pipe'] });
let browser;
try {
  const port = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('Server startup timed out')), 5000);
    server.stdout.on('data', data => { const match = String(data).match(/ready on port (\d+)/); if (match) { clearTimeout(timer); resolve(match[1]); } });
    server.once('exit', code => { clearTimeout(timer); reject(new Error(`Server exited: ${code}`)); });
  });
  browser = await chromium.launch({ channel: 'chrome', headless: true });
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => { if (request.failure()?.errorText !== 'net::ERR_ABORTED') errors.push(`${request.url()} ${request.failure()?.errorText}`); });
  page.on('response', response => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
  await page.goto(`http://127.0.0.1:${port}`);
  await page.locator('#password').fill(password);
  await page.locator('button[type=submit]').click();
  await page.locator('#colorCustomizer[data-ready=true]').waitFor();
  for (const option of ['1', '2']) {
    await page.locator(`[data-option="${option}"]`).click();
    const result = await page.locator('#tour-video').evaluate(async video => {
      video.muted = true;
      try {
        await Promise.race([video.play(), new Promise((_, reject) => setTimeout(() => reject(new Error('Playback timed out')), 10000))]);
        await new Promise(resolve => setTimeout(resolve, 500));
        const result = { time: video.currentTime, duration: video.duration, width: video.videoWidth, error: video.error?.message };
        video.pause(); return result;
      } catch (error) { return { failure: error.message, mediaError: video.error?.message, readyState: video.readyState, networkState: video.networkState }; }
    });
    console.log('Option', option, 'video', JSON.stringify(result));
    if (!(result.time > 0 && result.width === 1280)) errors.push(`Option ${option} video did not play`);
  }
  await page.locator('#load-model').click();
  try {
    await page.locator('#model-viewer canvas').waitFor({ timeout: 45000 });
    console.log('Option 2 model loaded');
    await page.locator('[data-option="1"]').click();
    await page.waitForFunction(() => document.querySelector('#optionStatus').textContent.includes('throughout'), null, { timeout: 45000 });
    console.log('Option 1 model loaded');
  } catch (error) { errors.push(`Model: ${error.message}; status: ${await page.locator('#model-status').textContent()}`); }
  await mkdir(path.join(root, '../artifacts/mediaPlayback'), { recursive: true });
  await page.locator('#explore').screenshot({ path: path.join(root, '../artifacts/mediaPlayback/model.png') });
  // Inspect the corrected entrance corner from changing orbit angles.
  const modelCanvas = page.locator('#model-viewer canvas');
  const bounds = await modelCanvas.boundingBox();
  for (const [index, direction] of [[0, 1], [1, -1]]) {
    await page.mouse.move(bounds.x + bounds.width * .5, bounds.y + bounds.height * .45);
    await page.mouse.down();
    await page.mouse.move(bounds.x + bounds.width * (.5 + .10 * direction), bounds.y + bounds.height * .45, { steps: 12 });
    await page.mouse.up();
    await page.waitForTimeout(400);
    await modelCanvas.screenshot({ path: path.join(root, `../artifacts/mediaPlayback/cornerOrbit${index + 1}.png`) });
  }

  assert.deepEqual(errors, []);
  console.log('PASS: real HTTP login, both videos decode/play, both models load, no browser errors.');
} finally { await browser?.close(); server.kill(); }
