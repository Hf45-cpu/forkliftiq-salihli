const { chromium } = require('playwright'); const { spawn } = require('child_process');
(async () => {
  const mode = process.argv[2]; const port = process.env.PORT || 8911;
  const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.log('PAGEERR', e.message)); page.on('console', m => { if (m.type() === 'error') console.log('PAGE', m.text().slice(0, 200)); });
  await page.goto(`http://127.0.0.1:${port}/index.html`); await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  const tl = require('./timeline.json');
  if (mode === 'preview') { for (const t of process.argv.slice(3).map(Number)) { await page.evaluate(t => window.renderFrame(t), t); await page.screenshot({ path: `prev/p_${String(t.toFixed(1)).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 70 }); } }
  else { const fps = 30, n = Math.ceil(tl.total * fps), a = +process.argv[3], b = Math.min(n, +process.argv[4]), out = process.argv[5];
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = a; i < b; i++) { await page.evaluate(t => window.renderFrame(t), i / fps); const buf = await page.screenshot({ type: 'jpeg', quality: 92 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 300 === 0) console.log(`frame ${i}/${b} ${((Date.now() - t0) / 1000).toFixed(0)}s`); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
  await browser.close();
})();
