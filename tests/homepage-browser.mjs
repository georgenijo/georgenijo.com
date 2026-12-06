// Dependency-free Chrome/CDP smoke tests for the solo pitch deck homepage.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { once } from 'node:events';

const chrome = process.env.CHROME_BIN || (process.platform === 'darwin'
  ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : '/usr/bin/google-chrome');
const profile = await mkdtemp(join(tmpdir(), 'homepage-browser-'));
const metrics = JSON.parse(await readFile(new URL('../data/site-metrics.json', import.meta.url), 'utf8'));
const monthCount = metrics.github.monthlyContributions.length;

const indexUrl = process.env.HOMEPAGE_URL || new URL('../index.html', import.meta.url).href;
const factoryUrl = new URL('../factory.html', import.meta.url).href;

const chromeArgs = chrome.includes('headless-shell')
  ? ['--remote-debugging-port=0', `--user-data-dir=${profile}`, '--disable-dev-shm-usage', '--no-sandbox', indexUrl]
  : ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--disable-dev-shm-usage', '--no-sandbox', indexUrl];
const child = spawn(chrome, chromeArgs, {stdio: 'ignore'});
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
let ws;
try {
  let port;
  for (let i = 0; i < 100; i++) {
    try { port = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split('\n')[0]; break; }
    catch { await sleep(100); }
  }
  assert.ok(port, 'Chrome must start');
  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise(resolve => ws.addEventListener('open', resolve, {once: true}));
  let id = 0;
  const pending = new Map(), errors = [];
  ws.onmessage = event => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const {resolve, reject, timer} = pending.get(message.id);
      clearTimeout(timer); pending.delete(message.id);
      if (message.error) reject(new Error(JSON.stringify(message.error)));
      else resolve(message.result);
    }
    if (message.method === 'Runtime.exceptionThrown') errors.push(message.params.exceptionDetails);
    if (message.method === 'Runtime.consoleAPICalled' && message.params.type === 'error') errors.push(message.params.args);
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const n = ++id;
    const timer = setTimeout(() => { pending.delete(n); reject(new Error(`CDP timeout: ${method}`)); }, 15000);
    pending.set(n, {resolve, reject, timer});
    ws.send(JSON.stringify({id: n, method, params}));
  });
  const evaluate = async expression => {
    const response = await send('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true});
    assert.ok(!response.exceptionDetails, JSON.stringify(response.exceptionDetails));
    return response.result.value;
  };
  const load = async (targetUrl, width, mobile, reduce, nojs = false) => {
    await send('Emulation.setDeviceMetricsOverride', {width, height: 900, deviceScaleFactor: 1, mobile});
    await send('Emulation.setEmulatedMedia', {features: [{name: 'prefers-reduced-motion', value: reduce ? 'reduce' : 'no-preference'}]});
    await send('Emulation.setScriptExecutionDisabled', {value: nojs});
    await send('Page.navigate', {url: targetUrl});
    for (let i = 0; i < 100; i++) {
      if (await evaluate('document.readyState !== "loading" && document.body && document.body.children.length > 0')) {
        await sleep(150);
        return;
      }
      await sleep(100);
    }
    throw new Error('Page did not finish loading');
  };
  await send('Runtime.enable');
  await send('Page.enable');

  for (const width of [1440, 390]) {
    await load(indexUrl, width, width < 500, false);
    assert.equal(await evaluate('document.querySelectorAll("#velocity-bars .bar-col").length'), monthCount);
    assert.equal(await evaluate('document.querySelectorAll(".flagship-grid .project-card").length'), 6);
    assert.equal(await evaluate('document.querySelectorAll("#shelf-grid .shelf-card").length'), 14);

    // Check every slide section fits viewport with zero horizontal overflow
    for (const section of ['overview', 'featured', 'all-work', 'how-i-ship', 'capabilities', 'contact']) {
      await evaluate(`document.getElementById('${section}').scrollIntoView({behavior:'instant'})`);
      await sleep(80);
      assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'), `${width}px overflow at ${section}`);
    }

    // Shelf filtering
    await evaluate('document.querySelector(\'[data-filter="native"]\').click()');
    assert.equal(await evaluate('document.querySelectorAll("#shelf-grid .shelf-card:not([hidden])").length'), 5);
    await evaluate('document.querySelector(\'[data-filter="all"]\').click()');
    assert.equal(await evaluate('document.querySelectorAll("#shelf-grid .shelf-card:not([hidden])").length'), 14);

    // Flagship pitch modal open, next, escape close
    await evaluate('document.querySelector(\'[data-open-project="murmur"]\').click()');
    assert.equal(await evaluate('document.getElementById("project-modal").hidden'), false);
    assert.equal(await evaluate('document.getElementById("modal-title").textContent'), 'Murmur');
    await evaluate('document.getElementById("modal-next").click()');
    assert.equal(await evaluate('document.getElementById("modal-title").textContent'), 'Home Vision');
    await send('Input.dispatchKeyEvent', {type: 'keyDown', key: 'Escape', code: 'Escape'});
    await send('Input.dispatchKeyEvent', {type: 'keyUp', key: 'Escape', code: 'Escape'});
    assert.equal(await evaluate('document.getElementById("project-modal").hidden'), true);

    // Light -> Dark -> Light theme toggle
    await evaluate('document.getElementById("theme-toggle").click()');
    assert.equal(await evaluate('document.documentElement.getAttribute("data-theme")'), 'dark');
    if (process.env.SCREENSHOT_DIR && width === 1440) {
      await evaluate('window.scrollTo(0, 0)');
      await sleep(120);
      const darkImg = await send('Page.captureScreenshot', {format: 'png'});
      await writeFile(join(process.env.SCREENSHOT_DIR, `homepage-dark-${width}.png`), Buffer.from(darkImg.data, 'base64'));
    }
    await evaluate('document.getElementById("theme-toggle").click()');
    assert.equal(await evaluate('document.documentElement.getAttribute("data-theme")'), 'light');

    if (process.env.SCREENSHOT_DIR) {
      await evaluate('window.scrollTo(0, 0)');
      await sleep(120);
      const heroImg = await send('Page.captureScreenshot', {format: 'png'});
      await writeFile(join(process.env.SCREENSHOT_DIR, `homepage-${width}.png`), Buffer.from(heroImg.data, 'base64'));
      await evaluate('document.getElementById("featured").scrollIntoView({behavior:"instant"})');
      await sleep(120);
      const featImg = await send('Page.captureScreenshot', {format: 'png'});
      await writeFile(join(process.env.SCREENSHOT_DIR, `homepage-featured-${width}.png`), Buffer.from(featImg.data, 'base64'));
      await evaluate('document.getElementById("how-i-ship").scrollIntoView({behavior:"instant"})');
      await sleep(120);
      const velImg = await send('Page.captureScreenshot', {format: 'png'});
      await writeFile(join(process.env.SCREENSHOT_DIR, `homepage-velocity-${width}.png`), Buffer.from(velImg.data, 'base64'));
    }
    console.log(`PASS ${width}px layout, filters, modal, theme toggle`);
  }

  // No-JS content verification
  await load(indexUrl, 390, true, false, true);
  assert.ok((await evaluate('document.body.innerText')).includes(metrics.github.contributions.toLocaleString('en-US')));
  assert.equal(await evaluate('document.querySelectorAll("#velocity-table tbody tr").length'), monthCount);
  assert.equal(await evaluate('document.querySelectorAll(".flagship-grid .project-card").length'), 6);
  console.log('PASS JavaScript-disabled content and exact data table');

  // Verify archived factory.html backup still loads cleanly with zero errors
  await load(factoryUrl, 1440, false, false, false);
  assert.ok((await evaluate('document.title')).includes('factory'));
  console.log('PASS archived factory.html backup loads cleanly');

  assert.deepEqual(errors, [], 'No runtime or console errors');
} finally {
  ws?.close();
  child.kill('SIGKILL');
  if (child.exitCode === null) await Promise.race([once(child, 'exit'), sleep(2000)]);
  await rm(profile, {recursive: true, force: true, maxRetries: 3, retryDelay: 100});
}
