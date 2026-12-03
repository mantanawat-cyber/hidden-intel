// Smoke test: both modes load, every series chip appears, a solo round starts, no JS errors.
// Usage: node tools/smoke.js [series-name-substring ...]
// Needs @playwright/test; point PLAYWRIGHT_PATH at an install (default: ../Automate_FlashBulk/node_modules).
const path = require('path');
const { spawn } = require('child_process');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || path.join(__dirname, '../../Automate_FlashBulk/node_modules/@playwright/test'));
const pick = process.argv.slice(2);
const PORT = 8123, URL = `http://localhost:${PORT}/`;
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT)], { cwd: path.join(__dirname, '..'), stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1000));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  const out = {};
  try {
    for (const mode of ['normal', 'hard']) {
      await p.goto(URL, { waitUntil: 'load' }); await p.waitForTimeout(1000);
      await p.click('text=เล่นคนเดียว'); await p.click(`.solo-mode-opt[data-m="${mode}"]`); await p.waitForTimeout(500);
      out[mode + '_chips'] = await p.$$eval('#solo-cat-chips button', els => els.map(e => e.textContent.trim()));
      if (pick[0]) await p.locator('#solo-cat-chips').getByText(pick[0]).first().click();
      await p.click('#s-solo-setup >> text=เริ่มเลย'); await p.waitForTimeout(400);
      for (let i = 0; i < 3; i++) { await p.click('#s-solo-play .deck-pile', { force: true }); await p.waitForTimeout(250); }
      out[mode + '_round1'] = await p.evaluate(() => soloQuestions[0].anime + ': ' + soloQuestions[0].answer);
    }
  } catch (e) { errs.push(e.message); }
  console.log(JSON.stringify({ out, errs }, null, 1));
  await b.close(); srv.kill();
  process.exit(errs.length ? 1 : 0);
})();
