// Renders story.html frame by frame with headless Chrome and encodes a 1080x1920 MP4 with ffmpeg.
// Usage:  NODE_PATH=<folder with puppeteer-core>/node_modules node render.js [out.mp4] [--frames t1,t2,...]
const puppeteer = require('puppeteer-core');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const FPS = 30, DURATION = 24.6;
const args = process.argv.slice(2);
const framesArg = args.indexOf('--frames');
const out = args.find((a, i) => !a.startsWith('--') && (framesArg < 0 || i < framesArg)) || path.join(__dirname, 'pokegent-arena-story.mp4');

(async () => {
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--hide-scrollbars', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'story.html'));
  await page.evaluate(() => window.__ready);

  if (framesArg >= 0) {                       // preview mode: a few PNGs to look at
    const dir = path.join(path.dirname(out), 'preview'); fs.mkdirSync(dir, { recursive: true });
    for (const t of args[framesArg + 1].split(',').map(Number)) {
      await page.evaluate((tt) => window.render(tt), t);
      await page.screenshot({ path: path.join(dir, `t${String(t).replace('.', '_')}.png`) });
    }
    await browser.close(); console.log('preview frames in', dir); return;
  }

  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
    '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', String(FPS),
    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(FPS * DURATION);
  for (let i = 0; i < total; i++) {
    await page.evaluate((tt) => window.render(tt), i / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${total}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done', out);
})().catch((e) => { console.error(e); process.exit(1); });
